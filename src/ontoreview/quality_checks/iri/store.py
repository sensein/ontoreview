"""SQLite term snapshots and run tracking.

Adapted from the ``ontology_quality`` reference implementation (``term_store.py``).

* The **bundled** database (``ontoreview/data/iri/top_terms.sqlite3``) is opened read-only.
* The **writable** database (the user cache, :func:`default_cache_path`) holds downloaded
  snapshots, positive repository (OLS/BioPortal) results and, since schema version 2, a record of
  every IRI-check run (``runs`` / ``run_results``).
* Since schema version 4 it is shared with the cross-domain interoperability (CDI) check: reference
  ontologies the user provides are indexed as ``documents`` (so the database grows), repository
  ontology metadata and releases are cached in ``reference_ontologies`` (asked before OLS /
  BioPortal), and every CDI run is recorded with the reference releases it was checked against and
  every correspondence (``cdi_runs`` / ``cdi_references`` / ``cdi_correspondences``).
* Since schema version 5, ``names`` indexes every class and property by normalised label and local
  name, so missed-reuse lookups query SQLite instead of loading millions of names into memory, and
  ``label_searches`` caches the online (OLS / BioPortal) label searches of missed reuse. Each
  document's ``metadata`` records its provenance: requested and final URL, ETag / Last-Modified,
  format, version IRI / version info / OBO data-version, licences and the catalog entry.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import sys
from contextlib import suppress
from datetime import datetime, timezone
from pathlib import Path

from rdflib import URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS

SCHEMA_VERSION = 5
SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
 key TEXT PRIMARY KEY, source_url TEXT NOT NULL, fetched_at TEXT NOT NULL,
 sha256 TEXT NOT NULL, metadata TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS terms (
 document_key TEXT NOT NULL REFERENCES documents(key) ON DELETE CASCADE,
 iri TEXT NOT NULL, types TEXT NOT NULL, labels TEXT NOT NULL, deprecated INTEGER NOT NULL,
 PRIMARY KEY(document_key, iri));
CREATE INDEX IF NOT EXISTS term_iri ON terms(iri);
CREATE TABLE IF NOT EXISTS repository_terms (
 iri TEXT NOT NULL, roles TEXT NOT NULL, payload TEXT NOT NULL,
 PRIMARY KEY(iri, roles));
CREATE TABLE IF NOT EXISTS runs (
 id INTEGER PRIMARY KEY AUTOINCREMENT, started_at TEXT NOT NULL, finished_at TEXT,
 source TEXT, ontology_iri TEXT, settings TEXT NOT NULL, summary TEXT);
CREATE TABLE IF NOT EXISTS run_results (
 run_id INTEGER NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
 iri TEXT NOT NULL, roles TEXT NOT NULL, status TEXT NOT NULL, source TEXT,
 detail TEXT, attempts TEXT, PRIMARY KEY(run_id, iri));
CREATE INDEX IF NOT EXISTS run_results_iri ON run_results(iri);
CREATE TABLE IF NOT EXISTS reference_ontologies (
 id TEXT PRIMARY KEY, source TEXT NOT NULL, title TEXT, domain TEXT, ontology_iri TEXT,
 version_iri TEXT, version TEXT, released TEXT, fetched_at TEXT NOT NULL, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS cdi_runs (
 id INTEGER PRIMARY KEY AUTOINCREMENT, started_at TEXT NOT NULL, finished_at TEXT,
 source TEXT, ontology_iri TEXT, settings TEXT NOT NULL, summary TEXT);
CREATE TABLE IF NOT EXISTS cdi_references (
 run_id INTEGER NOT NULL REFERENCES cdi_runs(id) ON DELETE CASCADE, ontology_id TEXT NOT NULL,
 title TEXT, source TEXT, status TEXT, given INTEGER, coverage REAL, align_d REAL,
 n_correspondences INTEGER, release TEXT, PRIMARY KEY(run_id, ontology_id));
CREATE TABLE IF NOT EXISTS cdi_correspondences (
 run_id INTEGER NOT NULL REFERENCES cdi_runs(id) ON DELETE CASCADE, source TEXT NOT NULL,
 target TEXT NOT NULL, relation TEXT NOT NULL, confidence REAL NOT NULL, depth INTEGER NOT NULL,
 method TEXT, target_ontology TEXT, via TEXT);
CREATE INDEX IF NOT EXISTS cdi_correspondences_run ON cdi_correspondences(run_id);
CREATE TABLE IF NOT EXISTS names (
 document_key TEXT NOT NULL REFERENCES documents(key) ON DELETE CASCADE,
 norm TEXT NOT NULL, iri TEXT NOT NULL, label TEXT NOT NULL, kind TEXT NOT NULL, via TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS names_norm ON names(norm);
CREATE INDEX IF NOT EXISTS names_document ON names(document_key);
CREATE TABLE IF NOT EXISTS label_searches (
 provider TEXT NOT NULL, kind TEXT NOT NULL, query TEXT NOT NULL, fetched_at TEXT NOT NULL,
 payload TEXT NOT NULL, PRIMARY KEY(provider, kind, query));
"""
# columns added after the table first shipped: (table, column, type)
MIGRATIONS = [("run_results", "release", "TEXT"), ("run_results", "stale", "INTEGER")]
KEEP_RUNS = 500
BATCH = 50_000         # rows per insert batch when storing a vocabulary

