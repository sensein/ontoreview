"""Step 7: cross-domain (CDI) and scientific (SI) interoperability on known groups, with sensitivity analysis
and the upper-level ablation.

Every ontology of data/cdi_si/ is scored with OntoReview's own CDI pipeline (core.evaluate) and SI
(si.evaluate_si), with the default parameters of the paper. The reference set is OntoReview's bundled term
database (offline, reproducible); --online adds OLS discovery, as in the tool's default setting.
Correspondences are found once and stored, so the analyses below only rescore them.

Reported
  known groups   Align, Gen, CDI and SI per ontology and per group (upper-level, cross-domain,
                 domain-specific); AUC of each score for cross-domain vs domain-specific (1 = every cross-domain
                 ontology scores higher)
  upper filter   SI with and without ignoring upper-level ontologies (rules (a) and (b) of the SI definition)
  CDI w/o upper  CDI with the SI upper-level filter applied to the correspondences as well: OBO ontologies are
                 aligned to BFO/IAO/OBI through their own subClassOf axioms and shared IRIs, which CDI counts
  validation     against independent references, when filled in (data/cdi_si/):
                 expert_ranking.csv   Spearman rho of the experts' mean rank with each score, and the mean
                                      pairwise Spearman between experts
                 reuse.csv            Spearman rho of observed reuse (LOV, OLS) with each score
                 si_domain_review.csv precision of the covered SI domains (verdict yes / no); this sheet is
                                      written here, one row per covered domain with its strongest
                                      correspondences
  sensitivity    one parameter at a time (tau, rho_sub, gamma, k_max, beta; theta_s for SI): Kendall tau_b of the
                 CDI ranking against the default, ontologies with CDI >= theta, the cross-domain vs
                 domain-specific AUC of CDI, and mean SI. The reference set is held fixed.

    python scripts/07_cdi_si.py
    python scripts/07_cdi_si.py --online          # also discover reference ontologies in OLS (slow, changes)
    python scripts/07_cdi_si.py --rerun           # find correspondences again instead of using stored ones

Results: results/cdi_si/<offline|online>/summary.md, scores.csv and <ontology>.json (correspondences, reference
ontologies, domain assignments).
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
from statistics import mean

from rdflib import OWL, RDF, Graph, URIRef

from common import (RESULTS, ROOT, VERSION, CachedNLI, auc, cdi_namespace, fmt, kendall_tau_b,
                    review_sheet, save_json, spearman)

DATA = ROOT / "data" / "cdi_si"
GROUPS = ("upper", "cross-domain", "domain-specific")
SWEEP = {"tau": [0.3, 0.4, 0.5, 0.6, 0.7], "rho_sub": [0.6, 0.7, 0.8, 0.9, 1.0],
         "gamma": [0.6, 0.7, 0.8, 0.9, 1.0], "k_max": [0, 1, 2, 3], "beta": [0.5, 1.0, 2.0],
         "theta_s": [0.1, 0.2, 0.3, 0.4, 0.5]}


def domain_classifier(base):
    from ontoreview.quality_checks.cdi.si import OECD_FOS, DomainClassifier
    clf = DomainClassifier.__new__(DomainClassifier)
    clf.codes = [c for c, n in OECD_FOS.items() if not n.startswith("Other")]
    clf.clf = CachedNLI.load(levels=[OECD_FOS[c] for c in clf.codes], template="This ontology is about {}.",
                             share=base)
    return clf


def sources_for(path, online: bool, stores):
    from ontoreview.quality_checks.cdi import core, termdb
    heads = [str(s) for s in Graph().parse(str(path)).subjects(RDF.type, OWL.Ontology) if isinstance(s, URIRef)]
    out = [termdb.TermDBSource(stores, heads, set(), c_lex=core.DEFAULT_C_LEX)]
    if online:
        src = core.OLSSource(None, c_lex=core.DEFAULT_C_LEX)
        src.info_cache = None
        out.append(src)
    return out


def find(oid: str, o: dict, out, args, backend, stores):
    """(onto, CDIResult, per-ontology rows, M), from the stored run when there is one."""
    from ontoreview.quality_checks.cdi import core
    path = DATA / "original" / o["file"]
    onto = core.load_ontology(path, cdi_namespace(path))
    stored = out / f"{oid}.json"
    if stored.is_file() and not args.rerun:
        d = json.loads(stored.read_text())
        M = [core.Correspondence(**m) for m in d["correspondences"]]
        gen, _ = core.generality_score(onto.classes, onto.definitions, backend)      # cached model scores
        res = core.CDIResult(**d["summary"])
        res.gen = gen
        return onto, res, d["per_ontology"], M
    print(f"  {oid}: finding correspondences", flush=True)
    res, _, onto_rows, M = core.evaluate(onto, sources_for(path, args.online, stores), backend, verbose=False)
    save_json({"ontology": oid, "summary": res.to_dict(), "per_ontology": onto_rows,
               "correspondences": [dataclasses.asdict(m) for m in M]}, stored)
    return onto, res, onto_rows, M


def score(onto, res, onto_rows, M, home, clf, *, tau=0.5, rho_sub=0.8, gamma=0.8, k_max=3, beta=1.0,
          theta_s=0.3, upper=True) -> dict:
    from ontoreview.quality_checks.cdi import core, si
    Mk = [m for m in M if m.depth <= k_max]
    align = core.alignment_score(core.alignment_strengths(onto.entities, Mk, tau, rho_sub, gamma))
    cdi = core.cdi_score(align, res.gen, beta)
    r2 = dataclasses.replace(res, align=align, cdi=cdi, params=res.params | {"tau": tau, "rho_sub": rho_sub,
                                                                             "gamma": gamma, "beta": beta})
    kw = {} if upper else {"upper_ids": frozenset(), "upper_namespaces": ()}
    si_rows = onto_rows
    if not upper:
        # Empty IDs alone do not disable the metadata-based upper-level rule. Remove that marker
        # on copies so these references reach the normal metadata/classifier path in this ablation.
        si_rows = [r | {"domain": ", ".join(part.strip() for part in (r.get("domain") or "").split(",")
                                           if not si._crosswalk(part)[1])} for r in onto_rows]
    s, per_domain, assign, m_nou = si.evaluate_si(onto, r2, si_rows, Mk, home, "user", {}, clf, si.DEFAULT_P_MIN,
                                                  theta_s, **kw)
    upper_onts = {a["ontology"] for a in assign if a["source"] == "upper"} | set(si.UPPER_ONTOLOGY_IDS)
    m_cdi_nou = si.remove_upper(Mk, upper_onts)
    align_nou = core.alignment_score(core.alignment_strengths(onto.entities, m_cdi_nou, tau, rho_sub, gamma))
    examples = {}
    for d in per_domain:
        if d.get("covered"):
            refs = set(d["reference_ontologies"])
            ms = sorted((m for m in m_nou if m.target_ontology in refs),
                        key=lambda m: -core.strength(m, rho_sub, gamma))[:5]
            examples[d["domain"]] = {"refs": sorted(refs), "examples": [
                f"{onto.terms[m.source].label or m.source} {m.relation} {m.target} ({m.method}, k={m.depth})"
                for m in ms]}
    return {"align": align, "gen": res.gen, "cdi": cdi, "si": s.si, "covered": s.covered_domains,
            "assign": assign, "refs": len([r for r in onto_rows if r["status"] == "selected"]),
            "cdi_no_upper": core.cdi_score(align_nou, res.gen, beta), "examples": examples}


SCORES = ("align", "gen", "cdi", "cdi_no_upper", "si")


def read_csv(path):
    if not path.is_file():
        return []
    with path.open() as f:
        return list(csv.DictReader(f))


def validation(order: list[str], base: dict) -> list[str]:
    """Expert ranking, observed reuse and SI domain review against the scores (empty sheets: skipped)."""
    lines = ["", "## Validation against independent references", ""]
    # expert ranking
    rk = {r["ontology"]: r for r in read_csv(DATA / "expert_ranking.csv")}
    experts = [e for e in ("expert_1", "expert_2", "expert_3")
               if rk and all((rk.get(o, {}).get(e) or "").strip() for o in order)]
    if experts:
        for e in experts:
            got = sorted(int(rk[o][e]) for o in order)
            if got != list(range(1, len(order) + 1)):
                raise SystemExit(f"expert_ranking.csv, {e}: every rank 1–{len(order)} must appear once")
        mean_rank = [sum(int(rk[o][e]) for e in experts) / len(experts) for o in order]
        pair = [spearman([int(rk[o][a]) for o in order], [int(rk[o][b]) for o in order])
                for i, a in enumerate(experts) for b in experts[i + 1:]]
        lines += [f"**Expert ranking** ({len(experts)} experts, complete columns only; mean pairwise Spearman between "
                  f"experts {fmt(sum(pair) / len(pair)) if pair else '–'}). Spearman rho of each score with the "
                  "experts' judgment (rank 1 = most usable outside its field, so higher scores should go with lower "
                  "ranks; the sign is flipped so that positive = agreement):", "",
                  "| score | rho |", "|---|---:|"]
        lines += [f"| {k} | {fmt(spearman([base[o][k] for o in order], [-r for r in mean_rank]))} |" for k in SCORES]
        lines.append("")
    else:
        lines += ["**Expert ranking:** no complete column in `data/cdi_si/expert_ranking.csv` yet.", ""]
    # observed reuse
    ru = {r["ontology"]: r for r in read_csv(DATA / "reuse.csv")}
    for col in ("reused_by_lov", "reused_by_ols"):
        have = [o for o in order if (ru.get(o, {}).get(col) or "").strip()]
        if len(have) >= 5:
            y = [float(ru[o][col]) for o in have]
            lines += [f"**Observed reuse, `{col}`** ({len(have)} ontologies). Spearman rho with each score:", "",
                      "| score | rho |", "|---|---:|"]
            lines += [f"| {k} | {fmt(spearman([base[o][k] for o in have], y))} |" for k in SCORES]
            lines.append("")
        else:
            lines += [f"**Observed reuse, `{col}`:** fewer than 5 ontologies filled in `data/cdi_si/reuse.csv`.", ""]
    # Keep historical reviews, but only use verdicts on unchanged current evidence.
    sheet = DATA / "si_domain_review.csv"
    rows = [{"ontology": o, "domain": d, "reference_ontologies": "; ".join(x["refs"]),
             "strongest_correspondences": " | ".join(x["examples"])}
            for o in order for d, x in sorted(base[o]["examples"].items())]
    rows = review_sheet(sheet, ("ontology", "domain"),
                        ["ontology", "domain", "reference_ontologies", "strongest_correspondences", "verdict"], rows)
    v = [r["verdict"].strip().lower() for r in rows if r["verdict"].strip()]
    yes = sum(x in ("yes", "y") for x in v)
    lines += [f"**Covered SI domains:** {len(rows)} in `data/cdi_si/si_domain_review.csv`; reviewed {len(v)}"
              + (f", confirmed {yes} (precision {fmt(yes / len(v), 2)})." if v else "."),
              "Changed evidence needs a fresh verdict. Superseded and retired rows are retained in the sheet "
              "and excluded from current metrics.", ""]
    return lines


def main() -> None:
    from ontoreview.quality_checks.cdi.core import DEFAULT_THETA
    from ontoreview.quality_checks.iri import bundled_db
    from ontoreview.quality_checks.iri.store import TermStore
    ap = argparse.ArgumentParser()
    ap.add_argument("--online", action="store_true", help="also discover reference ontologies in OLS")
    ap.add_argument("--rerun", action="store_true", help="find correspondences again")
    ap.add_argument("--model", help="zero-shot NLI model (default: OntoReview's)")
    args = ap.parse_args()
    out = RESULTS / "cdi_si" / ("online" if args.online else "offline")
    out.mkdir(parents=True, exist_ok=True)
    onts = json.loads((DATA / "ontologies.json").read_text())["ontologies"]
    order = sorted(onts, key=lambda k: (GROUPS.index(onts[k]["group"]), k))
    backend = CachedNLI.load(args.model)
    clf = domain_classifier(backend)
    stores = [("bundled", TermStore(bundled_db(), readonly=True))]
    try:
        runs = {oid: find(oid, onts[oid], out, args, backend, stores) for oid in order}
    finally:
        stores[0][1].close()

    def all_scores(**kw):
        return {oid: score(*runs[oid], onts[oid]["home_domain"], clf, **kw) for oid in order}

    base, no_upper = all_scores(), all_scores(upper=False)
    group = {oid: onts[oid]["group"] for oid in order}

    def sep(sc, key):
        return auc([sc[o][key] for o in order if group[o] == "cross-domain"],
                   [sc[o][key] for o in order if group[o] == "domain-specific"])

    lines = ["# Cross-domain and scientific interoperability", "",
             f"OntoReview {VERSION}. References: {'term database + OLS discovery' if args.online else 'bundled term database (offline)'}; "
             "default parameters (tau 0.5, rho_sub 0.8, gamma 0.8, k_max 3, N 10, beta 1, theta 0.5, theta_s 0.3).", "",
             "## Known groups", "",
             "| ontology | group | own domain | references | Align | Gen | CDI | CDI >= theta | CDI w/o upper | SI | SI without upper filter | covered domains |",
             "|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|"]
    rows = []
    for oid in order:
        b, n = base[oid], no_upper[oid]
        rows.append({"ontology": oid, "group": group[oid], "home_domain": onts[oid]["home_domain"], "references": b["refs"],
                     "align": round(b["align"], 4), "gen": round(b["gen"], 4), "cdi": round(b["cdi"], 4),
                     "cdi_no_upper": round(b["cdi_no_upper"], 4),
                     "si": b["si"], "si_no_upper_filter": n["si"], "covered": "; ".join(b["covered"])})
        lines.append(f"| {oid} | {group[oid]} | {onts[oid]['home_domain']} | {b['refs']} | {fmt(b['align'])} | "
                     f"{fmt(b['gen'])} | {fmt(b['cdi'])} | {'yes' if b['cdi'] >= DEFAULT_THETA else 'no'} | "
                     f"{fmt(b['cdi_no_upper'])} | {b['si']} | "
                     f"{n['si']} | {'; '.join(b['covered']) or '–'} |")
    lines += ["", "| group | ontologies | mean Align | mean Gen | mean CDI | mean SI |", "|---|---:|---:|---:|---:|---:|"]
    for g in GROUPS:
        ids = [o for o in order if group[o] == g]
        lines.append(f"| {g} | {len(ids)} | " + " | ".join(fmt(mean(base[o][k] for o in ids))
                                                         for k in ("align", "gen", "cdi", "si")) + " |")
    lines += ["", "AUC, cross-domain vs domain-specific (probability that a cross-domain ontology scores higher; "
              "0.5 = no separation):", "",
              "| score | AUC |", "|---|---:|"]
    lines += [f"| {k} | {fmt(sep(base, k))} |" for k in ("align", "gen", "cdi", "cdi_no_upper", "si")]
    lines += validation(order, base)

    lines += ["", "## Upper-level filter", "",
              "Without the filter, upper-level reference ontologies are classified into a domain like any other, and "
              "correspondences to upper-level entities count.", "",
              f"Mean SI with the filter {fmt(mean(base[o]['si'] for o in order), 2)}, without "
              f"{fmt(mean(no_upper[o]['si'] for o in order), 2)}; ontologies whose SI changes: "
              f"{sum(base[o]['si'] != no_upper[o]['si'] for o in order)}/{len(order)}.", ""]

    lines += ["## Sensitivity (one parameter at a time)", "",
              "| parameter | value | Kendall tau_b of CDI ranking vs default | CDI >= theta | AUC of CDI (cross vs domain) | mean SI |",
              "|---|---:|---:|---:|---:|---:|"]
    ref = [base[o]["cdi"] for o in order]
    for p, vals in SWEEP.items():
        for v in vals:
            sc = all_scores(**{p: v})
            c = [sc[o]["cdi"] for o in order]
            dflt = {"tau": 0.5, "rho_sub": 0.8, "gamma": 0.8, "k_max": 3, "beta": 1.0, "theta_s": 0.3}[p] == v
            lines.append(f"| {p} | {v}{' (default)' if dflt else ''} | {fmt(kendall_tau_b(ref, c), 2)} | "
                         f"{sum(x >= DEFAULT_THETA for x in c)}/{len(c)} | {fmt(sep(sc, 'cdi'), 2)} | "
                         f"{fmt(mean(sc[o]['si'] for o in order), 2)} |")
    lines.append("")
    with (out / "scores.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (out / "summary.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
