"""Keep the term database current: large downloads and periodic updates, in the background.

pip cannot run code at install time, so the app does this on its first launch and afterwards:

1. **Large vocabularies** (catalog ``placement = "large"``: NCBITaxon, PR, ChEBI, NCIT; about 1.2 GB)
   are downloaded into the user's cache when missing (``term_db_large``).
2. **Updates**, on request: :func:`check_updates` asks every source whether it changed (ETag /
   Last-Modified, one HEAD request each) and :func:`update_vocabularies` fetches the ones that did
   (the Term database page's *Check for updates* / *Update*, ``ontoreview terms update``). With
   ``term_db_auto_update`` also in the background: at most once every ``iri_cache_days``, every catalogued
   vocabulary whose stored snapshot (bundled or cached) is older than that is checked; when the
   server reports a change (ETag / Last-Modified) or cannot tell, it is fetched again into the cache,
   which then takes precedence over the bundled copy. A source that fails keeps the snapshot it had,
   so an unreachable or moved server never removes a vocabulary.

One run at a time across processes (a lock file in the cache folder). Progress is in :data:`STATUS`
for the app to show; ``ontoreview terms download`` / ``terms refresh --stale`` do the same on demand.
"""

from __future__ import annotations

import json
import logging
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from .store import TermStore, age_days

log = logging.getLogger(__name__)
STATUS: dict = {"state": "idle", "current": None, "done": [], "errors": {}, "started_at": None,
                "finished_at": None}
LOCK_STALE_SECONDS = 6 * 3600
_thread: threading.Thread | None = None


def _state_file(db: Path) -> Path:
    return db.parent / "term-db-maintenance.json"


def _read_state(db: Path) -> dict:
    try:
        return json.loads(_state_file(db).read_text())
    except (OSError, ValueError):
        return {}


def _write_state(db: Path, state: dict) -> None:
    try:
        _state_file(db).write_text(json.dumps(state, indent=2))
    except OSError:
        pass


class _Lock:
    def __init__(self, db: Path):
        self.path = db.parent / ".term-db-maintenance.lock"
        self.held = False

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            if self.path.exists() and time.time() - self.path.stat().st_mtime > LOCK_STALE_SECONDS:
                self.path.unlink()
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            self.held = True
        except OSError:
            self.held = False
        return self

    def __exit__(self, *exc):
        if self.held:
            self.path.unlink(missing_ok=True)


def missing_large(db: Path, catalog: list[dict]) -> list[dict]:
    store = TermStore(db)
    try:
        have = store.document_keys()
    finally:
        store.close()
    return [e for e in catalog if e.get("placement") == "large" and e["ontology_iri"] not in have]


def stale_entries(db: Path, catalog: list[dict], max_age_days: float) -> list[dict]:
    """Catalogued vocabularies whose newest stored snapshot is older than ``max_age_days``."""
    from . import list_documents
    newest: dict[str, float] = {}
    for d in list_documents(db):
        a = d.get("age_days")
        if a is not None:
            newest[d["key"]] = min(newest.get(d["key"], a), a)
    return [e for e in catalog if e.get("placement") in ("core", "large") and e["ontology_iri"] in newest
            and newest[e["ontology_iri"]] > max_age_days]


def run_maintenance(db: Path, *, large: bool = True, update: bool = True, max_age_days: float = 30,
                    force: bool = False, timeout: float = 600) -> dict:
    """Download missing large vocabularies and refresh outdated ones (see module docstring)."""
    from ..reuse import reset_index
    from . import load_catalog
    from .sources import check_update, fetch_into

    catalog = load_catalog()
    state = _read_state(db)
    STATUS.update(state="running", current=None, done=[], errors={},
                  started_at=datetime.now(timezone.utc).isoformat(), finished_at=None)
    with _Lock(db) as lock:
        if not lock.held:
            STATUS.update(state="idle", current="another OntoReview process is updating the term database")
            return STATUS
        todo: list[tuple[str, dict]] = []
        if large:
            todo += [("download", e) for e in missing_large(db, catalog)]
        last = state.get("last_update_check")
        due = force or not last or (age_days(last) or 0) > max_age_days
        if update and due:
            todo += [("update", e) for e in stale_entries(db, catalog, max_age_days)]
        for action, entry in todo:
            STATUS["current"] = f"{'downloading' if action == 'download' else 'updating'} {entry['id']}"
            store = TermStore(db)
            try:
                if action == "update" and check_update(store, entry) is False:
                    state.setdefault("unchanged", {})[entry["id"]] = datetime.now(timezone.utc).isoformat()
                    continue
                res = fetch_into(store, entry, catalog, timeout=timeout)
                STATUS["done"].append(f"{entry['id']} ({res['terms']:,} terms)")
                log.info("term database: %s %s, %s terms", action, entry["id"], res["terms"])
            except Exception as e:  # noqa: BLE001 - keep the snapshot it had; report and go on
                STATUS["errors"][entry["id"]] = str(e)[:300]
                log.warning("term database: could not %s %s: %s", action, entry["id"], str(e)[:200])
            finally:
                store.close()
        if update and due:
            state["last_update_check"] = datetime.now(timezone.utc).isoformat()
        _write_state(db, state)
    reset_index()
    STATUS.update(state="idle", current=None, finished_at=datetime.now(timezone.utc).isoformat())
    return STATUS


