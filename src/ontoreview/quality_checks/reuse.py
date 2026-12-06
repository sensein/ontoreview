"""Missed reuse: terms an ontology defines itself that a standard vocabulary already has.

The complement of the IRI checks (which validate the external IRIs an ontology *uses*): here each own
class or property is looked up, by label and by local name, in

* the **term database**: the bundled snapshot of widely reused vocabularies (``default_term_database.md``)
  plus the user's cache (downloaded vocabularies such as the large OBO packs, verified terms, and
  vocabularies the user added). A cached snapshot of a vocabulary replaces the bundled one. Lookups
  query the SQLite ``names`` index, so even millions of names never have to be held in memory;
* when the network is allowed, **OLS and BioPortal** (label search, exact match), so the check is not
  limited to what is stored locally, and **Wikidata** (``reuse_wikidata``). Almost every label has a
  Wikidata item, so a Wikidata match never raises a finding on its own: it is offered as an extra
  ``skos:exactMatch`` link when a vocabulary term was found. Each search is cached in the user's database and reused for
  ``iri_cache_days``; a time budget (``reuse_budget``) bounds a run, and a provider that fails is not
  asked again in the same run. With ``reuse_online = false`` or offline, only the term database is
  used and the result is deterministic.

A match with another IRI suggests the term was re-created instead of reused, e.g. a local
``:Person`` next to ``prov:Person``. Unlike plain name matching, candidates are filtered: deprecated
terms are never suggested, a term already linked to the candidate (equivalence, subclass/subproperty,
SKOS mapping) is not reported, and the candidate's declared type is compared with the local term's
kind, so a class named like a standard *property* is reported as a kind mismatch rather than
suggested as a replacement.
"""

from __future__ import annotations

import os
import re
import sqlite3
import time
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDFS, SKOS

from .iri.store import MIN_LENGTH, PLACEHOLDER, TermStore, age_days, local_name, norm

CLASS_KINDS = {"class"}
PROPERTY_KINDS = {"object_property", "datatype_property", "annotation_property", "property"}
LINKS = (OWL.equivalentClass, OWL.equivalentProperty, RDFS.subClassOf, RDFS.subPropertyOf, OWL.sameAs,
         SKOS.exactMatch, SKOS.closeMatch, SKOS.broadMatch, SKOS.narrowMatch, SKOS.relatedMatch)
LIMIT = 3
OLS_SEARCH = "https://www.ebi.ac.uk/ols4/api/search"
WIKIDATA_API = "https://www.wikidata.org/w/api.php"
WIKIDATA = "Wikidata"
BIOPORTAL_SEARCH = "https://data.bioontology.org/search"
ONLINE_ROWS = 25
PROGRESS: dict = {"done": 0, "total": 0, "what": ""}     # the running online search, for the app
_MEMO: dict = {}        # (database, provider, kind, name) -> cached search: a fix pre-check re-runs the rules
                        # hundreds of times, so the same searches must not hit SQLite each time


def _now_iso() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class Candidate:
    iri: str
    curie: str
    label: str
    kind: str               # class | property
    via: str                # label | name
    same_kind: bool
    source: str = "term database"    # term database | OLS (<ontology>) | BioPortal (<ontology>)


