"""Fetch a catalogued vocabulary into a term store, recording where it came from.

One entry point, :func:`fetch_into`, for the build of the bundled database, ``ontoreview terms
download`` / ``refresh`` and the background updater. Formats (catalog field ``format``):

* ``rdf`` (default): Turtle, RDF/XML or N-Triples, parsed with rdflib.
* ``obo``: the OBO flat file, streamed (:mod:`.obo`); used for large OBO ontologies.
* ``openminds``: the openMINDS ``vocab/types.json`` and ``vocab/properties.json``.
* ``bioportal``: BioPortal's download of ontology ``bioportal`` (needs ``BIOPORTAL_API_KEY``).

Every document's metadata records its provenance: catalog id, requested and final URL with the
redirect chain, HTTP status, content type, ETag and Last-Modified, byte count, format, SHA-256,
retrieval time and the OntoReview version that retrieved it, plus the version IRI / version info
(or OBO ``data-version``) and licences declared by the vocabulary itself. API keys are never
recorded.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import tempfile
from contextlib import suppress
from pathlib import Path

from .http import ACCEPT, USER_AGENT, fetch, parse_rdf
from .obo import header_metadata, read_obo
from .store import TermStore

BIOPORTAL_DOWNLOAD = "https://data.bioontology.org/ontologies/{acronym}/download"
DEFAULT_MAX_MB = 400


def _version() -> str:
    from ... import __version__
    return __version__


def _redact(url: str | None) -> str | None:
    return re.sub(r"(apikey=)[^&]+", r"\1REDACTED", url) if url else url


def owner_filter(entry: dict, catalog: list[dict] | None = None):
    """``keep(iri)``: only the vocabulary's own terms (``term_namespace`` plus any extra ``namespaces``).

    Imported or referenced terms of other vocabularies are left out: they belong to those vocabularies
    (stored on their own, or found online), and keeping them would offer, say, a copy of ``sosa:Sensor``
    found inside some other ontology as if it were that ontology's term."""
    own = tuple(dict.fromkeys([entry["term_namespace"], *entry.get("namespaces", [])]))

    def keep(iri: str) -> bool:
        return iri.startswith(own)
    return keep


