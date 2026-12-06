"""Keep the term database current: large downloads and periodic updates, in the background.

1. **Large vocabularies** (catalog ``placement = "large"``: NCBITaxon, PR, ChEBI, NCIT; about 3 GB on disk)
   are downloaded into the user's cache only when asked: the Updates tab's *Download*,
   ``ontoreview terms download --large`` or ``ontoreview.terms.download(large=True)``. With the opt-in
   ``term_db_large`` the app also does it in the background when they are missing.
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
import time
from contextlib import suppress
from datetime import datetime, timezone
from pathlib import Path

from .store import TermStore, age_days

log = logging.getLogger(__name__)
STATUS: dict = {"state": "idle", "current": None, "done": [], "errors": {}, "started_at": None,
                "finished_at": None}
# per-vocabulary progress for the app: id -> {phase, bytes, total, terms, error, changed, started, finished}
# phases: queued, downloading, storing, done, failed, skipped
PROGRESS: dict[str, dict] = {}
LOCK_STALE_SECONDS = 6 * 3600


ACTIVE_PHASES = ("queued", "downloading", "storing")
_progress_file: Path | None = None       # set in a worker process: its progress is written here for the app
_last_write = 0.0


def _progress(id_: str, **kw) -> None:
    global _last_write
    p = PROGRESS.setdefault(id_, {})
    if kw.get("phase") == "queued":
        p.clear()
    p.update(kw)
    if kw.get("phase") in ("downloading",) and "started" not in p:
        p["started"] = time.time()
    if kw.get("phase") in ("done", "failed", "skipped", "cancelled"):
        p["finished"] = time.time()
    if _progress_file is not None and (time.time() - _last_write > 0.5 or kw.get("phase") not in ACTIVE_PHASES
                                       or kw.get("merging")):
        _last_write = time.time()
        _write_progress_file()


def _write_progress_file() -> None:
    try:
        tmp = _progress_file.with_suffix(".tmp")
        tmp.write_text(json.dumps({"pid": os.getpid(), "items": PROGRESS}))
        os.replace(tmp, _progress_file)
    except OSError:
        pass


def progress_dir(db: Path) -> Path:
    return db.parent / "term-db-progress"


_children: dict = {}               # pid -> Popen of workers started by this process (reaped when they end)


def _alive(pid: int) -> bool:
    child = _children.get(pid)
    if child is not None:
        return child.poll() is None       # also reaps it: a finished child is not a zombie "still running"
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        return False


def progress(db: Path | None = None, keep_finished: float = 3600) -> dict[str, dict]:
    """Progress of every vocabulary being fetched: in this process and in background workers (their progress
    files). A worker that stopped without finishing (killed, app closed) shows its items as interrupted."""
    out = {k: dict(v) for k, v in PROGRESS.items()}
    if db is None:
        from . import default_cache_path
        db = default_cache_path()
    folder = progress_dir(db)
    for f in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            data = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        alive = _alive(int(data.get("pid", 0)))
        newest = 0.0
        for k, v in (data.get("items") or {}).items():
            v = dict(v, pid=data.get("pid"))
            if not alive and v.get("phase") in ACTIVE_PHASES:
                v.update(phase="failed", error="interrupted (the download process stopped); the stored "
                                               "snapshot is kept", finished=f.stat().st_mtime)
            newest = max(newest, v.get("finished") or time.time())
            if k not in out or out[k].get("phase") not in ACTIVE_PHASES:
                out[k] = v
        if not alive and time.time() - newest > keep_finished:
            f.unlink(missing_ok=True)
    return out


all_progress = progress            # (update_vocabularies has a ``progress`` callback argument)


def active(db: Path | None = None) -> list[str]:
    """Vocabularies queued or being fetched right now (in any process)."""
    return [k for k, v in progress(db).items() if v.get("phase") in ACTIVE_PHASES]


def start_worker(db: Path, ids: list[str] | None = None, *, large: bool = False, update: bool = False,
                 max_age_days: float = 30) -> int:
    """Fetch vocabularies in a separate process, so the app stays responsive (parsing millions of terms
    would otherwise compete with it) and the download goes on when its page is left. Progress appears in
    :func:`progress`; :func:`cancel` stops it. Returns the process id."""
    import subprocess
    import sys
    args = [sys.executable, "-m", "ontoreview.quality_checks.iri.maintenance", "--db", str(db)]
    if ids:
        args += ["--ids", *ids]
    if large:
        args.append("--large")
    if update:
        args += ["--update", "--max-age-days", str(max_age_days)]
    kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
                "close_fds": True}
    if sys.platform == "win32":
        kw["creationflags"] = 0x08000000                    # CREATE_NO_WINDOW
    folder = progress_dir(db)
    folder.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(args, **kw)
    _children[proc.pid] = proc
    queued = {i: {"phase": "queued"} for i in (ids or [])}
    with suppress(FileExistsError, OSError):     # the worker may already have written its own (newer) progress
        with (folder / f"{proc.pid}.json").open("x") as f:
            f.write(json.dumps({"pid": proc.pid, "items": queued}))
    return proc.pid


def cancel(db: Path | None = None, ids: list[str] | None = None) -> list[str]:
    """Stop the background download(s) of ``ids`` (default: all). Nothing half-written is left: a vocabulary
    enters the database only in its final merge step. Returns the ids that were cancelled."""
    import signal
    if db is None:
        from . import default_cache_path
        db = default_cache_path()
    stopped = []
    folder = progress_dir(db)
    for f in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            data = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        items = data.get("items") or {}
        running = [k for k, v in items.items() if v.get("phase") in ACTIVE_PHASES]
        if not running or (ids and not set(ids) & set(running)):
            continue
        pid = int(data.get("pid", 0))
        if _alive(pid):
            with suppress(OSError):
                os.kill(pid, signal.SIGTERM)
        for k in running:
            items[k].update(phase="cancelled", finished=time.time())
        stopped += running
        with suppress(OSError):
            f.write_text(json.dumps({"pid": pid, "items": items}))
    return stopped


def _fetch_tracked(store, entry, catalog, timeout, before=None) -> dict:
    from .sources import fetch_into
    i = entry["id"]
    try:
        res = fetch_into(store, entry, catalog, timeout=timeout, report=lambda **kw: _progress(i, **kw))
    except Exception as e:
        _progress(i, phase="failed", error=str(e)[:300])
        raise
    _progress(i, phase="done", terms=res["terms"], changed=res["sha256"] != before if before else None)
    return res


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
    from .sources import check_update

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
        for _, entry in todo:
            _progress(entry["id"], phase="queued")
        for action, entry in todo:
            STATUS["current"] = f"{'downloading' if action == 'download' else 'updating'} {entry['id']}"
            store = TermStore(db)
            try:
                if action == "update" and check_update(store, entry) is False:
                    state.setdefault("unchanged", {})[entry["id"]] = datetime.now(timezone.utc).isoformat()
                    _progress(entry["id"], phase="done", changed=False)
                    continue
                res = _fetch_tracked(store, entry, catalog, timeout)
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
    for d in list_documents(db):           # the newest copy wins (an old cached copy must not hide the bundle)
        if d["key"] not in out or (d["fetched_at"] or "") > (out[d["key"]]["fetched_at"] or ""):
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
    catalog = load_catalog()
    by_id = {e["id"]: e for e in catalog}
    stored = _stored(db)
    out = []
    # no global lock: each vocabulary is replaced in one transaction, so this can run next to a background
    # download; only a vocabulary that is being fetched right now is skipped
    me = os.getpid()                      # a worker's own progress file lists its ids as queued: not "busy"
    busy = {k for k, v in all_progress(db).items()
            if v.get("phase") in ACTIVE_PHASES and v.get("pid") not in (None, me)}
    todo = [i for i in ids if i not in busy]
    for i in todo:
        _progress(i, phase="queued")
    for i in ids:
        if i in busy:
            out.append({"id": i, "ok": False, "skipped": True, "error": "already being downloaded"})
    try:
        for i in todo:
            entry = by_id[i]
            if progress:
                progress(entry)
            before = (stored.get(entry["ontology_iri"]) or {}).get("sha256")
            store = TermStore(db)
            try:
                res = _fetch_tracked(store, entry, catalog, timeout, before)
                out.append({"id": i, "ok": True, "terms": res["terms"], "changed": res["sha256"] != before})
            except Exception as e:  # noqa: BLE001
                out.append({"id": i, "ok": False, "error": str(e)[:300]})
            finally:
                store.close()
    finally:
        reset_index()
    return out


def start_background(ev) -> int | None:
    """On app start: fetch missing large vocabularies (and, with ``term_db_auto_update``, outdated ones) in a
    background worker process (:func:`start_worker`). Once per app process; nothing if one is running."""
    global _started
    if not getattr(ev, "iri_network", True) or os.environ.get("ONTOREVIEW_NO_TERM_DB_MAINTENANCE"):
        return None
    large, update = getattr(ev, "term_db_large", False), getattr(ev, "term_db_auto_update", False)
    if not (large or update) or _started:
        return None
    from . import cache_path, load_catalog
    db = cache_path(ev)
    max_age = float(getattr(ev, "iri_cache_days", 30) or 30)
    try:
        if active(db):
            return None
        last = _read_state(db).get("last_update_check")
        update_due = update and (not last or (age_days(last) or 0) > max_age)
        if not (large and missing_large(db, load_catalog())) and not update_due:
            return None
        _started = True
        return start_worker(db, large=large, update=update_due, max_age_days=max_age)
    except Exception as e:  # noqa: BLE001 - never take the app down
        log.warning("term database maintenance not started: %s", e)
        return None


_started = False


def _main(argv: list[str] | None = None) -> None:
    """Worker process: ``python -m ontoreview.quality_checks.iri.maintenance --db DB [--ids …] [--large] [--update]``."""
    import argparse
    import signal
    global _progress_file
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--large", action="store_true")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--max-age-days", type=float, default=30)
    a = ap.parse_args(argv)
    db = Path(a.db)
    folder = progress_dir(db)
    folder.mkdir(parents=True, exist_ok=True)
    _progress_file = folder / f"{os.getpid()}.json"

    def stop(*_):
        for v in PROGRESS.values():
            if v.get("phase") in ACTIVE_PHASES:
                v.update(phase="cancelled", finished=time.time())
        _write_progress_file()
        os._exit(1)
    signal.signal(signal.SIGTERM, stop)
    os.environ.setdefault("ONTOREVIEW_TELEMETRY", "off")
    if a.ids:
        update_vocabularies(db, a.ids)
    if a.large or a.update:
        run_maintenance(db, large=a.large, update=a.update, max_age_days=a.max_age_days, force=a.update)
    _write_progress_file()


if __name__ == "__main__":
    _main()


__all__ = ["PROGRESS", "STATUS", "active", "cancel", "check_updates", "progress", "start_worker", "missing_large", "update_vocabularies", "run_maintenance", "stale_entries", "start_background"]