class TermIndex:
    """Name lookups over the bundled term database and the user's cache.

    ``get(norm)`` returns ``[(iri, label, kind, via, source)]``. A vocabulary stored in the cache (a newer
    snapshot, or one the user added) hides the bundled snapshot of the same document.
    """

    def __init__(self, bundle: Path | None, cache: Path | None):
        self.bundle, self.cache = bundle, cache
        self._memo: dict[str, list[tuple]] = {}
        cache_docs: dict[str, str] = {}
        bundle_docs: dict[str, str] = {}
        if cache is not None:
            with suppress(Exception):
                store = TermStore(cache)         # creates / migrates (fills the names index once)
                try:
                    cache_docs = store.document_times()
                finally:
                    store.close()
        if bundle is not None:
            with suppress(Exception):
                store = TermStore(bundle, readonly=True)
                try:
                    bundle_docs = store.document_times()
                finally:
                    store.close()
        # the newest snapshot of a document wins: hide the other copy
        both = cache_docs.keys() & bundle_docs.keys()
        self._skip_bundle = {k for k in both if cache_docs[k] >= bundle_docs[k]}
        self._skip_cache = both - self._skip_bundle

    def _query(self, path: Path, keys: list[str], skip: set[str]) -> list[tuple]:
        try:
            db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        except sqlite3.Error:
            return []
        try:
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='names'").fetchone():
                return []
            out = []
            for i in range(0, len(keys), 500):
                part = keys[i:i + 500]
                out += [r for r in db.execute(
                    f"SELECT norm, iri, label, kind, via, document_key FROM names WHERE norm IN "
                    f"({','.join('?' * len(part))})", part) if r[5] not in skip]
            return out
        except sqlite3.Error:
            return []
        finally:
            db.close()

    def lookup(self, keys) -> dict[str, list[tuple]]:
        keys = [k for k in dict.fromkeys(keys) if k not in self._memo]
        if keys:
            found: dict[str, list[tuple]] = {k: [] for k in keys}
            seen: set[tuple[str, str]] = set()
            for path, skip in ((self.cache, self._skip_cache), (self.bundle, self._skip_bundle)):
                if path is None or not Path(path).is_file():
                    continue
                for n, iri, label, kind, via, _doc in self._query(Path(path), keys, skip):
                    if (n, iri) not in seen:
                        seen.add((n, iri))
                        found[n].append((iri, label, kind, via, "term database"))
            self._memo.update(found)
        return self._memo

    def get(self, key: str, default=None) -> list[tuple]:
        return self.lookup([key]).get(key) or (default if default is not None else [])


def term_index(cache: Path | None = None) -> TermIndex:
    """The index over the bundled term database and (if present) the user's cache."""
    from .iri import bundled_db
    from .iri.store import default_cache_path
    bundle = None
    with suppress(Exception):
        bundle = bundled_db()
    return TermIndex(bundle, Path(cache) if cache else default_cache_path())