def _stream(url: str, dest: Path, timeout: float, headers: dict | None = None, report=None) -> dict:
    """Download ``url`` to ``dest`` in chunks; returns HTTP provenance (status, final URL, ETag, …)."""
    import requests

    with requests.get(url, headers={"User-Agent": USER_AGENT, **(headers or {})}, timeout=(min(timeout, 15), timeout),
                      stream=True) as r:
        r.raise_for_status()
        sha, size = hashlib.sha256(), 0
        total = int(r.headers.get("Content-Length") or 0) or None
        with dest.open("wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
                sha.update(chunk)
                size += len(chunk)
                if report and size % (4 << 20) < len(chunk):        # about every 4 MB
                    report(phase="downloading", bytes=size, total=total)
        return {"requested_url": _redact(url), "final_url": _redact(r.url), "http_status": r.status_code,
                "content_type": r.headers.get("Content-Type", ""), "etag": r.headers.get("ETag"),
                "last_modified": r.headers.get("Last-Modified"), "bytes": size, "sha256": sha.hexdigest(),
                "redirects": [{"url": _redact(h.url), "status": h.status_code} for h in r.history]}


def _provenance(entry: dict, http: dict, fmt: str) -> dict:
    return {"catalog_id": entry["id"], "catalog_name": entry.get("name"), "catalog_domain": entry.get("domain"),
            "format": fmt, "retrieved_by": f"ontoreview {_version()}",
            **{k: http.get(k) for k in ("requested_url", "final_url", "http_status", "content_type", "etag",
                                        "last_modified", "bytes", "redirects")}}


def fetch_into(store: TermStore, entry: dict, catalog: list[dict], *, timeout: float = 120,
               max_mb: float | None = None, api_key: str | None = None, report=None) -> dict:
    """Download ``entry`` and store it under its ``ontology_iri``. Returns a summary with provenance.

    ``report(phase=..., bytes=..., total=..., terms=...)`` receives progress (downloading / storing)."""
    def _report(**kw):
        if report:
            with suppress(Exception):
                report(**kw)
    fmt = entry.get("format", "rdf")
    key = entry["ontology_iri"]
    keep = owner_filter(entry, catalog)
    urls = [u for u in (entry.get("download_url"), *entry.get("mirror_urls", [])) if u]
    errors: list[str] = []
    if fmt == "bioportal":
        api_key = api_key or os.environ.get("BIOPORTAL_API_KEY")
        if not api_key:
            raise ValueError("needs a BioPortal API key (BIOPORTAL_API_KEY)")
        urls = [BIOPORTAL_DOWNLOAD.format(acronym=entry["bioportal"]) + f"?apikey={api_key}&download_format=rdf"]
    for url in urls:
        try:
            _report(phase="downloading", bytes=0, total=None)
            if fmt == "obo":
                n, meta = _fetch_obo(store, entry, url, key, keep, timeout, _report)
            elif fmt == "openminds":
                n, meta = _fetch_openminds(store, entry, key, timeout)
            else:
                n, meta = _fetch_rdf(store, entry, url, key, keep, timeout, max_mb or entry.get("max_mb") or DEFAULT_MAX_MB,
                                     "bioportal" if fmt == "bioportal" else "rdf", _report)
            if not n:
                raise ValueError("no typed terms in the downloaded document")
            return {"id": entry["id"], "key": key, "terms": n, **meta}
        except Exception as e:  # noqa: BLE001 - try the next source; report all failures together
            errors.append(f"{_redact(url)}: {type(e).__name__}: {str(e)[:200]}")
    raise ValueError("; ".join(errors) or "no download URL")


def _fetch_rdf(store, entry, url, key, keep, timeout, max_mb, fmt, report=None):
    parts = [url, *entry.get("parts", [])]           # a vocabulary published as several files (e.g. NIF modules)
    graph, bodies, infos, syntaxes = None, [], [], []
    for part in parts:
        info, body = fetch(part, timeout, int(max_mb * 1024 * 1024))
        if body is None:
            raise ValueError(f"{_redact(part)}: {info.get('error', 'no data')}")
        g, parsed_as = parse_rdf(body, info["final_url"], info.get("content_type", ""))
        graph = g if graph is None else graph + g
        bodies.append(body)
        infos.append(info)
        syntaxes.append(parsed_as)
    info = infos[0]
    prov = {**_provenance(entry, {**info, "requested_url": _redact(url), "final_url": _redact(info["final_url"])},
                          fmt), "rdf_syntax": syntaxes[0]}
    if len(parts) > 1:
        prov["parts"] = [{"url": _redact(i["final_url"]), "bytes": i.get("bytes"), "etag": i.get("etag"),
                          "last_modified": i.get("last_modified"),
                          "sha256": hashlib.sha256(b).hexdigest()} for i, b in zip(infos, bodies, strict=True)]
    if report:
        report(phase="storing", bytes=sum(len(b) for b in bodies), terms=0)
    n = store.save(key, graph, _redact(info["final_url"]), b"".join(bodies), prov, keep=keep,
                   on_batch=(lambda c: report(phase="storing", terms=c)) if report else None)
    meta = json.loads(store.document(key)["metadata"])
    return n, {"sha256": store.document(key)["sha256"], "metadata": meta}


def _fetch_obo(store, entry, url, key, keep, timeout, report=None):
    with tempfile.TemporaryDirectory(prefix="ontoreview-obo-") as tmp:
        dest = Path(tmp) / "download.obo"
        http = _stream(url, dest, max(timeout, 600), report=report)
        if report:
            report(phase="storing", bytes=http["bytes"], total=http["bytes"], terms=0)
        staging_path = Path(tmp) / "staging.sqlite3"
        staging = TermStore(staging_path)
        try:
            with dest.open(encoding="utf-8", errors="replace") as f:
                header, rows = read_obo(f, entry.get("obo_idspaces"))
                meta = {**header_metadata(header), **_provenance(entry, http, "obo")}
                n = staging.save_rows(key, rows, http["final_url"], http["sha256"], meta, keep=keep,
                                      on_batch=(lambda c: report(phase="storing", terms=c)) if report else None)
        finally:
            staging.close()
        dest.unlink(missing_ok=True)
        if report:
            report(phase="storing", terms=n, merging=True)
        store.merge_from(staging_path, key)      # the shared database is locked only for the copy
    return n, {"sha256": http["sha256"], "metadata": meta}


def _fetch_openminds(store, entry, key, timeout):
    from rdflib.namespace import OWL, RDF
    rows, http_all, digest = [], [], hashlib.sha256()
    for part, typ in (("types", str(OWL.Class)), ("properties", str(RDF.Property))):
        url = entry["openminds_vocab"].rstrip("/") + f"/{part}.json"
        info, body = fetch(url, timeout, 50 * 1024 * 1024)
        if body is None:
            raise ValueError(info.get("error", "no data"))
        digest.update(body)
        http_all.append(info)
        for name, spec in json.load(io.BytesIO(body)).items():
            ns = next((n["namespace"] for n in spec.get("hasNamespace", []) if "latest" in n.get("inVersions", [])),
                      None)
            if ns:
                rows.append((ns + name, [typ], [spec.get("label") or name], False))
    meta = {"title": entry.get("name"), "ontology_iris": [key], "version_iris": [], "version_info": ["latest"],
            "licenses": entry.get("licenses", []), "rights": [], "imports_not_loaded": [],
            **_provenance(entry, http_all[0], "openminds"), "parts": [i.get("final_url") for i in http_all]}
    n = store.save_rows(key, rows, http_all[0]["final_url"], digest.hexdigest(), meta)
    return n, {"sha256": digest.hexdigest(), "metadata": meta}


def _etag(value: str | None) -> str | None:
    """ETags compare equal across weak/strong and compressed variants (``W/"x"``, ``"x-gzip"``)."""
    if not value:
        return None
    v = value.strip()
    v = v[2:] if v.startswith("W/") else v
    return re.sub(r'-(gzip|br|deflate)"$', '"', v)


def check_update(store: TermStore, entry: dict, timeout: float = 30) -> bool | None:
    """True if the source looks changed (ETag / Last-Modified differ), False if unchanged, None if unknown."""
    import requests
    doc = store.document(entry["ontology_iri"])
    if not doc:
        return True
    meta = json.loads(doc["metadata"] or "{}")
    url = entry.get("download_url")
    if not url or entry.get("format") == "bioportal":
        return None
    with suppress(requests.RequestException):
        r = requests.head(url, headers={"Accept": ACCEPT, "User-Agent": USER_AGENT}, timeout=timeout,
                          allow_redirects=True)
        if r.ok:
            if meta.get("etag") and r.headers.get("ETag"):
                return _etag(r.headers["ETag"]) != _etag(meta["etag"])
            if meta.get("last_modified") and r.headers.get("Last-Modified"):
                return r.headers["Last-Modified"] != meta["last_modified"]
    return None


__all__ = ["check_update", "fetch_into", "owner_filter"]
