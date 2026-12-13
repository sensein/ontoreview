"""Shared helpers for the OntoReview evaluation scripts.

Everything runs against the OntoReview checkout (``uv run --project <repo>``), offline by default, with a
private term-cache database under ``results/`` so the user's own cache is never read or changed.
"""

from __future__ import annotations

import os

os.environ.setdefault("DO_NOT_TRACK", "1")      # no OntoReview usage telemetry from evaluation runs

import ontoreview  # noqa: E402

MIN_VERSION = (1, 0, 12)          # stable prompts and ranked domain/range candidates
VERSION = ontoreview.__version__
if tuple(int(x) for x in VERSION.split(".")[:3]) < MIN_VERSION:
    raise SystemExit(f"OntoReview {VERSION} is too old for this evaluation; install 1.0.12 or later "
                     f"(pip install --upgrade 'ontoreview[all]').")

import json
from dataclasses import dataclass
from pathlib import Path

from rdflib import Graph, URIRef

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
EVAL_DB = RESULTS / "eval_cache.sqlite3"          # private cache: empty, so only the bundled registry is used

IAO_DEF = URIRef("http://purl.obolibrary.org/obo/IAO_0000115")
SKOS_DEF = URIRef("http://www.w3.org/2004/02/skos/core#definition")
RDFS_COMMENT = URIRef("http://www.w3.org/2000/01/rdf-schema#comment")
RDFS_SUBCLASS = URIRef("http://www.w3.org/2000/01/rdf-schema#subClassOf")
RDFS_DOMAIN = URIRef("http://www.w3.org/2000/01/rdf-schema#domain")
RDFS_RANGE = URIRef("http://www.w3.org/2000/01/rdf-schema#range")
PROV_DEF = URIRef("http://www.w3.org/ns/prov#definition")
PROV_EDITORS_DEF = URIRef("http://www.w3.org/ns/prov#editorsDefinition")
# definition properties, most specific first: the first one present gives the gold text, and all of them are
# removed for a held-out class (PROV-O uses its own prov:definition / prov:editorsDefinition)
DEF_PROPS = (SKOS_DEF, IAO_DEF, PROV_DEF, PROV_EDITORS_DEF, RDFS_COMMENT)


@dataclass
class Loaded:
    path: Path
    loaded: object        # ontoreview.loader.LoadedOntology
    onto: object          # ontoreview.model.Ontology
    cfg: object           # ontoreview.config.Config


def load(path: Path, **overrides) -> Loaded:
    """Load and extract an ontology file the way OntoReview does."""
    from ontoreview.build import load as or_load, resolve_config
    from ontoreview.model.extract import extract
    cfg = resolve_config(str(path), None, **overrides)
    lo = or_load(cfg)
    return Loaded(path, lo, extract(lo, cfg), cfg)


def prompt_classes(onto, term, which: str) -> list[str]:
    """The classes OntoReview's domain/range prompt lists for ``term``, in order (its own ranking and limit)."""
    from ontoreview.fixes.ai import MAX_LISTED, ranked_classes
    return [c.iri for c in ranked_classes(onto, term, which)][:MAX_LISTED]


def iri_references(L: Loaded) -> tuple[dict[str, set[str]], list[str]]:
    """External IRIs → expected roles, exactly as the IRI check computes them."""
    from ontoreview.quality_checks.iri import load_catalog, local_namespaces
    from ontoreview.quality_checks.iri.validate import references
    ev = L.cfg.evaluation
    locals_ = local_namespaces(L.loaded.graph, L.onto.namespace, ev.iri_local_namespaces, load_catalog(ev.iri_catalog))
    return references(L.loaded.graph, locals_), locals_


class OfflineValidator:
    """OntoReview's Validator on the bundled registry only (no network, no user cache); ``online`` allows
    OLS, BioPortal and downloads."""

    def __init__(self, db: Path = EVAL_DB, online: bool = False):
        from ontoreview.quality_checks.iri import bundled_db, load_catalog
        from ontoreview.quality_checks.iri.store import TermStore
        from ontoreview.quality_checks.iri.validate import Validator
        db.parent.mkdir(parents=True, exist_ok=True)
        self.bundle, self.cache = TermStore(bundled_db(), readonly=True), TermStore(db)
        self.v = Validator(self.bundle, self.cache, load_catalog(None), offline=not online,
                           providers=None if online else [], budget=600 if online else None)

    def validate(self, iri: str, roles) -> dict:
        return self.v.validate(iri, set(roles))

    def close(self):
        self.bundle.close()
        self.cache.close()


def gold_definition(g: Graph, iri: str) -> tuple[URIRef, object] | None:
    """(property, literal) of the term's definition, English or untagged first."""
    for p in DEF_PROPS:
        lits = [o for o in g.objects(URIRef(iri), p) if hasattr(o, "language")]
        lits.sort(key=lambda o: (o.language not in (None, "en"), len(str(o))))
        if lits and str(lits[0]).strip():
            return p, lits[0]
    return None


def named_objects(g: Graph, iri: str, pred: URIRef) -> list[str]:
    """Named (non-blank) objects of ``iri pred ?o``."""
    return sorted(str(o) for o in g.objects(URIRef(iri), pred) if isinstance(o, URIRef))


def save_json(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