class OnlineSearch:
    """Exact label search in OLS (and BioPortal, with ``BIOPORTAL_API_KEY``), cached in the user's database.

    ``cache_only`` answers from earlier searches without any network access (used when suggesting fixes,
    so a fix is built from the same candidates the check reported).
    """

    def __init__(self, cache: Path | None = None, *, budget: float = 60, timeout: float = 10,
                 max_age_days: float | None = 30, cache_only: bool = False, api_key: str | None = None,
                 wikidata: bool = True):
        from .iri.store import default_cache_path
        self.cache = Path(cache) if cache else default_cache_path()
        self.deadline = time.monotonic() + budget if budget and budget > 0 else None
        self.timeout = timeout
        self.max_age = max_age_days if max_age_days and max_age_days > 0 else None
        self.cache_only = cache_only
        self.api_key = api_key if api_key is not None else os.environ.get("BIOPORTAL_API_KEY")
        self.wikidata = wikidata
        self._store: TermStore | None = None
        self._unavailable = False
        self.collecting: set | None = None
        self.dead: set[str] = set()
        self.asked = 0
        self.out_of_time = False

    def _providers(self) -> list[str]:
        return ["ols", *(["bioportal"] if self.api_key else []), *(["wikidata"] if self.wikidata else [])]

    def search(self, name: str, kind: str, providers: tuple[str, ...] | None = None) -> list[tuple]:
        """[(iri, label, kind, "label", source)] of terms whose label equals ``name`` (normalised), from
        ``providers`` (default: all enabled)."""
        key = norm(name)
        if len(key) < MIN_LENGTH:
            return []
        out: list[tuple] = []
        store = self._open()
        if store is None:
            return []
        for provider in [p_ for p_ in self._providers() if providers is None or p_ in providers]:
            mkey = (str(self.cache), provider, kind, key)
            cached = _MEMO.get(mkey)
            if cached is None:
                cached = store.label_search(provider, kind, key)
                if cached is not None:
                    _MEMO[mkey] = cached
            fresh = cached is not None and (self.max_age is None or (age_days(cached["fetched_at"]) or 0) <= self.max_age)
            if cached is not None and (fresh or self.cache_only):
                results = cached["results"]
            elif self.cache_only or provider in self.dead:
                continue
            elif self.collecting is not None:     # planning pass: note what to fetch, fetch later in parallel
                self.collecting.add((name, kind, provider))
                if cached is None:
                    continue
                results = cached["results"]
            elif self.deadline is not None and time.monotonic() > self.deadline:
                self.out_of_time = True
                if cached is None:
                    continue
                results = cached["results"]
            else:
                self.asked += 1
                results = {"ols": _ols, "bioportal": _bioportal, "wikidata": _wikidata}[provider](
                    name, kind, self.timeout, self.api_key)
                if results is None:
                    self.dead.add(provider)
                    if cached is None:
                        continue
                    results = cached["results"]
                else:
                    store.save_label_search(provider, kind, key, results)
                    _MEMO[mkey] = {"fetched_at": _now_iso(), "results": results}
            out += [(r["iri"], r["label"], kind, "label", r["source"]) for r in results
                    if norm(r["label"]) == key and not PLACEHOLDER.match(r["iri"])]
        return out

    def prefetch(self, wanted: set, workers: int = 8, log=None) -> int:
        """Run the searches ``wanted`` = {(name, kind, provider)} in parallel (``workers`` at a time) within
        the time budget, and cache them. Returns how many were asked. Progress goes to :data:`PROGRESS`."""
        from concurrent.futures import ThreadPoolExecutor, as_completed
        store = self._open()
        if store is None or not wanted:
            return 0
        funcs = {"ols": _ols, "bioportal": _bioportal, "wikidata": _wikidata}
        todo = sorted(w for w in wanted if w[2] not in self.dead)
        PROGRESS.update(done=0, total=len(todo), what="searching OLS" + (" and Wikidata" if self.wikidata else ""))
        if log:
            log.info("Missed reuse: searching %s for %d names…", PROGRESS["what"][10:], len(todo))
        done = 0
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {}
            for name, kind, provider in todo:
                if self.deadline is not None and time.monotonic() > self.deadline:
                    self.out_of_time = True
                    break
                futures[pool.submit(funcs[provider], name, kind, self.timeout, self.api_key)] = (name, kind, provider)
            for fut in as_completed(futures):
                name, kind, provider = futures[fut]
                try:
                    results = fut.result()
                except Exception:  # noqa: BLE001
                    results = None
                if results is None:
                    self.dead.add(provider)
                else:
                    store.save_label_search(provider, kind, norm(name), results)    # one thread writes
                    _MEMO[(str(self.cache), provider, kind, norm(name))] = {"fetched_at": _now_iso(),
                                                                            "results": results}
                done += 1
                self.asked += 1
                PROGRESS["done"] = done
                if log and (done % 25 == 0 or done == len(futures)):
                    log.info("Missed reuse: %d of %d names searched", done, len(futures))
        PROGRESS.update(done=0, total=0, what="")
        return done

    def _open(self) -> TermStore | None:
        """One connection for the searcher's lifetime (a check looks up hundreds of terms)."""
        if self._store is None and not self._unavailable:
            try:
                self._store = TermStore(self.cache)
            except Exception:  # noqa: BLE001 - no writable database: no online search
                self._unavailable = True
        return self._store

    def close(self) -> None:
        if self._store is not None:
            self._store.close()
            self._store = None

    def __del__(self):
        with suppress(Exception):
            self.close()


def _get_json(url, params, timeout, headers=None):
    import requests

    from .iri.http import USER_AGENT
    r = requests.get(url, params=params, timeout=(min(timeout, 10), timeout),
                     headers={"User-Agent": USER_AGENT, "Accept": "application/json", **(headers or {})})
    r.raise_for_status()
    return r.json()