CLASS_TYPES = {str(OWL.Class), str(RDFS.Class)}
PROPERTY_TYPES = {str(RDF.Property), str(OWL.ObjectProperty), str(OWL.DatatypeProperty),
                  str(OWL.AnnotationProperty)}
# placeholder domains (RFC 2606) and test IRIs: never a vocabulary to reuse
PLACEHOLDER = re.compile(r"^(https?://([^/]+\.)?example\.(org|com|net)/|urn:|file:)", re.I)
MIN_LENGTH = 4          # shorter names ("id", "age") match too much to be useful


def norm(name: str) -> str:
    """``hasBusinessFunction``, ``has business function`` and ``has_business-function`` → ``hasbusinessfunction``."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(name))
    return re.sub(r"[^0-9a-z]+", "", s.lower())


def local_name(iri: str) -> str:
    return re.split(r"[/#]", str(iri).rstrip("/#"))[-1]


def kind_of(types) -> str | None:
    t = set(types)
    if t & CLASS_TYPES:
        return "class"
    if t & PROPERTY_TYPES:
        return "property"
    return None


def name_rows(key: str, iri: str, types, labels, deprecated) -> list[tuple]:
    """``names`` rows of one term: (document, norm, iri, label, kind, via); none for deprecated or untyped."""
    kind = kind_of(types)
    if deprecated or kind is None or PLACEHOLDER.match(iri):
        return []
    out, seen = [], set()
    for name, via in [*((lab, "label") for lab in labels), (local_name(iri), "name")]:
        n = norm(name)
        if len(n) >= MIN_LENGTH and n not in seen:
            seen.add(n)
            out.append((key, n, iri, str(name), kind, via))
    return out


def default_cache_path() -> Path:
    """Writable database: the platform cache folder, or ``$ONTOREVIEW_IRI_DB``."""
    if os.environ.get("ONTOREVIEW_IRI_DB"):
        return Path(os.environ["ONTOREVIEW_IRI_DB"]).expanduser()
    return platform_cache_dir() / "iri.sqlite3"


def bundle_dir() -> Path:
    """Where the bundled database is unpacked: one shared copy per machine (``$ONTOREVIEW_BUNDLE_DIR`` or the
    platform cache folder), independent of ``$ONTOREVIEW_IRI_DB``, so separate caches never unpack it twice."""
    if os.environ.get("ONTOREVIEW_BUNDLE_DIR"):
        return Path(os.environ["ONTOREVIEW_BUNDLE_DIR"]).expanduser()
    return platform_cache_dir()


def platform_cache_dir() -> Path:
    if sys.platform == "win32":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    elif sys.platform == "darwin":
        root = Path.home() / "Library/Caches"
    else:
        root = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    return root / "ontoreview"


TITLE_PREDICATES = [URIRef("http://purl.org/dc/terms/title"), URIRef("http://purl.org/dc/elements/1.1/title"),
                    RDFS.label, SKOS.prefLabel]


def ontology_title(graph, headers) -> str | None:
    """The ontology's own name: dcterms:title, dc:title, rdfs:label or skos:prefLabel (English first)."""
    for h in headers:
        for p in TITLE_PREDICATES:
            values = list(graph.objects(URIRef(h), p))
            if values:
                values.sort(key=lambda v: (getattr(v, "language", None) not in (None, "en", "en-US", "en-GB"), str(v)))
                return " ".join(str(values[0]).split())
    return None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def age_days(iso: str | None) -> float | None:
    """Days since an ISO timestamp (None if it cannot be read)."""
    try:
        t = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - t).total_seconds() / 86400


