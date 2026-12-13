"""Step 6: is the scientific domain dom(O_d) that OntoReview assigns to a reference ontology right?

Scientific interoperability counts domains, so a wrong dom(O_d) changes SI directly. When a reference ontology
has no repository metadata, OntoReview classifies its title and description into the OECD fields of science
with its zero-shot classifier (si.DomainClassifier) and keeps the top field if p >= p_min (default 0.15).

Gold: OLS ontologies whose OLS `domain` metadata maps to an OECD field through OntoReview's own crosswalk
(upper-level and unmapped ones are left out). The metadata is hidden, and the classifier sees the title and
description only, as it does in the tool.

Reported: top-1 accuracy over the second-level fields (correct = the predicted field is one of the gold fields)
and over the six first-level fields, against two baselines (chance, and always the most frequent gold field);
coverage (share assigned) and accuracy at several p_min; accuracy per gold field (the OLS labels are
unbalanced, so the macro average is reported too).

Error review: data/domains/error_review.csv lists every misclassified ontology. Check them by hand and write
in `verdict` one of: classifier (the prediction is wrong), metadata (the OLS label is wrong or too narrow, the
prediction is right), both (both are defensible). Verdicts are kept on reruns and counted in the summary.

    python scripts/06_domains.py              # uses data/domains/ols_ontologies.json (fetched once)
    python scripts/06_domains.py --refresh    # fetch the OLS list again (changes the gold set)

Results: results/domains/summary.md and per_ontology.csv. Model scores are cached in results/nli_cache.json.
"""

from __future__ import annotations

import argparse
import csv
import json
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone

from common import RESULTS, ROOT, VERSION, CachedNLI, fmt, review_sheet, save_json

DATA = ROOT / "data" / "domains"
SNAPSHOT = DATA / "ols_ontologies.json"
OUT = RESULTS / "domains"
OLS = "https://www.ebi.ac.uk/ols4/api/v2/ontologies"
P_MINS = (0.0, 0.15, 0.3, 0.5)


def text(v) -> str:
    if isinstance(v, list):
        v = v[0] if v else ""
    if isinstance(v, dict):
        v = v.get("value") or next(iter(v.values()), "")
    return str(v or "").strip()


def fetch() -> None:
    rows, page = [], 0
    while True:
        req = urllib.request.Request(f"{OLS}?size=100&page={page}", headers={"User-Agent": "ontoreview-evaluation"})
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r)
        els = d.get("elements", [])
        for e in els:
            dom = e.get("domain")
            rows.append({"id": e.get("ontologyId"), "title": text(e.get("title")),
                         "description": text(e.get("description")),
                         "domain": dom if isinstance(dom, str) else ", ".join(map(str, dom or []))})
        page += 1
        if not els or page >= d.get("totalPages", 0):
            break
    save_json({"source": OLS, "fetched": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "ontologies": sorted(rows, key=lambda r: r["id"])}, SNAPSHOT)
    print(f"saved {len(rows)} OLS ontologies to {SNAPSHOT}", flush=True)