def _ols(name: str, kind: str, timeout: float, _key=None) -> list[dict] | None:
    """OLS: exact label matches from the ontology that defines the term, obsolete ones left out."""
    try:
        data = _get_json(OLS_SEARCH, {"q": name, "exact": "true", "queryFields": "label", "rows": ONLINE_ROWS,
                                      "type": "class" if kind == "class" else "property",
                                      "fieldList": "iri,label,ontology_name,type,is_defining_ontology,is_obsolete"},
                         timeout)
    except Exception:  # noqa: BLE001 - unavailable: the caller stops asking this run
        return None
    out = []
    for d in (data.get("response") or {}).get("docs", []):
        if d.get("is_defining_ontology") is False or d.get("is_obsolete") or not d.get("iri") or not d.get("label"):
            continue
        out.append({"iri": d["iri"], "label": d["label"], "source": f"OLS ({d.get('ontology_name', '?')})"})
    return out


def _bioportal(name: str, kind: str, timeout: float, key: str | None) -> list[dict] | None:
    """BioPortal: exact matches (classes via ``search``, properties via ``property_search``), not obsolete."""
    url = BIOPORTAL_SEARCH if kind == "class" else "https://data.bioontology.org/property_search"
    try:
        data = _get_json(url, {"q": name, "require_exact_match": "true", "pagesize": ONLINE_ROWS,
                               "display_context": "false", "display_links": "true"}, timeout,
                         {"Authorization": f"apikey token={key}"})
    except Exception:  # noqa: BLE001
        return None
    out = []
    for d in data.get("collection", []):
        label = d.get("prefLabel") or d.get("label")
        label = label[0] if isinstance(label, list) and label else label
        if d.get("obsolete") or not d.get("@id") or not isinstance(label, str):
            continue
        onto = ((d.get("links") or {}).get("ontology") or "").rsplit("/", 1)[-1] or "?"
        out.append({"iri": d["@id"], "label": label, "source": f"BioPortal ({onto})"})
    return out


def _wikidata(name: str, kind: str, timeout: float, _key=None) -> list[dict] | None:
    """Wikidata items (for classes) or properties whose English label equals ``name`` (at most 2, with
    their description so a person can tell homonyms apart)."""
    try:
        data = _get_json(WIKIDATA_API, {"action": "wbsearchentities", "search": name, "language": "en",
                                        "uselang": "en", "type": "item" if kind == "class" else "property",
                                        "limit": 7, "format": "json"}, timeout)
    except Exception:  # noqa: BLE001
        return None
    out = []
    for d in data.get("search", []):
        m = d.get("match") or {}
        if m.get("type") != "label" or not d.get("concepturi") or norm(d.get("label", "")) != norm(name):
            continue
        desc = d.get("description")
        out.append({"iri": d["concepturi"], "label": d["label"], "description": desc,
                    "source": f"{WIKIDATA} ({d['id']}{': ' + desc if desc else ''})"[:160]})
        if len(out) == 2:
            break
    return out


def online_search(ev, *, cache_only: bool = False) -> OnlineSearch | None:
    """The online searcher for the ``[evaluation]`` settings, or None when it must not be used."""
    if ev is None or not getattr(ev, "reuse_online", True):
        return None
    if not cache_only and not getattr(ev, "iri_network", True):
        return None
    from .iri import cache_path
    return OnlineSearch(cache_path(ev), budget=float(getattr(ev, "reuse_budget", 60)),
                        timeout=min(float(getattr(ev, "iri_timeout", 10)), 10),
                        max_age_days=getattr(ev, "iri_cache_days", 30), cache_only=cache_only,
                        wikidata=bool(getattr(ev, "reuse_wikidata", True)))