class TermStore:
    def __init__(self, path, readonly: bool = False):
        path = Path(path)
        self.path = path
        if readonly:
            self.db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=30)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            # a background worker may hold the write lock while it merges a large vocabulary: wait for it
            self.db = sqlite3.connect(path, timeout=180)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION or (readonly and version < 1):
            raise ValueError(f"Unsupported term database schema: {version}")
        if not readonly and version < SCHEMA_VERSION:
            self._migrate()
        elif not readonly:
            with suppress(sqlite3.Error):      # readers are never blocked by a writer (background downloads)
                self.db.execute("PRAGMA journal_mode=WAL")

    def _migrate(self) -> None:
        """Create / upgrade the schema in one write transaction: checks running at the same time (e.g. the
        IRI checks and OR029 on a new database) wait for each other instead of both altering the tables."""
        with suppress(sqlite3.Error):
            self.db.execute("PRAGMA journal_mode=WAL")
        self.db.isolation_level = None                     # explicit transaction below
        try:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                version = self.db.execute("PRAGMA user_version").fetchone()[0]     # again, under the lock
                if version < SCHEMA_VERSION:
                    for stmt in (x.strip() for x in SCHEMA.split(";")):
                        if stmt:
                            self.db.execute(stmt)
                    for table, column, kind in MIGRATIONS:
                        cols = {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}
                        if column not in cols:
                            self.db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
                    if version < 5:
                        self._backfill_names_rows()
                    self.db.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
                self.db.execute("COMMIT")
            except BaseException:
                self.db.execute("ROLLBACK")
                raise
        finally:
            self.db.isolation_level = ""

    def close(self) -> None:
        self.db.close()

    # ------------------------------------------------------------ term cache
    def repository_term(self, iri, roles):
        row = self.db.execute("SELECT payload FROM repository_terms WHERE iri=? AND roles=?",
                              (iri, json.dumps(sorted(roles)))).fetchone()
        return json.loads(row[0]) if row else None

    def save_repository_term(self, iri, roles, result) -> None:
        # Positive records only, scoped to the exact term and checked roles.
        if result.get("status") not in ("valid", "deprecated") or result.get("iri") != iri:
            raise ValueError("Only exact positive repository results can be cached")
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO repository_terms VALUES (?,?,?)",
                            (iri, json.dumps(sorted(roles)), json.dumps(result)))

    def document(self, key):
        row = self.db.execute("SELECT * FROM documents WHERE key=?", (key,)).fetchone()
        return dict(row) if row else None

    def lookup(self, key, iri):
        row = self.db.execute("SELECT * FROM terms WHERE document_key=? AND iri=?", (key, iri)).fetchone()
        if not row:
            return None
        result = dict(row)
        for f in ("types", "labels"):
            result[f] = json.loads(result[f])
        result["deprecated"] = bool(result["deprecated"])
        return result

    def save(self, key, graph, source_url, payload, provenance: dict | None = None, keep=None,
             on_batch=None) -> int:
        """Index the typed subjects of an RDF graph as document ``key``. Returns the number of terms."""
        headers = sorted(str(s) for s in graph.subjects(RDF.type, OWL.Ontology) if isinstance(s, URIRef))
        metadata = {
            "title": ontology_title(graph, headers),
            "ontology_iris": headers,
            "version_iris": sorted(str(o) for o in graph.objects(None, OWL.versionIRI)),
            "version_info": sorted({str(o) for h in headers for o in graph.objects(URIRef(h), OWL.versionInfo)}),
            "imports_not_loaded": sorted(str(o) for o in graph.objects(None, OWL.imports)),
            "licenses": sorted({str(o) for p in ("http://purl.org/dc/terms/license", "http://creativecommons.org/ns#license")
                                for o in graph.objects(None, URIRef(p))}),
            "rights": sorted({str(o) for p in ("http://purl.org/dc/terms/rights", "http://purl.org/dc/elements/1.1/rights")
                              for o in graph.objects(None, URIRef(p))}),
        }
        rows = []
        # Typed subjects only: a mere mention as an object is not a declaration.
        for subject in set(graph.subjects(RDF.type, None)):
            if not isinstance(subject, URIRef):
                continue
            types = sorted({str(t) for t in graph.objects(subject, RDF.type) if isinstance(t, URIRef)})
            labels = sorted({str(v) for p in (RDFS.label, SKOS.prefLabel) for v in graph.objects(subject, p)})
            deprecated = any(str(v).lower() in ("true", "1") for v in graph.objects(subject, OWL.deprecated))
            rows.append((str(subject), types, labels, deprecated))
        return self.save_rows(key, rows, source_url, hashlib.sha256(payload).hexdigest(),
                              {**metadata, **(provenance or {})}, keep=keep, on_batch=on_batch)

    def save_rows(self, key, rows, source_url: str, sha256: str, metadata: dict,
                  keep=None, on_batch=None) -> int:
        """Store ``rows`` = [(iri, types, labels, deprecated)] as document ``key`` (replacing it).

        ``keep(iri)`` filters the rows (e.g. drop terms of another catalogued vocabulary); ``on_batch(count)``
        is called after each written batch (progress)."""
        # one transaction, written in batches: millions of rows (NCBITaxon) never sit in memory at once
        count, terms, names = 0, [], []
        with self.db:
            self.db.execute("DELETE FROM documents WHERE key=?", (key,))
            self.db.execute("INSERT INTO documents VALUES (?,?,?,?,?)",
                            (key, source_url, _now(), sha256, json.dumps(metadata)))
            for iri, types, labels, deprecated in rows:
                if keep is not None and not keep(iri):
                    continue
                terms.append((key, iri, json.dumps(list(types)), json.dumps(list(labels)), int(bool(deprecated))))
                names += name_rows(key, iri, types, labels, deprecated)
                count += 1
                if len(terms) >= BATCH:
                    self._write_batch(terms, names)
                    terms, names = [], []
                    if on_batch:
                        on_batch(count)
            self._write_batch(terms, names)
            if on_batch:
                on_batch(count)
        return count

    def _write_batch(self, terms: list, names: list) -> None:
        self.db.executemany("INSERT OR REPLACE INTO terms VALUES (?,?,?,?,?)", terms)
        self.db.executemany("INSERT INTO names VALUES (?,?,?,?,?,?)", names)

    def merge_from(self, staging: Path, key: str) -> None:
        """Replace document ``key`` with the one stored in the database file ``staging``, in one short
        transaction (a large vocabulary is parsed and indexed in the staging file first, so the shared
        database is locked only while the rows are copied)."""
        self.db.execute("ATTACH DATABASE ? AS staging", (str(staging),))
        try:
            with self.db:
                self.db.execute("DELETE FROM documents WHERE key=?", (key,))
                self.db.execute("INSERT INTO documents SELECT * FROM staging.documents WHERE key=?", (key,))
                self.db.execute("INSERT OR REPLACE INTO terms SELECT * FROM staging.terms WHERE document_key=?", (key,))
                self.db.execute("INSERT INTO names SELECT * FROM staging.names WHERE document_key=?", (key,))
        finally:
            self.db.execute("DETACH DATABASE staging")

    def backfill_names(self) -> None:
        """Fill ``names`` for documents stored before schema version 5."""
        with self.db:
            self._backfill_names_rows()

    def _backfill_names_rows(self) -> None:
        done = {r[0] for r in self.db.execute("SELECT DISTINCT document_key FROM names")}
        rows = []
        for key, iri, types, labels, deprecated in self.db.execute(
                "SELECT document_key, iri, types, labels, deprecated FROM terms"):
            if key not in done:
                rows += name_rows(key, iri, json.loads(types or "[]"), json.loads(labels or "[]"), deprecated)
        self.db.executemany("INSERT INTO names VALUES (?,?,?,?,?,?)", rows)

    # ------------------------------------------------------------ missed reuse: name lookups
    def has_names(self) -> bool:
        return bool(self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='names'").fetchone())

    def names_for(self, keys: list[str], skip_documents: set[str] = frozenset()) -> list[tuple]:
        """(norm, iri, label, kind, via, document) of every name in ``keys`` (normalised names)."""
        if not keys or not self.has_names():
            return []
        out = []
        for i in range(0, len(keys), 500):
            part = keys[i:i + 500]
            for r in self.db.execute(f"SELECT norm, iri, label, kind, via, document_key FROM names "
                                     f"WHERE norm IN ({','.join('?' * len(part))})", part):
                if r[5] not in skip_documents:
                    out.append(tuple(r))
        return out

    def document_keys(self) -> set[str]:
        return {r[0] for r in self.db.execute("SELECT key FROM documents")}

    def document_times(self) -> dict[str, str]:
        """Document key → retrieval time (ISO), to tell which copy of a vocabulary is newer."""
        return {r[0]: r[1] for r in self.db.execute("SELECT key, fetched_at FROM documents")}

    def label_search(self, provider: str, kind: str, query: str) -> dict | None:
        row = self.db.execute("SELECT fetched_at, payload FROM label_searches WHERE provider=? AND kind=? AND query=?",
                              (provider, kind, query)).fetchone()
        return {"fetched_at": row[0], "results": json.loads(row[1])} if row else None

    def save_label_search(self, provider: str, kind: str, query: str, results: list) -> None:
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO label_searches VALUES (?,?,?,?,?)",
                            (provider, kind, query, _now(), json.dumps(results)))

    # ------------------------------------------------------------ CDI: reference ontology metadata
    def reference_ontology(self, ontology_id: str) -> dict | None:
        """Cached repository metadata and release of a reference ontology (e.g. ``ols:envo``)."""
        row = self.db.execute("SELECT * FROM reference_ontologies WHERE id=?", (ontology_id,)).fetchone()
        return dict(row) | {"payload": json.loads(row["payload"])} if row else None

    def save_reference_ontology(self, info: dict) -> None:
        keys = ("id", "source", "title", "domain", "ontology_iri", "version_iri", "version", "released")
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO reference_ontologies VALUES (?,?,?,?,?,?,?,?,?,?)",
                            (*(info.get(k) for k in keys), _now(), json.dumps(info.get("payload") or {})))

    # ------------------------------------------------------------ CDI: run tracking
    def start_cdi_run(self, source: str | None, ontology_iri: str | None, settings: dict) -> int:
        with self.db:
            cur = self.db.execute("INSERT INTO cdi_runs(started_at, source, ontology_iri, settings) VALUES (?,?,?,?)",
                                  (_now(), source, ontology_iri, json.dumps(settings, sort_keys=True)))
        return int(cur.lastrowid)

    def finish_cdi_run(self, run_id: int, references: list[dict], correspondences: list[dict], summary: dict,
                       keep: int = KEEP_RUNS) -> None:
        refs = [(run_id, r["id"], r.get("title"), r.get("source"), r.get("status"), int(bool(r.get("given"))),
                 r.get("coverage"), r.get("align_d"), r.get("n_correspondences"),
                 json.dumps(r["release"]) if r.get("release") else None) for r in references]
        corr = [(run_id, c["source"], c["target"], c["relation"], c["confidence"], c["depth"], c.get("method"),
                 c.get("target_ontology"), c.get("via")) for c in correspondences]
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO cdi_references VALUES (?,?,?,?,?,?,?,?,?,?)", refs)
            self.db.executemany("INSERT INTO cdi_correspondences VALUES (?,?,?,?,?,?,?,?,?)", corr)
            self.db.execute("UPDATE cdi_runs SET finished_at=?, summary=? WHERE id=?",
                            (_now(), json.dumps(summary, sort_keys=True), run_id))
            self.db.execute("DELETE FROM cdi_runs WHERE id NOT IN (SELECT id FROM cdi_runs ORDER BY id DESC LIMIT ?)",
                            (keep,))

    def recent_cdi_runs(self, limit: int = 20) -> list[dict]:
        rows = self.db.execute("SELECT * FROM cdi_runs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) | {f: json.loads(r[f]) if r[f] else None for f in ("settings", "summary")} for r in rows]

    def cdi_run_references(self, run_id: int) -> list[dict]:
        rows = self.db.execute("SELECT * FROM cdi_references WHERE run_id=? ORDER BY ontology_id", (run_id,)).fetchall()
        return [dict(r) | {"given": bool(r["given"]), "release": json.loads(r["release"]) if r["release"] else None}
                for r in rows]

    def cdi_run_correspondences(self, run_id: int) -> list[dict]:
        rows = self.db.execute("SELECT * FROM cdi_correspondences WHERE run_id=?", (run_id,)).fetchall()
        return [dict(r) for r in rows]

    def stats(self) -> dict[str, int]:
        q = lambda sql: self.db.execute(sql).fetchone()[0]  # noqa: E731
        return {"documents": q("SELECT count(*) FROM documents"), "terms": q("SELECT count(*) FROM terms"),
                "repository_terms": q("SELECT count(*) FROM repository_terms"),
                "runs": q("SELECT count(*) FROM runs"),
                "reference_ontologies": q("SELECT count(*) FROM reference_ontologies"),
                "cdi_runs": q("SELECT count(*) FROM cdi_runs")}

    # ------------------------------------------------------------ run tracking
    def start_run(self, source: str | None, ontology_iri: str | None, settings: dict) -> int:
        with self.db:
            cur = self.db.execute("INSERT INTO runs(started_at, source, ontology_iri, settings) VALUES (?,?,?,?)",
                                  (_now(), source, ontology_iri, json.dumps(settings, sort_keys=True)))
        return int(cur.lastrowid)

    def finish_run(self, run_id: int, results: list[dict], summary: dict, keep: int = KEEP_RUNS) -> None:
        rows = [(run_id, r["iri"], json.dumps(r.get("roles", [])), r["status"], r.get("snapshot") or r.get("provider"),
                 r.get("detail"), json.dumps(r.get("attempts", [])),
                 json.dumps(r["release"]) if r.get("release") else None, int(bool(r.get("stale")))) for r in results]
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO run_results (run_id, iri, roles, status, source, detail, "
                                "attempts, release, stale) VALUES (?,?,?,?,?,?,?,?,?)", rows)
            self.db.execute("UPDATE runs SET finished_at=?, summary=? WHERE id=?",
                            (_now(), json.dumps(summary, sort_keys=True), run_id))
            self.db.execute("DELETE FROM runs WHERE id NOT IN (SELECT id FROM runs ORDER BY id DESC LIMIT ?)", (keep,))

    def recent_runs(self, limit: int = 20) -> list[dict]:
        rows = self.db.execute("SELECT * FROM runs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            for f in ("settings", "summary"):
                d[f] = json.loads(d[f]) if d[f] else None
            out.append(d)
        return out

    def run_results(self, run_id: int) -> list[dict]:
        rows = self.db.execute("SELECT * FROM run_results WHERE run_id=? ORDER BY iri", (run_id,)).fetchall()
        return [dict(r) | {"roles": json.loads(r["roles"]), "attempts": json.loads(r["attempts"] or "[]"),
                           "release": json.loads(r["release"]) if r["release"] else None, "stale": bool(r["stale"])}
                for r in rows]
