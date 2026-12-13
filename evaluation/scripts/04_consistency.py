"""Step 4: consistency of domain/range suggestions across repeated runs.

Each property of data/samedomainrange/ (a sample of the domain/range dataset, built by 01_make_datasets.py)
is asked R times (default 3). Every run is a separate Python process
with a different PYTHONHASHSEED, so it checks both sources of variation: the prompt OntoReview builds (must be
byte-identical) and the model's answer to it (temperature 0, or the provider default for models without one).

Two parts
  prompts      no model needed: the prompt is captured R times and compared (sha-256). Always run.
  suggestions  per model in models.json: OntoReview's suggest_domain_range, R times.

Metrics per model, ontology and side (domain/range), over properties answered in every run
  same prompt   prompt identical in all runs
  same top-1    first suggested class identical in all runs
  same top-3    ranked list of up to three classes identical in all runs
  Jaccard@3     mean pairwise overlap of the top-3 sets (1 = same classes, order ignored)
  hit@1 stable  hit@1 the same (all right or all wrong) in all runs

    uv run --project ~/Documents/ontology-docs --extra all python scripts/04_consistency.py --models gpt-6.3-astra
    uv run --project ~/Documents/ontology-docs --extra all python scripts/04_consistency.py --runs 5 --limit 10
    uv run --project ~/Documents/ontology-docs --extra all python scripts/04_consistency.py --prompts-only
    uv run --project ~/Documents/ontology-docs --extra all python scripts/04_consistency.py --summary-only

Results: results/consistency/<model>/run<k>/<ontology>_<which>.jsonl (reruns skip done items)
and results/consistency/summary.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

from common import load_models, RESULTS, ROOT, VERSION, save_json

sys.path.insert(0, str(Path(__file__).parent))
repair = __import__("03_repair")

DATA = ROOT / "data"
OUT = RESULTS / "consistency"
PROMPTS = "prompts only (no model)"


def items(only: list[str] | None, limit: int | None):
    path = DATA / "samedomainrange" / "ground_truth.json"
    if not path.is_file():
        raise SystemExit("data/samedomainrange/ missing: run scripts/01_make_datasets.py samedomainrange")
    gt = json.loads(path.read_text())["ontologies"]
    for oid, o in gt.items():
        if only and oid not in only:
            continue
        for which in ("domain", "range"):
            part = o[which]
            its = sorted(part["items"], key=lambda i: i["iri"])
            yield oid, which, part["altered"], its[:limit] if limit else its


class Capture:
    """A stand-in model that records the prompt and answers nothing."""
    def __init__(self):
        self.user = None

    def generate(self, system, user, schema):
        self.user = user
        return {"choices": []}


# ------------------------------------------------------------------------------------------------ worker (one run)
def worker(args) -> None:
    from ontoreview.fixes.ai import AIError, suggest_domain_range
    if args.model == PROMPTS:
        model, src = {"name": PROMPTS}, None
    else:
        model = next(m for m in load_models(args.models_file) if m["name"] == args.model)
        src = repair.make_source(model)
    for oid, which, altered, its in items(args.ontologies, args.limit):
        path = OUT / model["name"] / f"run{args.run}" / f"{oid}_{which}.jsonl"
        todo = [i for i in its if i["iri"] not in repair.done_ids(path)]
        if not todo:
            continue
        print(f"  run {args.run} {which} {oid}: {len(todo)} properties", flush=True)
        s = repair.session_for(DATA / "samedomainrange" / "altered" / altered)
        for it in todo:
            gold = [g["iri"] for g in it["gold"]]
            rec = {"iri": it["iri"], "which": which, "gold": gold}
            if src is None:
                cap = Capture()
                try:
                    suggest_domain_range(s, it["iri"], which, cap)
                except AIError:
                    pass
                rec |= {"answered": True, "chosen": [],
                        "prompt_sha256": hashlib.sha256((cap.user or "").encode()).hexdigest()[:16]}
            else:
                try:
                    sug = suggest_domain_range(s, it["iri"], which, src)
                    rec |= {"answered": True, "chosen": [o.add[0][2].strip("<>") for o in sug.options],
                            "prompt_sha256": sug.made_by.get("prompt_sha256")}
                except AIError as e:
                    rec |= {"answered": False, "chosen": [], "error": str(e)}
            repair.append(path, rec)


def launch(model: str, run: int, args) -> None:
    cmd = [sys.executable, __file__, "--worker", "--model", model, "--run", str(run)]
    if args.models_file:
        cmd += ["--models-file", str(Path(args.models_file).expanduser().resolve())]
    if args.ontologies:
        cmd += ["--ontologies", *args.ontologies]
    if args.limit:
        cmd += ["--limit", str(args.limit)]
    subprocess.run(cmd, check=True, env=os.environ | {"PYTHONHASHSEED": str(run)})


# ------------------------------------------------------------------------------------------------ summary
def jaccard(a: list, b: list) -> float:
    a, b = set(a[:3]), set(b[:3])
    return len(a & b) / len(a | b) if a | b else 1.0


def stats(runs: list[dict[str, dict]], expected: list[str] | None = None) -> dict:
    """runs: one {iri: record} per run. Only properties present and answered in every run are compared."""
    targets = set(expected) if expected is not None else set().union(*(set(r) for r in runs))
    common_ = targets.intersection(*(set(r) for r in runs)) if runs else set()
    ok = [i for i in common_ if all(r[i]["answered"] for r in runs)]
    complete = sum(bool(targets) and targets <= set(r) for r in runs)
    out = {"n": len(targets), "answered_all": len(ok), "complete_runs": complete}
    if not ok or len(runs) < 2 or complete < 2:
        return out
    recs = [[r[i] for r in runs] for i in ok]
    out["same_prompt"] = sum(len({x.get("prompt_sha256") for x in rs}) == 1 for rs in recs)
    out["same_top1"] = sum(len({tuple(x["chosen"][:1]) for x in rs}) == 1 for rs in recs)
    out["same_top3"] = sum(len({tuple(x["chosen"][:3]) for x in rs}) == 1 for rs in recs)
    out["jaccard"] = repair.mean(jaccard(a["chosen"], b["chosen"]) for rs in recs for a, b in combinations(rs, 2))
    out["hit1_stable"] = sum(len({bool(x["chosen"][:1] and x["chosen"][0] in x["gold"]) for x in rs}) == 1
                             for rs in recs)
    return out


def pct(k: int, n: int) -> str:
    return f"{k}/{n} ({100 * k / n:.0f}%)" if n else "–"


def summarize() -> str:
    lines = ["# Consistency of domain/range suggestions", "", f"OntoReview {VERSION}.", "",
             "Each property is asked in separate runs (one process per run, different PYTHONHASHSEED). Counts are "
             "over properties answered in every run. *Same top-3* compares the ranked list; *Jaccard@3* ignores "
             "order. At least two completed runs are required. Run completion counts include failed answers; "
             "agreement only uses properties answered in every requested run. For the prompts-only row, only "
             "*same prompt* applies.", "",
             "| model | ontology | side | runs | completion | properties | answered in all runs | same prompt | same top-1 "
             "| same top-3 | Jaccard@3 | hit@1 stable |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    models = sorted((p.name for p in OUT.iterdir() if p.is_dir()), key=lambda n: (n != PROMPTS, n)) \
        if OUT.is_dir() else []
    for m in models:
        plan_path = OUT / m / "plan.json"
        plan = json.loads(plan_path.read_text()) if plan_path.is_file() else None
        rundirs = ([OUT / m / f"run{k}" for k in range(plan["runs"])] if plan else
                   sorted(d for d in (OUT / m).iterdir() if d.is_dir() and re.fullmatch(r"run\d+", d.name)))
        if not rundirs:
            continue
        if plan is None:
            lines[4:4] = [f"**{m}:** requested run count unavailable for legacy results; completion below refers "
                          "only to observed run folders.", ""]
        files = sorted(plan["files"] if plan else {f.name for d in rundirs for f in d.glob("*.jsonl")})
        totals = {}
        for fn in files:
            oid, which = fn[:-6].rsplit("_", 1)
            runs = [{r["iri"]: r for r in repair.read(d / fn)} for d in rundirs]
            st = stats(runs, plan["files"][fn] if plan else None)
            for k, v in st.items():
                if k == "complete_runs":
                    totals[k] = min(totals.get(k, v), v)
                elif k != "jaccard":
                    totals[k] = totals.get(k, 0) + v
            totals["_jac"] = totals.get("_jac", 0) + st.get("jaccard", 0) * st["answered_all"]
            lines.append(row(m, oid, which, len(rundirs), st))
        if totals:
            totals["jaccard"] = totals["_jac"] / totals["answered_all"] if totals["answered_all"] else float("nan")
            lines.append(row(f"**{m}**", "**all**", "", len(rundirs), totals))
    return "\n".join(lines) + "\n"


def row(m, oid, which, nruns, st) -> str:
    a = st["answered_all"]
    model_free = PROMPTS in m
    comparable = nruns >= 2 and st["complete_runs"] >= 2
    def cell(k):
        return pct(st[k], a) if comparable and k in st else "–"
    prompt = cell("same_prompt")
    if model_free:
        def cell(k):
            return "–"
    jac = "–" if model_free or not a or not comparable else f"{st['jaccard']:.2f}"
    completion = f"{st['complete_runs']}/{nruns} " + ("complete" if st["complete_runs"] == nruns else "INCOMPLETE")
    return (f"| {m} | {oid} | {which} | {nruns} | {completion} | {st['n']} | {pct(a, st['n'])} | {prompt} "
            f"| {cell('same_top1')} | {cell('same_top3')} | {jac} | {cell('hit1_stable')} |")


# ------------------------------------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models-file", help="JSON file with the model list (default: models.json here)")
    ap.add_argument("--models", nargs="*", help="model names from the models file (default: all enabled)")
    ap.add_argument("--runs", type=int, default=3, help="repeats per property (default 3)")
    ap.add_argument("--ontologies", nargs="*", help="limit to these ontology ids")
    ap.add_argument("--limit", type=int, help="at most this many properties per ontology and side (by IRI)")
    ap.add_argument("--prompts-only", action="store_true", help="only the prompt check, no model")
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--model", help=argparse.SUPPRESS)
    ap.add_argument("--run", type=int, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.worker:
        return worker(args)
    if args.runs < 2:
        ap.error("--runs must be at least 2 for a consistency comparison")
    if not args.summary_only:
        cfg = load_models(args.models_file)
        unknown = sorted(set(args.models or []) - {m["name"] for m in cfg})
        if unknown:
            print(f"Not in the models file: {', '.join(unknown)} (names: {', '.join(m['name'] for m in cfg)})", flush=True)
        names = [PROMPTS] + ([] if args.prompts_only else [m["name"] for m in cfg if (
            m["name"] in args.models if args.models else m.get("enabled", True))])
        for name in names:
            save_json({"runs": args.runs, "files": {
                f"{oid}_{which}.jsonl": [it["iri"] for it in its]
                for oid, which, _, its in items(args.ontologies, args.limit)}}, OUT / name / "plan.json")
            print(f"== {name}", flush=True)
            for k in range(args.runs):
                try:
                    launch(name, k, args)
                except subprocess.CalledProcessError:
                    print(f"  run {k} failed; skipping {name}", flush=True)
                    break
    OUT.mkdir(parents=True, exist_ok=True)
    text = summarize()
    (OUT / "summary.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