def words(name: str) -> str:
    """``hasBusinessFunction`` / ``has_business-function`` → ``has Business Function`` (for label search)."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(name))
    return " ".join(re.split(r"[\s_\-]+", s)).strip()


_NM = Graph(bind_namespaces="rdflib").namespace_manager


def curie(iri: str) -> str:
    with suppress(Exception):
        q = _NM.normalizeUri(URIRef(iri))
        if not q.startswith("<"):
            return q
    return iri


def candidates(term, graph: Graph, own_namespaces: list[str], index, online: OnlineSearch | None = None
               ) -> list[Candidate]:
    """Standard terms with the same label or local name as ``term`` (best first, at most :data:`LIMIT`).

    Same kind ranks before a kind mismatch, then term-database matches before online ones, then a label
    match before a local-name match. Online search is skipped once the term database already
    gives :data:`LIMIT` same-kind candidates.
    """
    kind = "class" if term.kind in CLASS_KINDS else "property" if term.kind in PROPERTY_KINDS else None
    if kind is None:
        return []
    names = [(lab, "label") for lang, labs in term.labels.items() if lang in ("", "en", None)
             or lang.startswith("en") for lab in labs]
    names.append((term.local_name or local_name(term.iri), "name"))
    linked = {str(o) for p in LINKS for o in graph.objects(URIRef(term.iri), p)} | \
             {str(s) for p in LINKS for s in graph.subjects(p, URIRef(term.iri))}
    found: dict[str, Candidate] = {}

    def add(rows, via):
        for iri, label, ckind, cvia, source in rows:
            if (iri == term.iri or iri in linked or any(iri.startswith(ns) for ns in own_namespaces if ns)
                    or iri in found):
                continue
            found[iri] = Candidate(iri, curie(iri), label, ckind, "label" if "label" in (via, cvia) else "name",
                                   ckind == kind, source)

    lookup = index.lookup([norm(n) for n, _ in names]) if hasattr(index, "lookup") else index
    for name, via in names:
        add(lookup.get(norm(name), []), via)
    queries = list({norm(n): words(n) for n, _ in names if len(norm(n)) >= MIN_LENGTH}.values())
    if online is not None and sum(c.same_kind for c in found.values()) < LIMIT:
        for query in queries:
            add(online.search(query, kind, ("ols", "bioportal")), "label")

    def rank(c: Candidate):
        return (not c.same_kind, c.source != "term database", c.via != "label", c.curie)
    best = sorted(found.values(), key=rank)[:LIMIT]
    # Wikidata: one extra link candidate, looked up only when a vocabulary term was found
    if online is not None and online.wikidata and any(c.same_kind for c in best):
        before = set(found)
        for query in queries:
            add(online.search(query, kind, ("wikidata",)), "label")
        best += [c for iri, c in found.items() if iri not in before][:1]
    return best


def find_reuse_candidates(term, graph: Graph, ontology, config, online: OnlineSearch | None = None
                          ) -> list[Candidate]:
    """OR029's candidates for ``term``: the term database (configured cache) plus ``online`` if given.
    The ontology's own namespaces (detected and ``iri_local_namespaces``) are never suggested."""
    from .iri import cache_path
    ev = getattr(config, "evaluation", None)
    own = [getattr(ontology, "namespace", None) or "", *(getattr(ev, "iri_local_namespaces", None) or [])]
    key = str(cache_path(ev))
    index = _INDEXES.get(key)
    if index is None:
        index = _INDEXES[key] = term_index(cache_path(ev))
    return candidates(term, graph, own, index, online)


def prefetch_online(terms, graph: Graph, ontology, config, online: OnlineSearch | None, log=None) -> None:
    """Before OR029 looks at each term: find which online searches it will need and run them in parallel
    (vocabulary searches first, then Wikidata for the terms that found a vocabulary match), so the check
    then reads them from the cache instead of waiting for one request after another."""
    if online is None:
        return
    for _ in range(2):                       # pass 1: OLS / BioPortal; pass 2: Wikidata (needs pass 1's results)
        online.collecting = set()
        try:
            for t in terms:
                find_reuse_candidates(t, graph, ontology, config, online)
        finally:
            wanted, online.collecting = online.collecting, None
        if not wanted:
            break
        online.prefetch(wanted, log=log)


_INDEXES: dict[str, TermIndex] = {}       # one per database for the process; reset by reset_index()


def reset_index() -> None:
    """Forget memoised lookups (after the database changed, e.g. a vocabulary was added)."""
    _INDEXES.clear()
    _MEMO.clear()


__all__ = ["Candidate", "PROGRESS", "find_reuse_candidates", "prefetch_online", "reset_index", "OnlineSearch", "TermIndex", "candidates", "curie", "norm", "online_search", "term_index"]
