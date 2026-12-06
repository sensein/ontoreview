"""The term database from Python: the same operations as the Term database page and ``ontoreview terms``.

    import ontoreview

    ontoreview.terms.add("https://www.w3.org/ns/dcat3.ttl")       # or a local file
    ontoreview.terms.search("Person")
    ontoreview.terms.check_updates()                               # which vocabularies changed at the source
    ontoreview.terms.update()                                      # fetch the changed ones
    ontoreview.terms.download(large=True)                          # NCBITaxon, PR, ChEBI, NCIT (about 3 GB on disk)

Everything goes to the writable database (the user's cache, or ``db=...``); the bundled database is
read-only. A source that cannot be reached keeps the snapshot it had.
"""

from __future__ import annotations

from pathlib import Path

from .telemetry import api as _api


def _db(db: str | Path | None) -> Path:
    from .quality_checks.iri import default_cache_path
    return Path(db).expanduser() if db else default_cache_path()


@_api("terms.add")
def add(source: str | Path, *, key: str | None = None, db: str | Path | None = None) -> dict:
    """Index an ontology from a URL (content negotiation) or a local file. Returns the stored key and term count."""
    from .quality_checks import iri
    s = str(source)
    res = (iri.add_document(url=s, key=key, db=db) if s.startswith(("http://", "https://"))
           else iri.add_document(path=s, key=key, db=db))
    return res


@_api("terms.remove")
def remove(key: str, *, db: str | Path | None = None) -> bool:
    """Remove a vocabulary from the writable database (bundled snapshots cannot be removed)."""
    from .quality_checks import iri
    from .quality_checks.reuse import reset_index
    ok = iri.remove_document(key, db=db)
    reset_index()
    return ok


@_api("terms.prune")
def prune(*, db: str | Path | None = None) -> list[str]:
    """Remove cached copies that a newer bundled copy replaces (left by earlier versions). Returns their titles."""
    from .quality_checks import iri
    return iri.prune_superseded(db)


@_api("terms.search")
def search(query: str, *, limit: int = 50, db: str | Path | None = None) -> list[dict]:
    """Terms whose IRI or label contains ``query``, exact matches first (bundled and cached)."""
    from .quality_checks import iri
    return iri.search_terms(query, db=db, limit=limit)


@_api("terms.vocabularies")
def vocabularies(*, db: str | Path | None = None) -> list[dict]:
    """Stored vocabularies (bundled and cached) with title, term count, release and source."""
    from .quality_checks import iri
    return iri.list_groups(db)


def catalog() -> list[dict]:
    """Catalogued vocabularies: id, name, placement (core = bundled, large = optional download), format, source."""
    from .quality_checks import iri
    return iri.load_catalog()


@_api("terms.check_updates")
def check_updates(*, db: str | Path | None = None) -> list[dict]:
    """Ask every stored vocabulary's source whether it changed (ETag / Last-Modified); nothing is downloaded.
    Each result has ``status`` ``changed``, ``unknown`` (the server cannot tell) or ``unchanged``."""
    from .quality_checks.iri import maintenance
    return maintenance.check_updates(_db(db))


@_api("terms.update")
def update(ids: list[str] | None = None, *, include_unknown: bool = False, db: str | Path | None = None) -> list[dict]:
    """Fetch vocabularies again into the cache. Without ``ids``: the ones :func:`check_updates` reports as
    changed (and, with ``include_unknown``, those whose server cannot tell). Each result says whether the
    content actually changed; a failure keeps the stored snapshot."""
    from .quality_checks.iri import maintenance
    if ids is None:
        wanted = {"changed", "unknown"} if include_unknown else {"changed"}
        ids = [r["id"] for r in maintenance.check_updates(_db(db)) if r["status"] in wanted]
    return maintenance.update_vocabularies(_db(db), ids) if ids else []


@_api("terms.download")
def download(ids: list[str] | None = None, *, large: bool = False, db: str | Path | None = None) -> list[dict]:
    """Download catalogued vocabularies by id, or with ``large=True`` NCBITaxon, PR, ChEBI and NCIT."""
    from .quality_checks import iri
    return iri.download_vocabularies(ids, large=large, db=db)


__all__ = ["add", "catalog", "check_updates", "download", "prune", "remove", "search", "update", "vocabularies"]
