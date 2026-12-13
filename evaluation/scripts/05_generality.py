"""Step 5: does OntoReview's definition generality gen(e) agree with human judgment?

Scores every definition of data/generality/ with OntoReview's own zero-shot NLI backend (the model and the five
specificity levels of the CDI generality score) and compares it with the ratings in
data/generality/annotation.csv (blind, levels 1–5, one column per annotator).

Reported
  agreement   Krippendorff's alpha (ordinal) between annotators, on items rated by at least two
  validity    Spearman rho between gen(e) and the human generality 1 - (mean level - 1)/4, with a 95% bootstrap
              interval; quadratic-weighted kappa, exact and within-one agreement between the model's most likely
              level and the human median level
  baselines   Spearman rho of the same human generality with two model-free signals: shorter definitions and
              more common words (mean inverse document frequency over the sample) read as more general
  groups      known-group check without annotations: Gen(O_D) and the mean definition generality of every
              INTEROP ontology (all defined classes), by group; AUC of gen(e) between groups

    python scripts/05_generality.py
    python scripts/05_generality.py --model MoritzLaurer/deberta-v3-large-zeroshot-v2.0

Results: results/generality/summary.md and per_item.csv. Model scores are cached in results/nli_cache.json.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter

from common import (RESULTS, ROOT, VERSION, CachedNLI, auc, bootstrap_ci, cdi_namespace, fmt, save_json,
                    spearman)

DATA = ROOT / "data" / "generality"
OUT = RESULTS / "generality"
ANNOTATORS = ("annotator_1", "annotator_2", "annotator_3")
GROUPS = ("upper", "cross-domain", "domain-specific")


def krippendorff_ordinal(units: list[list[int]], k: int = 5) -> float:
    """Krippendorff's alpha with the ordinal metric; units = the ratings of each item (>= 2 used)."""
    units = [u for u in units if len(u) >= 2]
    o = [[0.0] * (k + 1) for _ in range(k + 1)]
    for u in units:
        m = len(u)
        for i, a in enumerate(u):
            for j, b in enumerate(u):
                if i != j:
                    o[a][b] += 1 / (m - 1)
    n_c = [sum(o[c]) for c in range(k + 1)]
    n = sum(n_c)
    if n < 2:
        return float("nan")

    def d2(c, kk):
        lo, hi = min(c, kk), max(c, kk)
        return (sum(n_c[g] for g in range(lo, hi + 1)) - (n_c[c] + n_c[kk]) / 2) ** 2
    do = sum(o[c][kk] * d2(c, kk) for c in range(1, k + 1) for kk in range(1, k + 1))
    de = sum(n_c[c] * n_c[kk] * d2(c, kk) for c in range(1, k + 1) for kk in range(1, k + 1))
    return 1 - (n - 1) * do / de if de else float("nan")


def weighted_kappa(a: list[int], b: list[int], k: int = 5) -> float:
    """Cohen's kappa with quadratic weights for two ratings on 1..k."""
    n = len(a)
    if not n:
        return float("nan")
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x - 1][y - 1] += 1
    ra, rb = [sum(r) for r in obs], [sum(obs[i][j] for i in range(k)) for j in range(k)]
    w = [[(i - j) ** 2 / (k - 1) ** 2 for j in range(k)] for i in range(k)]
    num = sum(w[i][j] * obs[i][j] for i in range(k) for j in range(k))
    den = sum(w[i][j] * ra[i] * rb[j] / n for i in range(k) for j in range(k))
    return 1 - num / den if den else float("nan")


def gen_of(p: list[float]) -> float:
    from ontoreview.quality_checks.cdi.core import class_generality
    return class_generality(p)


def read_ratings() -> dict[str, list[int]]:
    out = {}
    with (DATA / "annotation.csv").open() as f:
        for r in csv.DictReader(f):
            vals = []
            for a in ANNOTATORS:
                v = (r.get(a) or "").strip()
                if v:
                    if v not in {"1", "2", "3", "4", "5"}:
                        raise SystemExit(f"annotation.csv item {r['item']}, {a}: {v!r} is not a level 1–5")
                    vals.append(int(v))
            out[r["item"]] = vals
    return out


def words(t: str) -> list[str]:
    return re.findall(r"[a-z]+", t.lower())


