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
    import tempfile
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as f:
            tmp = Path(f.name)
            json.dump(obj, f, indent=2, ensure_ascii=False, default=str)
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def review_sheet(path: Path, keys: tuple[str, ...], fields: list[str], rows: list[dict]) -> list[dict]:
    """Keep verdicts only for unchanged evidence; archive changed and retired rows in the same sheet.

    Returns current rows only. Historical verdicts remain visible but never enter current metrics.
    """
    import csv
    import tempfile
    old = []
    if path.is_file():
        with path.open(newline="") as f:
            old = list(csv.DictReader(f))
    def key(r):
        return tuple(str(r[k]) for k in keys)
    active = {key(r): r for r in old if r.get("status", "current") in ("current", "needs_review")}
    history = [r for r in old if r.get("status", "current") not in ("current", "needs_review")]
    current = []
    for row in rows:
        r = {c: str(row.get(c, "")) for c in fields}
        prev = active.pop(key(r), None)
        unchanged = prev is not None and all(r[c] == prev.get(c, "") for c in fields if c != "verdict")
        if unchanged:
            r["verdict"] = prev.get("verdict", "")
            r["status"] = "current" if r["verdict"].strip() else prev.get("status", "current")
        else:
            r["verdict"] = ""
            r["status"] = "needs_review" if prev else "current"
            if prev:
                history.append(prev | {"status": "superseded"})
        current.append(r)
    history.extend(r | {"status": "retired"} for r in active.values())
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", newline="", dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            w = csv.DictWriter(f, [*fields, "status"], extrasaction="ignore")
            w.writeheader()
            w.writerows(current + history)
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
    return current


# ------------------------------------------------------------------------------------------------ CDI / SI helpers
OBO = "http://purl.obolibrary.org/obo/"


def cdi_namespace(path: Path) -> str:
    """O_D's own IRI prefix for OntoReview's CDI loader: <OBO>ID_ for OBO files (named by their ID), else "auto"."""
    from rdflib import OWL, RDF
    g = Graph().parse(str(path))
    heads = [str(s) for s in g.subjects(RDF.type, OWL.Ontology)]
    if any(h.startswith(OBO) for h in heads):
        return f"{OBO}{path.stem.upper()}_"
    return "auto"


class CachedNLI:
    """OntoReview's zero-shot NLI backend with a disk cache: the same (model, hypothesis, labels, text) is
    scored once, so reruns and parameter sweeps cost nothing. Same interface as ZeroShotNLIBackend."""

    PATH = RESULTS / "nli_cache.json"

    def __init__(self, inner):
        self.inner, self.pipe, self.batch_size = inner, inner.pipe, inner.batch_size
        name = getattr(inner.pipe.model, "name_or_path", "model")
        self.key = json.dumps([name, inner.template, list(inner.levels)])
        self.cache = json.loads(self.PATH.read_text()) if self.PATH.is_file() else {}

    @classmethod
    def load(cls, model: str | None = None, levels=None, template: str | None = None, share=None):
        from ontoreview.quality_checks.cdi import core
        if share is not None:                     # reuse a loaded pipeline with other labels/hypothesis
            inner = core.ZeroShotNLIBackend.__new__(core.ZeroShotNLIBackend)
            inner.pipe, inner.batch_size = share.pipe, share.batch_size
            inner.levels, inner.template = list(levels), template
        else:
            inner = core.ZeroShotNLIBackend(model or core.DEFAULT_NLI_MODEL)
        return cls(inner)

    @property
    def levels(self):
        return self.inner.levels

    def predict_proba(self, texts):
        bucket = self._sync()
        todo = sorted({t for t in texts if t not in bucket})
        if todo:
            for i in range(0, len(todo), 64):
                chunk = todo[i:i + 64]
                updates = dict(zip(chunk, self.inner.predict_proba(chunk), strict=True))
                bucket = self._sync(updates)
                print(f"    scored {min(i + 64, len(todo))}/{len(todo)} texts", flush=True)
        return [bucket[t] for t in texts]

    def _sync(self, updates=None):
        """Merge only newly scored texts under a lock, preserving other instances' buckets."""
        import fcntl
        self.PATH.parent.mkdir(parents=True, exist_ok=True)
        with self.PATH.with_suffix(".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.cache = json.loads(self.PATH.read_text()) if self.PATH.is_file() else {}
            bucket = self.cache.setdefault(self.key, {})
            if updates:
                bucket.update(updates)
                save_json(self.cache, self.PATH)
            return bucket


def ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=xs.__getitem__)
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(x: list[float], y: list[float]) -> float:
    n = len(x)
    if n < 3:
        return float("nan")
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = sum((a - mx) ** 2 for a in x) ** 0.5
    sy = sum((b - my) ** 2 for b in y) ** 0.5
    return sxy / (sx * sy) if sx and sy else float("nan")


def spearman(x: list[float], y: list[float]) -> float:
    return pearson(ranks(x), ranks(y))


def kendall_tau_b(x: list[float], y: list[float]) -> float:
    conc = disc = tx = ty = 0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            dx, dy = x[i] - x[j], y[i] - y[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tx += 1
            elif dy == 0:
                ty += 1
            elif dx * dy > 0:
                conc += 1
            else:
                disc += 1
    den = ((conc + disc + tx) * (conc + disc + ty)) ** 0.5
    return (conc - disc) / den if den else float("nan")


def auc(pos: list[float], neg: list[float]) -> float:
    """P(a random positive scores higher than a random negative), ties count half (= Mann–Whitney U / n1 n2)."""
    if not pos or not neg:
        return float("nan")
    s = sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg)
    return s / (len(pos) * len(neg))


def bootstrap_ci(x: list[float], y: list[float], stat, n: int = 1000, seed: int = 42) -> tuple[float, float]:
    """95% percentile bootstrap interval of stat(x, y) over resampled pairs."""
    import random
    rng = random.Random(seed)
    idx = list(range(len(x)))
    vals = []
    for _ in range(n):
        s = [rng.choice(idx) for _ in idx]
        v = stat([x[i] for i in s], [y[i] for i in s])
        if v == v:
            vals.append(v)
    vals.sort()
    return (vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]) if vals else (float("nan"),) * 2


def fmt(v, d: int = 3) -> str:
    return "–" if v is None or v != v else f"{v:.{d}f}"


MODELS_FILE = ROOT / "models.json"


def load_models(path: Path | str | None = None) -> list[dict]:
    """The model list of a models file (default: models.json in the evaluation folder)."""
    p = Path(path).expanduser() if path else MODELS_FILE
    if not p.is_file():
        raise SystemExit(f"models file not found: {p}")
    try:
        models = json.loads(p.read_text())["models"]
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        raise SystemExit(f"{p}: not a models file with a \"models\" list ({type(e).__name__}: {e})") from None
    names = [m.get("name") for m in models]
    if None in names or len(set(names)) != len(names):
        raise SystemExit(f"{p}: every model needs a unique \"name\"")
    return models
