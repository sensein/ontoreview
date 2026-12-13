"""Step 3: AI-assisted repair on held-out definitions and domains/ranges, for every model in models.json.

Calls OntoReview's own repair functions (draft_definition, suggest_domain_range) on the altered ontologies,
so prompts, JSON schemas, candidate lists and the retry are exactly those of the tool.

Metrics
  definition   answered (a usable answer after OntoReview's one retry), genus–differentia form
               ("A/An … that/which …"), gold parent named in the definition's head (first 12 words),
               ROUGE-L F1 and token F1 against the gold definition, mean latency; a CSV for expert rating.
  domainrange  answered, hit@1 and hit@3 (a gold IRI among the model's ranked choices), split by whether the
               gold class is among the classes the prompt lists (OntoReview shows at most 80), mean latency.
               --hide-definition removes the property's definition from the prompt (leakage ablation).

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

from common import RESULTS, ROOT, load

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
    if not parents:
        return None
    head = " ".join(tokens(text)[:12])
    return any(" ".join(tokens(p["label"])) and " ".join(tokens(p["label"])) in head for p in parents)


# ------------------------------------------------------------------------------------------------ runs
def done_ids(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    return {json.loads(line)["iri"] for line in path.read_text().splitlines() if line.strip()}


def append(path: Path, rec: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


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
            # the classes this run's prompt actually lists (same expression and limit as suggest_domain_range);
            # term order can differ between Python runs, so this is decided here, not in the dataset
            listed = set([c.iri for c in s.onto.terms.values() if c.kind == "class" and not c.imported][:80])
            for it in todo:
                t0 = time.perf_counter()
                gold = [g["iri"] for g in it["gold"]]
                rec = {"iri": it["iri"], "label": it["label"], "which": which, "gold": gold,
                       "gold_in_prompt_list": any(g in listed or g.startswith(XSD) for g in gold)}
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


# ------------------------------------------------------------------------------------------------ summary
def read(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.is_file() else []


def mean(xs) -> float:
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def summarize() -> str:
    lines = ["# AI-assisted repair", ""]
    models = sorted(p.name for p in OUT.iterdir() if p.is_dir()) if OUT.is_dir() else []
    lines += ["## Definitions", "",
              "| model | ontology | n | answered | genus–differentia form | gold parent in head | ROUGE-L | token F1 | s/term |",
              "|---|---|---|---|---|---|---|---|---|"]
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
                  "| model | ontology | which | n | answered | hit@1 | hit@3 | hit@3 (gold listed) | gold not listed | s/item |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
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
    return (f"| {m} | {oid} | {len(rows)} | {_pct([r.get('answered') for r in rows])} | "
            f"{_pct([bool(FORM.match(r['text'])) for r in ok])} | "
            f"{_pct([genus_in_head(r['text'], r['parents']) for r in ok])} | "
            f"{mean(rouge_l(r['text'], r['gold']) for r in ok):.2f} | {mean(token_f1(r['text'], r['gold']) for r in ok):.2f} | "
            f"{mean(r['seconds'] for r in rows):.1f} |")


def _dr_row(m, oid, which, rows) -> str:
    listed = [r for r in rows if r["gold_in_prompt_list"]]
    return (f"| {m} | {oid} | {which} | {len(rows)} | {_pct([r['answered'] for r in rows])} | "
            f"{_pct([r['hit1'] for r in rows])} | {_pct([r['hit3'] for r in rows])} | "
            f"{_pct([r['hit3'] for r in listed])} | {len(rows) - len(listed)} | {mean(r['seconds'] for r in rows):.1f} |")


def rating_sheets() -> None:
    """Per model, a CSV of definitions for expert rating (blank rating columns)."""
    for d in OUT.glob("*/definition"):
        rows = [r for f in sorted(d.glob("*.jsonl")) for r in read(f)]
        if not rows:
            continue
        with (d.parent / "definition_rating.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["ontology_term", "label", "gold_parents", "gold_definition", "generated_definition",
                        "correct (1-5)", "genus correct (y/n)", "notes"])
            for r in rows:
                w.writerow([r["iri"], r["label"], "; ".join(p["label"] for p in r["parents"]), r["gold"],
                            r.get("text", f"[no answer: {r.get('error', '')}]"), "", "", ""])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", help="model names from models.json (default: all enabled)")
    ap.add_argument("--tasks", nargs="*", default=["definition", "domainrange"], choices=["definition", "domainrange"])
    ap.add_argument("--ontologies", nargs="*", help="limit to these ontology ids")
    ap.add_argument("--hide-definition", action="store_true", help="domain/range without the property's definition")
    ap.add_argument("--summary-only", action="store_true")
    args = ap.parse_args()
    if not args.summary_only:
        cfg = json.loads((ROOT / "models.json").read_text())["models"]
        chosen = [m for m in cfg if (m["name"] in args.models if args.models else m.get("enabled", True))]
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
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.md").write_text(summarize())
    rating_sheets()
    print(summarize())


if __name__ == "__main__":
    main()