def group_check(backend) -> tuple[list[str], dict]:
    """Gen(O_D) of every INTEROP ontology on all its defined classes (eq. gen), and class-level AUCs."""
    from ontoreview.quality_checks.cdi import core
    onts = json.loads((ROOT / "data" / "cdi_si" / "ontologies.json").read_text())["ontologies"]
    rows, by_group = [], {g: [] for g in GROUPS}
    for oid, o in sorted(onts.items(), key=lambda kv: (GROUPS.index(kv[1]["group"]), kv[0])):
        path = ROOT / "data" / "cdi_si" / "original" / o["file"]
        onto = core.load_ontology(path, cdi_namespace(path))
        print(f"  generality of {oid}: {len(onto.definitions)} definitions", flush=True)
        gen, det = core.generality_score(onto.classes, onto.definitions, backend)
        g_def = [d["gen"] for d in det.values() if d["definition"]]
        by_group[o["group"]] += g_def
        rows.append([oid, o["group"], len(onto.classes), len(g_def), fmt(len(g_def) / len(onto.classes) if onto.classes else 0),
                     fmt(sum(g_def) / len(g_def) if g_def else float("nan")), fmt(gen)])
    lines = ["## Known groups (no annotation needed)", "",
             "Gen(O_D) = definition coverage x mean definition generality, on every class with a definition. "
             "Expected order: upper-level > cross-domain > domain-specific.", "",
             "| ontology | group | classes | with definition | coverage | mean gen(e) | Gen(O_D) |",
             "|---|---|---:|---:|---:|---:|---:|"]
    lines += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
    lines += ["", "| group | definitions | mean gen(e) |", "|---|---:|---:|"]
    lines += [f"| {g} | {len(v)} | {fmt(sum(v) / len(v) if v else float('nan'))} |" for g, v in by_group.items()]
    lines += ["", "Class-level AUC: the probability that a definition of the first group gets a higher gen(e) than "
              "one of the second (0.5 = no separation).", "",
              "| comparison | AUC |", "|---|---:|"]
    for a, b in (("upper", "cross-domain"), ("cross-domain", "domain-specific"), ("upper", "domain-specific")):
        lines.append(f"| {a} > {b} | {fmt(auc(by_group[a], by_group[b]))} |")
    return lines, {g: v for g, v in by_group.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="zero-shot NLI model (default: OntoReview's, facebook/bart-large-mnli)")
    ap.add_argument("--no-groups", action="store_true", help="skip the known-group check on full ontologies")
    args = ap.parse_args()
    sample = json.loads((DATA / "sample.json").read_text())
    items = sample["items"]
    ratings = read_ratings()
    backend = CachedNLI.load(args.model)
    model = getattr(backend.pipe.model, "name_or_path", args.model)
    print(f"scoring {len(items)} sampled definitions with {model}", flush=True)
    probs = backend.predict_proba([i["definition"] for i in items])

    docs = [set(words(i["definition"])) for i in items]
    df = Counter(w for d in docs for w in d)
    idf = {w: math.log(len(docs) / c) for w, c in df.items()}
    rows = []
    for it, p in zip(items, probs, strict=True):
        r = ratings.get(it["item"], [])
        ws = words(it["definition"])
        rows.append(it | {"gen": gen_of(p), "model_level": max(range(5), key=p.__getitem__) + 1,
                          **{f"p_l{k + 1}": round(v, 4) for k, v in enumerate(p)},
                          "ratings": r, "human_level": sum(r) / len(r) if r else None,
                          "human_median": sorted(r)[(len(r) - 1) // 2] if r else None,
                          "n_words": len(ws), "mean_idf": sum(idf[w] for w in ws) / len(ws) if ws else 0.0})
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "per_item.csv").open("w", newline="") as f:
        cols = ["item", "ontology", "group", "iri", "label", "definition", "gen", "model_level",
                *(f"p_l{k}" for k in range(1, 6)), "human_level", "human_median", "ratings", "n_words", "mean_idf"]
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r | {"gen": round(r["gen"], 4), "ratings": " ".join(map(str, r["ratings"]))})

    rated = [r for r in rows if r["ratings"]]
    lines = ["# Definition generality vs human judgment", "", f"OntoReview {VERSION}; model `{model}`.", "",
             f"Sample: {len(rows)} definitions from {len({r['ontology'] for r in rows})} ontologies "
             f"(`data/generality/`); rated: {len(rated)}.", ""]
    if not rated:
        lines += ["No ratings yet: fill in `data/generality/annotation.csv` (levels 1–5) and rerun.", ""]
    else:
        alpha = krippendorff_ordinal([r["ratings"] for r in rows])
        multi = sum(len(r["ratings"]) >= 2 for r in rows)
        hg = [1 - (r["human_level"] - 1) / 4 for r in rated]
        g = [r["gen"] for r in rated]
        rho, (lo, hi) = spearman(g, hg), bootstrap_ci(g, hg, spearman)
        ml, hm = [r["model_level"] for r in rated], [r["human_median"] for r in rated]
        base_len = spearman([-r["n_words"] for r in rated], hg)
        base_idf = spearman([-r["mean_idf"] for r in rated], hg)
        lines += ["## Agreement with annotators", "",
                  "| measure | value |", "|---|---:|",
                  f"| Krippendorff's alpha, ordinal (items rated by >= 2: {multi}) | {fmt(alpha)} |",
                  f"| Spearman rho, gen(e) vs human generality | {fmt(rho)} [{fmt(lo)}, {fmt(hi)}] |",
                  f"| quadratic-weighted kappa, model level vs human median | {fmt(weighted_kappa(ml, hm))} |",
                  f"| exact level agreement | {sum(a == b for a, b in zip(ml, hm))}/{len(ml)} |",
                  f"| within one level | {sum(abs(a - b) <= 1 for a, b in zip(ml, hm))}/{len(ml)} |",
                  f"| baseline: Spearman rho, shorter definition | {fmt(base_len)} |",
                  f"| baseline: Spearman rho, more common words (lower mean IDF) | {fmt(base_idf)} |", "",
                  "Human generality = 1 - (mean level - 1)/4, on the same scale as gen(e). The bootstrap interval is "
                  "95%, 1000 resamples. gen(e) is useful only if it beats both baselines.", ""]
        lines += ["| human median level | items | mean gen(e) |", "|---:|---:|---:|"]
        for lv in range(1, 6):
            v = [r["gen"] for r in rated if r["human_median"] == lv]
            lines.append(f"| {lv} | {len(v)} | {fmt(sum(v) / len(v) if v else float('nan'))} |")
        lines.append("")
    groups = {}
    if not args.no_groups:
        glines, groups = group_check(backend)
        lines += glines
    (OUT / "summary.md").write_text("\n".join(lines) + "\n")
    save_json({"model": model, "groups": {k: len(v) for k, v in groups.items()}}, OUT / "run.json")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
