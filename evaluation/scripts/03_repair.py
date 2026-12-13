"""Step 3: AI-assisted repair on held-out definitions and domains/ranges, for every model in models.json.

Calls OntoReview's own repair functions (draft_definition, suggest_domain_range) on the altered ontologies,
so prompts, JSON schemas, candidate lists and the retry are exactly those of the tool.

Metrics
  definition   answered (a usable answer after OntoReview's one retry), genus–differentia form
               ("A/An … that/which …"), gold parent named in the definition's head (first 12 words),
               semantic similarity to the gold definition (embedding cosine; mean, share >= --sim-threshold
               (0.90) and the distribution below it), ROUGE-L F1 and token F1, mean latency; a CSV for
               expert rating with the similarity per term.
  domainrange  answered (at least one choice that is a class of the ontology, or an allowed XSD type; OntoReview
               accepts any of them, not only the ones it listed), hit@1 and hit@3 (a gold IRI among the model's
               ranked choices), split by whether the gold class is shown in the prompt (OntoReview lists the 80 classes most
               relevant to the property, the same in every run), mean latency.
               --hide-definition removes the property's definition from the prompt (leakage ablation).
               A "ranking-only (no model)" row takes OntoReview's first three ranked candidates without any model,
               to show how much of a model's hit rate the ranking alone gives.

    uv run --project ~/Documents/ontology-docs --extra all python scripts/03_repair.py                # all enabled models
    uv run --project ~/Documents/ontology-docs --extra all python scripts/03_repair.py --models qwen2.5-3b --tasks definition
    uv run --project ~/Documents/ontology-docs --extra all python scripts/03_repair.py --summary-only

Results: results/repair/<model>/<task>/<ontology>[_<which>].jsonl (one line per item; reruns skip done items)
and results/repair/summary.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import time
from pathlib import Path
from types import SimpleNamespace

from common import load_models, RESULTS, ROOT, VERSION, load, prompt_classes

DATA = ROOT / "data"
OUT = RESULTS / "repair"
XSD = "http://www.w3.org/2001/XMLSchema#"
STOP = set("a an the of or and to in on for by with is are be that which who whose as at from its it this".split())


# ------------------------------------------------------------------------------------------------ models
def make_source(m: dict):
    from ontoreview.config import AIConfig
    from ontoreview.fixes.ai.sources import make_source as or_make_source
    p = m["provider"]
    kw = {"timeout": float(m.get("timeout", 300))}
    if p == "ollama":
        kw |= {"ollama_model": m["model"], "ollama_url": m.get("url", "http://localhost:11434")}
    elif p == "hf":
        kw |= {"hf_model": m["model"]}
    elif p == "api":
        kw |= {"api_provider": m.get("api_provider", "openai"), "api_model": m["model"],
               "api_base_url": m.get("base_url", ""),
               "api_key": os.environ.get(m["api_key_env"]) if m.get("api_key_env") else None}
    else:
        raise ValueError(f"unknown provider {p}")
    src = or_make_source(p, AIConfig(**kw))
    ok, why = src.available()
    if not ok:
        raise RuntimeError(f"{m['name']}: not available ({why})")
    return src


# ------------------------------------------------------------------------------------------------ text metrics
def tokens(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower())


def rouge_l(a: str, b: str) -> float:
    x, y = tokens(a), tokens(b)
    if not x or not y:
        return 0.0
    prev = [0] * (len(y) + 1)
    for xi in x:
        cur = [0]
        for j, yj in enumerate(y):
            cur.append(prev[j] + 1 if xi == yj else max(prev[j + 1], cur[j]))
        prev = cur
    lcs = prev[-1]
    p, r = lcs / len(x), lcs / len(y)
    return 2 * p * r / (p + r) if p + r else 0.0


def token_f1(a: str, b: str) -> float:
    x = [t for t in tokens(a) if t not in STOP]
    y = [t for t in tokens(b) if t not in STOP]
    common = sum(min(x.count(t), y.count(t)) for t in set(x))
    if not common:
        return 0.0
    p, r = common / len(x), common / len(y)
    return 2 * p * r / (p + r)


FORM = re.compile(r"^\s*(a|an)\s+.+?\b(that|which|who|whose|in which|where)\b", re.I | re.S)


def genus_in_head(text: str, parents: list[dict]) -> bool | None:
    """A gold parent's label, as a complete token sequence, within the first 12 tokens (so "art" does not
    match "party")."""
    if not parents:
        return None
    head = tokens(text)[:12]
    for p in parents:
        lab = tokens(p["label"])
        if lab and any(head[i:i + len(lab)] == lab for i in range(len(head) - len(lab) + 1)):
            return True
    return False


# ------------------------------------------------------------------------------------------------ semantic similarity
SIM_MODEL = "sentence-transformers/all-mpnet-base-v2"
SIM_THRESHOLD = 0.90
SIM_BANDS = (0.80, 0.70)          # reported below the threshold: [0.80, thr), [0.70, 0.80), < 0.70


class Similarity:
    """Cosine similarity of sentence embeddings between a generated and a gold definition.

    Scores are cached in results/repair/similarity_cache.json per (embedding model, gold, generated text), so
    rebuilding the summary does not embed again. Needs sentence-transformers (OntoReview's `cdi` extra); without
    it, similarity is reported as unavailable."""

    def __init__(self, model: str = SIM_MODEL):
        import hashlib
        self.model_name, self._hash = model, hashlib.sha1
        self.path = OUT / "similarity_cache.json"
        self.cache = json.loads(self.path.read_text()) if self.path.is_file() else {}
        self.model, self.error = None, None

    def _key(self, gold: str, text: str) -> str:
        return self._hash(f"{self.model_name}\0{gold}\0{text}".encode()).hexdigest()

    def prepare(self, pairs: list[tuple[str, str]]) -> None:
        todo = list({self._key(g, t): (g, t) for g, t in pairs if self._key(g, t) not in self.cache}.items())
        if not todo or self.error:
            return
        if self.model is None:
            try:
                from sentence_transformers import SentenceTransformer
                print(f"  embedding with {self.model_name} (downloaded on first use)", flush=True)
                self.model = SentenceTransformer(self.model_name)
            except Exception as e:  # noqa: BLE001 - similarity is optional
                self.error = f"{type(e).__name__}: {e}"
                return
        golds = self.model.encode([g for _, (g, _) in todo], normalize_embeddings=True, batch_size=32)
        texts = self.model.encode([t for _, (_, t) in todo], normalize_embeddings=True, batch_size=32)
        for (k, _), a, b in zip(todo, golds, texts):
            self.cache[k] = round(float((a * b).sum()), 4)
        OUT.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.cache))

    def score(self, gold: str, text: str) -> float | None:
        return self.cache.get(self._key(gold, text))


SIM: Similarity | None = None


def sim_of(r: dict) -> float | None:
    return SIM.score(r["gold"], r["text"]) if SIM is not None and r.get("answered") else None


# ------------------------------------------------------------------------------------------------ runs
def done_ids(path: Path) -> set[str]:
    return {r["iri"] for r in read(path)}


def append(path: Path, rec: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    read(path)  # recover an interrupted trailing write before appending
    with path.open("a+b") as f:
        if f.tell():
            f.seek(-1, 2)
            if f.read(1) != b"\n":
                f.write(b"\n")
        f.write((json.dumps(rec, ensure_ascii=False) + "\n").encode("utf-8"))


def session_for(path: Path, hide_definition: bool = False):
    L = load(path)
    if hide_definition:
        for t in L.onto.terms.values():
            t.definition = None
    return SimpleNamespace(onto=L.onto, graph=L.loaded.graph)


def run_definitions(model: dict, src, only: list[str] | None) -> None:
    from ontoreview.fixes.ai import AIError, draft_definition
    gt = json.loads((DATA / "definition" / "ground_truth.json").read_text())["ontologies"]
    for oid, o in gt.items():
        if only and oid not in only:
            continue
        path = OUT / model["name"] / "definition" / f"{oid}.jsonl"
        todo = [i for i in o["items"] if i["iri"] not in done_ids(path)]
        if not todo:
            continue
        print(f"  definition {oid}: {len(todo)} terms", flush=True)
        s = session_for(DATA / "definition" / "altered" / o["altered"])
        for it in todo:
            t0 = time.perf_counter()
            rec = {"iri": it["iri"], "label": it["label"], "gold": it["gold"], "parents": it["parents"]}
            try:
                sug = draft_definition(s, it["iri"], src)
                from rdflib.util import from_n3
                text = str(from_n3(sug.options[0].add[0][2])) if sug.options else ""
                rec |={"answered": True, "text": text, "made_by": sug.made_by}
            except AIError as e:
                rec |= {"answered": False, "error": str(e)}
            rec["seconds"] = round(time.perf_counter() - t0, 2)
            append(path, rec)


def run_domainrange(model: dict, src, only: list[str] | None, hide_definition: bool) -> None:
    from ontoreview.fixes.ai import AIError, suggest_domain_range
    gt = json.loads((DATA / "domainrange" / "ground_truth.json").read_text())["ontologies"]
    cond = "nodef" if hide_definition else "def"
    for oid, o in gt.items():
        if only and oid not in only:
            continue
        for which in ("domain", "range"):
            part = o[which]
            path = OUT / model["name"] / f"domainrange_{cond}" / f"{oid}_{which}.jsonl"
            todo = [i for i in part["items"] if i["iri"] not in done_ids(path)]
            if not todo:
                continue
            print(f"  {which} {oid}: {len(todo)} properties", flush=True)
            s = session_for(DATA / "domainrange" / "altered" / part["altered"], hide_definition)
            for it in todo:
                t0 = time.perf_counter()
                gold = [g["iri"] for g in it["gold"]]
                rec = {"iri": it["iri"], "label": it["label"], "which": which, "gold": gold,
                       "gold_in_prompt_list": any(g.startswith(XSD) for g in gold) or bool(
                           set(gold) & set(prompt_classes(s.onto, s.onto.terms[it["iri"]], which)))}
                try:
                    sug = suggest_domain_range(s, it["iri"], which, src)
                    chosen = [o_.add[0][2].strip("<>") for o_ in sug.options]
                    rec |= {"answered": True, "chosen": chosen, "made_by": sug.made_by}
                except AIError as e:
                    rec |= {"answered": False, "chosen": [], "error": str(e)}
                rec["hit1"] = bool(rec["chosen"][:1] and rec["chosen"][0] in gold)
                rec["hit3"] = any(c in gold for c in rec["chosen"][:3])
                rec["seconds"] = round(time.perf_counter() - t0, 2)
                append(path, rec)


BASELINE = "ranking-only (no model)"
XSD_ORDER = [f"{XSD}{x}" for x in ("string", "boolean", "integer", "decimal", "double", "dateTime", "date", "anyURI")]


def run_ranking_baseline(only: list[str] | None, hide_definition: bool) -> None:
    """Domain/range "choices" without any model: the first three candidates of OntoReview's own list (its
    relevance ranking; the fixed XSD order for datatype ranges). Shows how much of a model's hit rate the
    ranking alone already gives."""
    gt = json.loads((DATA / "domainrange" / "ground_truth.json").read_text())["ontologies"]
    cond = "nodef" if hide_definition else "def"
    for oid, o in gt.items():
        if only and oid not in only:
            continue
        for which in ("domain", "range"):
            part = o[which]
            path = OUT / BASELINE / f"domainrange_{cond}" / f"{oid}_{which}.jsonl"
            if path.is_file():
                path.unlink()                       # cheap and deterministic: always recomputed
            s = session_for(DATA / "domainrange" / "altered" / part["altered"], hide_definition)
            for it in part["items"]:
                t = s.onto.terms[it["iri"]]
                gold = [g["iri"] for g in it["gold"]]
                chosen = XSD_ORDER[:3] if which == "range" and t.kind == "datatype_property" else \
                    prompt_classes(s.onto, t, which)[:3]
                append(path, {"iri": it["iri"], "label": it["label"], "which": which, "gold": gold,
                              "gold_in_prompt_list": any(g.startswith(XSD) for g in gold) or bool(
                                  set(gold) & set(prompt_classes(s.onto, t, which))),
                              "answered": bool(chosen), "chosen": chosen, "hit1": bool(chosen[:1] and chosen[0] in gold),
                              "hit3": any(c in gold for c in chosen[:3]), "seconds": 0.0})


# ------------------------------------------------------------------------------------------------ summary
def read(path: Path) -> list[dict]:
    """Recover only an unterminated, malformed final record; other corruption remains an error."""
    import tempfile
    import warnings
    if not path.is_file():
        return []
    lines = path.read_bytes().splitlines(keepends=True)
    rows, offset = [], 0
    for i, line in enumerate(lines):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except (json.JSONDecodeError, UnicodeDecodeError):
                if i != len(lines) - 1 or line.endswith(b"\n"):
                    raise
                with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".incomplete-",
                                                 suffix=".bak", delete=False) as backup:
                    backup.write(line)
                with path.open("r+b") as f:
                    f.truncate(offset)
                warnings.warn(f"Recovered incomplete final record in {path}; saved fragment to {backup.name}",
                              RuntimeWarning, stacklevel=2)
                break
        offset += len(line)
    return rows


def similarity_bands() -> list[tuple[str, float, float]]:
    """Disjoint bins for any cosine threshold, retaining standard cutoffs below it."""
    if not -1 <= SIM_THRESHOLD <= 1:
        raise ValueError("similarity threshold must be between -1 and 1")
    bounds = [SIM_THRESHOLD, *(b for b in SIM_BANDS if b < SIM_THRESHOLD)]
    return ([(f"≥ {SIM_THRESHOLD:.2f}", SIM_THRESHOLD, float("inf"))]
            + [(f"{lo:.2f}–{hi:.2f}", lo, hi) for hi, lo in zip(bounds, bounds[1:])]
            + [(f"< {bounds[-1]:.2f}", -float("inf"), bounds[-1])])


def mean(xs) -> float:
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def summarize() -> str:
    lines = ["# AI-assisted repair", "", f"OntoReview {VERSION}.", ""]
    models = sorted(p.name for p in OUT.iterdir() if p.is_dir()) if OUT.is_dir() else []
    if SIM is not None:
        SIM.prepare([(r["gold"], r["text"]) for m in models for f in (OUT / m / "definition").glob("*.jsonl")
                     for r in read(f) if r.get("answered")])
    bands = similarity_bands()
    thr = f"{SIM_THRESHOLD:.2f}"
    note = (f"Semantic similarity: cosine of `{SIM.model_name}` embeddings between the generated and the gold "
            f"definition (1 = same meaning). **≥ {thr}** is the share of answered terms at or above the threshold; "
            f"the next columns show how the rest are distributed." if SIM is not None and not SIM.error else
            f"Semantic similarity unavailable ({SIM.error if SIM else 'disabled'}); run with OntoReview's `cdi` extra.")
    lines += ["## Definitions", "", note, "",
              f"| model | ontology | n | answered | genus–differentia form | gold parent in head | similarity (mean) | "
              + " | ".join(label for label, _, _ in bands) + " | ROUGE-L | token F1 | s/term |",
              "|" + "---|" * (10 + len(bands))]
    for m in models:
        rows_all = []
        for f in sorted((OUT / m / "definition").glob("*.jsonl")):
            rows = read(f)
            rows_all += rows
            lines.append(_def_row(m, f.stem, rows))
        if rows_all:
            lines.append(_def_row(m, "**all**", rows_all))
    for cond, title in (("def", "with the property's definition"), ("nodef", "without the property's definition")):
        lines += ["", f"## Domains and ranges ({title})", "",
                  "| model | ontology | which | n | answered | hit@1 | hit@3 | hit@3 (gold shown) | gold not shown | hit@3 (gold not shown) | s/item |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for m in models:
            rows_all = {"domain": [], "range": []}
            for f in sorted((OUT / m / f"domainrange_{cond}").glob("*.jsonl")):
                rows = read(f)
                which = f.stem.rsplit("_", 1)[1]
                rows_all[which] += rows
                lines.append(_dr_row(m, f.stem.rsplit("_", 1)[0], which, rows))
            for which, rows in rows_all.items():
                if rows:
                    lines.append(_dr_row(m, "**all**", which, rows))
    return "\n".join(lines) + "\n"


def _pct(xs) -> str:
    xs = [x for x in xs if x is not None]
    return f"{100 * sum(xs) / len(xs):.0f}%" if xs else "—"


def _def_row(m, oid, rows) -> str:
    ok = [r for r in rows if r.get("answered")]
    sims = [x for x in (sim_of(r) for r in ok) if x is not None]
    def band(a, b):
        return _pct([a <= x < b for x in sims]) if sims else "—"
    distribution = " | ".join(band(a, b) for _, a, b in similarity_bands())
    return (f"| {m} | {oid} | {len(rows)} | {_pct([r.get('answered') for r in rows])} | "
            f"{_pct([bool(FORM.match(r['text'])) for r in ok])} | "
            f"{_pct([genus_in_head(r['text'], r['parents']) for r in ok])} | "
            f"{(f'{mean(sims):.2f}' if sims else '—')} | {distribution} | "
            f"{mean(rouge_l(r['text'], r['gold']) for r in ok):.2f} | {mean(token_f1(r['text'], r['gold']) for r in ok):.2f} | "
            f"{mean(r['seconds'] for r in rows):.1f} |")


def _dr_row(m, oid, which, rows) -> str:
    shown = [r for r in rows if r["gold_in_prompt_list"]]
    hidden = [r for r in rows if not r["gold_in_prompt_list"]]
    return (f"| {m} | {oid} | {which} | {len(rows)} | {_pct([r['answered'] for r in rows])} | "
            f"{_pct([r['hit1'] for r in rows])} | {_pct([r['hit3'] for r in rows])} | "
            f"{_pct([r['hit3'] for r in shown])} | {len(hidden)} | {_pct([r['hit3'] for r in hidden])} | "
            f"{mean(r['seconds'] for r in rows):.1f} |")


RATING_HEAD = ["ontology_term", "label", "gold_parents", "gold_definition", "generated_definition",
               "semantic_similarity", "correct (1-5)", "genus correct (y/n)", "notes"]
RATING_COLS = RATING_HEAD[6:]          # filled in by the rater; never overwritten


def rating_sheets() -> None:
    """Per model, a CSV of definitions for expert rating. Existing ratings and notes are kept: rows are matched
    by term IRI, and only new terms are added (with blank rating columns). A rating whose generated definition
    has changed since it was given is kept and flagged in the notes."""
    for d in OUT.glob("*/definition"):
        rows = [r for f in sorted(d.glob("*.jsonl")) for r in read(f)]
        if not rows:
            continue
        path = d.parent / "definition_rating.csv"
        old: dict[str, dict] = {}
        if path.is_file():
            with path.open(newline="") as f:
                old = {r["ontology_term"]: r for r in csv.DictReader(f)}
        tmp = path.with_suffix(".csv.tmp")
        with tmp.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(RATING_HEAD)
            for r in rows:
                text = r.get("text", f"[no answer: {r.get('error', '')}]")
                prev = old.get(r["iri"], {})
                kept = [prev.get(c, "") for c in RATING_COLS]
                if prev and prev.get("generated_definition") not in (None, text) and any(kept[:2]):
                    kept[2] = (kept[2] + " " if kept[2] else "") + "[definition changed since rated]"
                sim = sim_of(r)
                w.writerow([r["iri"], r["label"], "; ".join(p["label"] for p in r["parents"]), r["gold"], text,
                            "" if sim is None else f"{sim:.3f}", *kept])
            for iri, prev in old.items():          # rated terms no longer in the results: keep them, at the end
                if iri not in {r["iri"] for r in rows}:
                    w.writerow([prev.get(c, "") for c in RATING_HEAD])
        tmp.replace(path)


def main() -> None:
    global SIM, SIM_THRESHOLD
    ap = argparse.ArgumentParser()
    ap.add_argument("--models-file", help="JSON file with the model list (default: models.json here)")
    ap.add_argument("--models", nargs="*", help="model names from the models file (default: all enabled)")
    ap.add_argument("--tasks", nargs="*", default=["definition", "domainrange"], choices=["definition", "domainrange"])
    ap.add_argument("--ontologies", nargs="*", help="limit to these ontology ids")
    ap.add_argument("--hide-definition", action="store_true", help="domain/range without the property's definition")
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--sim-model", default=SIM_MODEL, help=f"embedding model for semantic similarity (default {SIM_MODEL})")
    ap.add_argument("--sim-threshold", type=float, default=SIM_THRESHOLD,
                    help=f"similarity counted as a match (default {SIM_THRESHOLD})")
    ap.add_argument("--no-similarity", action="store_true", help="skip semantic similarity")
    args = ap.parse_args()
    if not -1 <= args.sim_threshold <= 1:
        ap.error("--sim-threshold must be between -1 and 1")
    SIM_THRESHOLD = args.sim_threshold
    SIM = None if args.no_similarity else Similarity(args.sim_model)
    if not args.summary_only:
        cfg = load_models(args.models_file)
        chosen = [m for m in cfg if (m["name"] in args.models if args.models else m.get("enabled", True))]
        unknown = sorted(set(args.models or []) - {m["name"] for m in cfg})
        if unknown:
            print(f"Not in the models file: {', '.join(unknown)} (names: {', '.join(m['name'] for m in cfg)})", flush=True)
        for m in chosen:
            print(f"== {m['name']} ({m['provider']}: {m['model']})", flush=True)
            try:
                src = make_source(m)
            except Exception as e:  # noqa: BLE001 - skip unavailable models, run the others
                print(f"  skipped: {e}", flush=True)
                continue
            if "definition" in args.tasks:
                run_definitions(m, src, args.ontologies)
            if "domainrange" in args.tasks:
                run_domainrange(m, src, args.ontologies, args.hide_definition)
        if "domainrange" in args.tasks:
            run_ranking_baseline(args.ontologies, args.hide_definition)
    OUT.mkdir(parents=True, exist_ok=True)
    text = summarize()
    (OUT / "summary.md").write_text(text)
    rating_sheets()
    print(text)


if __name__ == "__main__":
    main()