def _stored(db: Path) -> dict[str, dict]:
    """Newest stored snapshot per document key (cache before bundle): age, version, sha256, metadata."""
    from . import list_documents
    out: dict[str, dict] = {}
    for d in list_documents(db):
        if d["key"] not in out or d["where"] == "cache":
            out[d["key"]] = d
    return out


def check_updates(db: Path, *, timeout: float = 20, workers: int = 8) -> list[dict]:
    """For every stored catalogued vocabulary: ``changed`` / ``unchanged`` / ``unknown`` (the server
    reports neither ETag nor Last-Modified, or did not answer), with the stored version and age."""
    from concurrent.futures import ThreadPoolExecutor

    from . import load_catalog
    from .sources import check_update
    stored = _stored(db)
    entries = [e for e in load_catalog() if e.get("placement") in ("core", "large") and e["ontology_iri"] in stored]
    STATUS.update(state="running", current="checking for updates", errors={})

    def one(entry: dict) -> dict:
        d = stored[entry["ontology_iri"]]
        store = TermStore(db) if d["where"] == "cache" else None
        try:
            if store is None:                    # bundled: compare with the bundle's recorded headers
                from . import bundled_db
                store = TermStore(bundled_db(), readonly=True)
            changed = check_update(store, entry, timeout=timeout)
        except Exception:  # noqa: BLE001
            changed = None
        finally:
            if store is not None:
                store.close()
        return {"id": entry["id"], "name": entry.get("name") or d["title"], "where": d["where"],
                "status": {True: "changed", False: "unchanged", None: "unknown"}[changed],
                "version": (d["version_iris"] or [None])[0], "age_days": d["age_days"],
                "fetched_at": d["fetched_at"]}
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(one, entries))
    finally:
        STATUS.update(state="idle", current=None)
    state = _read_state(db)
    state["last_update_check"] = datetime.now(timezone.utc).isoformat()
    _write_state(db, state)
    return sorted(results, key=lambda r: ({"changed": 0, "unknown": 1, "unchanged": 2}[r["status"]], r["id"]))


def update_vocabularies(db: Path, ids: list[str], *, timeout: float = 600, progress=None) -> list[dict]:
    """Fetch ``ids`` again into the cache; report whether each actually changed (SHA-256). A source that
    fails keeps the snapshot it had."""
    from ..reuse import reset_index
    from . import load_catalog
    from .sources import fetch_into
    catalog = load_catalog()
    by_id = {e["id"]: e for e in catalog}
    stored = _stored(db)
    out = []
    STATUS.update(state="running", current=None, done=[], errors={})
    with _Lock(db) as lock:
        if not lock.held:
            STATUS.update(state="idle", current="another OntoReview process is updating the term database")
            return [{"id": i, "ok": False, "error": "another OntoReview process is updating the term database"}
                    for i in ids]
        try:
            for i in ids:
                entry = by_id[i]
                STATUS["current"] = f"updating {i}"
                if progress:
                    progress(entry)
                before = (stored.get(entry["ontology_iri"]) or {}).get("sha256")
                store = TermStore(db)
                try:
                    res = fetch_into(store, entry, catalog, timeout=timeout)
                    out.append({"id": i, "ok": True, "terms": res["terms"], "changed": res["sha256"] != before})
                    STATUS["done"].append(i)
                except Exception as e:  # noqa: BLE001
                    out.append({"id": i, "ok": False, "error": str(e)[:300]})
                    STATUS["errors"][i] = str(e)[:300]
                finally:
                    store.close()
        finally:
            reset_index()
            STATUS.update(state="idle", current=None, finished_at=datetime.now(timezone.utc).isoformat())
    return out


def start_background(ev) -> threading.Thread | None:
    """Start :func:`run_maintenance` in a daemon thread for the ``[evaluation]`` settings (once per process)."""
    global _thread
    if not getattr(ev, "iri_network", True) or os.environ.get("ONTOREVIEW_NO_TERM_DB_MAINTENANCE"):
        return None
    large, update = getattr(ev, "term_db_large", True), getattr(ev, "term_db_auto_update", True)
    if not (large or update) or (_thread is not None and _thread.is_alive()):
        return _thread
    from . import cache_path
    db = cache_path(ev)

    def work():
        try:
            run_maintenance(db, large=large, update=update, max_age_days=float(getattr(ev, "iri_cache_days", 30) or 30))
        except Exception as e:  # noqa: BLE001 - never take the app down
            STATUS.update(state="idle", errors={"maintenance": str(e)[:300]})
            log.warning("term database maintenance failed: %s", e)

    _thread = threading.Thread(target=work, name="term-db-maintenance", daemon=True)
    _thread.start()
    return _thread


__all__ = ["STATUS", "check_updates", "missing_large", "update_vocabularies", "run_maintenance", "stale_entries", "start_background"]