def main() -> None:
    from ontoreview.quality_checks.cdi.si import OECD_FOS, DomainClassifier, _crosswalk, fos_label
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="fetch the OLS ontology list again")
    ap.add_argument("--model", help="zero-shot NLI model (default: OntoReview's)")
    args = ap.parse_args()
    if args.refresh or not SNAPSHOT.is_file():
        fetch()
    snap = json.loads(SNAPSHOT.read_text())
    gold = []
    skipped = defaultdict(int)
    for o in snap["ontologies"]:
        codes, upper = _crosswalk(o["domain"])
        text_ = ". ".join(x for x in (o["title"], o["description"]) if x).strip()
        if upper:
            skipped["upper-level"] += 1
        elif not codes:
            skipped["no domain or unmapped" if not o["domain"] else f"unmapped: {o['domain']}"] += 1
        elif not text_:
            skipped["no title or description"] += 1
        else:
            gold.append(o | {"gold": codes, "text": text_[:1000]})

    clf = DomainClassifier.__new__(DomainClassifier)
    clf.codes = [c for c, n in OECD_FOS.items() if not n.startswith("Other")]       # as in the tool
    base = CachedNLI.load(args.model)
    clf.clf = CachedNLI.load(levels=[OECD_FOS[c] for c in clf.codes], template="This ontology is about {}.",
                             share=base)
    print(f"classifying {len(gold)} ontologies", flush=True)
    preds = clf.classify([g["text"] for g in gold])

    rows = []
    for g, (code, p) in zip(gold, preds, strict=True):
        rows.append({"id": g["id"], "title": g["title"], "ols_domain": g["domain"], "gold": " ".join(g["gold"]),
                     "predicted": code, "p": round(p, 4), "correct": code in g["gold"],
                     "correct_level1": code.split(".")[0] in {c.split(".")[0] for c in g["gold"]}})
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "per_ontology.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]) if rows else ["id"])
        w.writeheader()
        w.writerows(rows)

    # the error review sheet (human input, kept on reruns)
    review = DATA / "error_review.csv"
    by_id = {g["id"]: g for g in gold}
    errors = [r for r in rows if not r["correct"]]
    current = review_sheet(review, ("id",),
                           ["id", "title", "description", "ols_domain", "gold", "predicted", "p", "verdict"],
                           [{"id": r["id"], "title": r["title"],
                             "description": by_id[r["id"]]["description"][:400],
                             "ols_domain": r["ols_domain"], "gold": " ".join(fos_label(c) for c in r["gold"].split()),
                             "predicted": fos_label(r["predicted"]), "p": r["p"]} for r in errors])
    verdicts = {r["id"]: r["verdict"].strip().lower() for r in current if r["verdict"].strip()}

    n = len(rows)
    model = getattr(base.pipe.model, "name_or_path", args.model)
    lines = ["# Scientific-domain assignment of reference ontologies", "",
             f"OntoReview {VERSION}; model `{model}`. Gold: OLS `domain` metadata mapped to OECD fields by "
             f"OntoReview's crosswalk ({snap['source']}, fetched {snap['fetched']}). {n} of "
             f"{len(snap['ontologies'])} OLS ontologies have a mapped domain; left out: "
             + ", ".join(f"{k} {v}" for k, v in sorted(skipped.items())) + ".", "",
             "| p_min | assigned | accuracy (42 fields) | accuracy (6 first-level fields) |", "|---:|---:|---:|---:|"]
    for pm in P_MINS:
        kept = [r for r in rows if r["p"] >= pm]
        acc = sum(r["correct"] for r in kept) / len(kept) if kept else float("nan")
        acc1 = sum(r["correct_level1"] for r in kept) / len(kept) if kept else float("nan")
        mark = " (default)" if pm == 0.15 else ""
        lines.append(f"| {pm}{mark} | {len(kept)}/{n} | {fmt(acc, 2)} | {fmt(acc1, 2)} |")
    freq = defaultdict(int)
    for r in rows:
        for c in r["gold"].split():
            freq[c] += 1
    major = max(freq, key=freq.get) if freq else None
    maj_acc = sum(major in r["gold"].split() for r in rows) / n if n else float("nan")
    lines += ["", f"Baselines (all {n}): chance {fmt(1 / len(clf.codes), 2)} (1 of {len(clf.codes)} fields); always the "
              f"most frequent gold field ({fos_label(major) if major else '–'}) {fmt(maj_acc, 2)}. The classifier is "
              "useful only above both.", "",
              "Accuracy among assigned ontologies; an ontology below p_min gets no domain and is ignored by SI.",
              "", "| gold field | ontologies | correct (p_min 0) | most frequent prediction |", "|---|---:|---:|---|"]
    per = defaultdict(list)
    for r in rows:
        for c in r["gold"].split():
            per[c].append(r)
    macro = []
    for c in sorted(per, key=lambda c: -len(per[c])):
        rs = per[c]
        ok = sum(r["correct"] for r in rs)
        macro.append(ok / len(rs))
        top = max({r["predicted"] for r in rs}, key=lambda x: sum(r["predicted"] == x for r in rs))
        lines.append(f"| {fos_label(c)} | {len(rs)} | {ok}/{len(rs)} | {fos_label(top)} |")
    lines += ["", f"Macro-averaged accuracy over gold fields (p_min 0): {fmt(sum(macro) / len(macro) if macro else float('nan'), 2)}.", ""]
    from collections import Counter
    vc = Counter(verdicts.values())
    lines += ["## Error review", "",
              f"{len(errors)} misclassified ontologies in `data/domains/error_review.csv`; reviewed: {len(verdicts)}."
              + (" Verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(vc.items())) + "." if vc else "")
              + (f" Accuracy if the `metadata` and `both` cases count as correct: "
                 f"{fmt((sum(r['correct'] for r in rows) + vc['metadata'] + vc['both']) / n, 2)}." if vc else ""), ""]
    (OUT / "summary.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
