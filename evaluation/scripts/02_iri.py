"""Step 2: IRI validation and missed-reuse detection on data/iri/altered/ against data/iri/ground_truth.json.

IRI validation uses OntoReview's own reference extraction and Validator. Offline (default) only the bundled
term registry is consulted; --online also allows OLS, BioPortal and direct downloads (results then depend
on the network and the date).

Metrics
  * per defect type: detection rate = injected references that get the expected status, and flag rate =
    injected references that get any status other than `valid`;
  * negatives (valid references left unchanged): false-alarm rate = negatives no longer `valid`;
  * overall precision / recall / F1 of "flagged" (status != valid) over injected defects + negatives;
  * missed reuse: recall of OR029 on the injected local copies, and whether the original IRI is the first
    (hit@1) or among the candidates shown (hit@3); OR029 findings on other terms are listed for review.

    uv run --project ~/Documents/ontology-docs --extra all python scripts/02_iri.py [--online]
Writes results/iri/<mode>/{results.json,summary.md,details.md}.
"""

from __future__ import annotations

import argparse
import json
import time
from collections import Counter, defaultdict

from common import EVAL_DB, RESULTS, ROOT, VERSION, OfflineValidator, iri_references, load, save_json

DATA = ROOT / "data" / "iri"
TYPES = ["typo", "class_as_property", "property_as_class", "deprecated"]


def offline_cfg(L, online: bool):
    ev = L.cfg.evaluation.model_copy(update={"iri_network": online, "reuse_online": online,
                                             "reuse_wikidata": False, "iri_db": str(EVAL_DB)})
    return L.cfg.model_copy(update={"evaluation": ev})


def or029(L, cfg) -> tuple[set[str], dict]:
    """OR029 findings (subjects) and, per own term, the ranked same-kind candidates OntoReview offers."""
    from ontoreview.quality_checks import REGISTRY, run_checks
    from ontoreview.quality_checks.reuse import find_reuse_candidates, online_search, reset_index
    reset_index()
    others = [r.id for r in REGISTRY if r.id != "OR029"]
    cfg_ = cfg.model_copy(update={"checks": cfg.checks.model_copy(update={"disable": others})})
    report = run_checks(L.onto, L.loaded.graph, cfg_)
    subjects = {f.subject for f in report.findings if f.rule == "OR029"}
    online = online_search(cfg.evaluation) if cfg.evaluation.reuse_online else None
    cands = {}
    for s in subjects:
        t = L.onto.terms.get(s)
        if t is not None:
            found = [c for c in find_reuse_candidates(t, L.loaded.graph, L.onto, cfg, online)
                     if not c.source.startswith("Wikidata")]
            cands[s] = [c.iri for c in found if c.same_kind] or [c.iri for c in found]
    return subjects, cands


def evaluate(oid: str, gt: dict, validator: OfflineValidator, online: bool) -> dict:
    t0 = time.perf_counter()
    L = load(DATA / "altered" / gt["altered"])
    refs, _ = iri_references(L)
    status = {i: validator.validate(i, r)["status"] for i, r in refs.items()}
    rows = []
    for it in gt["items"]:
        if it["type"] == "missed_reuse":
            continue
        got = status.get(it["altered"], "not_a_reference")
        rows.append({"type": it["type"], "iri": it["altered"], "original": it["original"],
                     "expected": it["expected"]["status"], "got": got,
                     "detected": got == it["expected"]["status"], "flagged": got not in ("valid", "not_a_reference")})
    negatives = [{"iri": n, "got": status.get(n, "not_a_reference")} for n in gt["negatives"]]
    cfg = offline_cfg(L, online)
    subjects, cands = or029(L, cfg)
    reuse = []
    injected = set()
    for it in gt["items"]:
        if it["type"] != "missed_reuse":
            continue
        injected.add(it["altered"])
        ranked = cands.get(it["altered"], [])
        rank = ranked.index(it["original"]) + 1 if it["original"] in ranked else None
        reuse.append({"local": it["altered"], "original": it["original"], "detected": it["altered"] in subjects,
                      "rank": rank, "candidates": ranked[:3]})
    other = sorted((s, cands.get(s, [])[:3]) for s in subjects - injected)
    return {"rows": rows, "negatives": negatives, "reuse": reuse, "other_or029": other,
            "seconds": round(time.perf_counter() - t0, 2)}


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "—"


def summarize(res: dict, mode: str) -> str:
    per_type = defaultdict(Counter)
    tp = fn = fp = tn = 0
    for o in res.values():
        for r in o["rows"]:
            per_type[r["type"]]["n"] += 1
            per_type[r["type"]]["detected"] += r["detected"]
            per_type[r["type"]]["flagged"] += r["flagged"]
            tp, fn = tp + r["flagged"], fn + (not r["flagged"])
        for n in o["negatives"]:
            bad = n["got"] != "valid"
            fp, tn = fp + bad, tn + (not bad)
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0
    lines = [f"# IRI validation and missed reuse ({mode})", "", f"OntoReview {VERSION}.", "",
             "## External-reference defects", "",
             "| defect | expected status | detected (expected status) | flagged (not valid) |", "|---|---|---|---|"]
    expected = {"typo": "unverified", "class_as_property": "type_not_declared",
                "property_as_class": "type_not_declared", "deprecated": "deprecated"}
    for t in TYPES:
        c = per_type[t]
        lines.append(f"| {t} | {expected[t]} | {pct(c['detected'], c['n'])} | {pct(c['flagged'], c['n'])} |")
    lines += ["", f"Negatives (valid references left unchanged): false alarms {pct(fp, fp + tn)}.", "",
              f"Overall (flagged vs. injected + negatives): precision {prec:.3f}, recall {rec:.3f}, F1 {f1:.3f}.", "",
              "| ontology | defects detected | false alarms | seconds |", "|---|---|---|---|"]
    for oid, o in res.items():
        d = sum(r["detected"] for r in o["rows"])
        fa = sum(n["got"] != "valid" for n in o["negatives"])
        lines.append(f"| {oid} | {pct(d, len(o['rows']))} | {pct(fa, len(o['negatives']))} | {o['seconds']} |")
    reuse = [r for o in res.values() for r in o["reuse"]]
    n = len(reuse)
    det = sum(r["detected"] for r in reuse)
    h1 = sum(r["rank"] == 1 for r in reuse)
    h3 = sum(r["rank"] is not None and r["rank"] <= 3 for r in reuse)
    other = sum(len(o["other_or029"]) for o in res.values())
    lines += ["", "## Missed reuse (OR029)", "",
              f"Injected re-created terms: {n}. Detected: {pct(det, n)}. Original IRI ranked first: {pct(h1, n)}; "
              f"among the first three candidates: {pct(h3, n)}.", "",
              f"OR029 findings on terms that were not injected: {other} (listed in details.md for manual review; "
              f"they may be genuine missed reuse in the original ontology).", ""]
    return "\n".join(lines)


def details(res: dict, mode: str) -> str:
    out = [f"# IRI evaluation details ({mode})", ""]
    for oid, o in res.items():
        out += [f"## {oid}", "", "| defect | IRI | expected | detected | got |", "|---|---|---|---|---|"]
        out += [f"| {r['type']} | {r['iri']} | {r['expected']} | {'yes' if r['detected'] else 'no'} | {r['got']} |"
                for r in o["rows"]]
        bad = [n for n in o["negatives"] if n["got"] != "valid"]
        out += ["", f"False alarms on negatives: {len(bad)}" + "".join(f"\n- {n['iri']} → {n['got']}" for n in bad), "",
                "| re-created local term | original IRI | detected | rank | candidates shown |", "|---|---|---|---|---|"]
        out += [f"| {r['local']} | {r['original']} | {'yes' if r['detected'] else 'no'} | {r['rank'] or '—'} | "
                f"{'; '.join(r['candidates'])} |" for r in o["reuse"]]
        if o["other_or029"]:
            out += ["", "Other OR029 findings (not injected, review manually):"]
            out += [f"- {s} → {'; '.join(c)}" for s, c in o["other_or029"]]
        out.append("")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--online", action="store_true", help="also use OLS, BioPortal and downloads")
    args = ap.parse_args()
    mode = "online" if args.online else "offline"
    gt = json.loads((DATA / "ground_truth.json").read_text())["ontologies"]
    out = RESULTS / "iri" / mode
    validator = OfflineValidator(out / "cache.sqlite3", online=args.online)
    res = {}
    try:
        for oid, o in gt.items():
            print(f"… {oid}", flush=True)
            res[oid] = evaluate(oid, o, validator, args.online)
    finally:
        validator.close()
    save_json(res, out / "results.json")
    (out / "summary.md").write_text(summarize(res, mode))
    (out / "details.md").write_text(details(res, mode))
    print(summarize(res, mode))


if __name__ == "__main__":
    main()
