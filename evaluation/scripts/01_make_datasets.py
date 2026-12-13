"""Step 1: build the altered datasets and their ground truth.

Each task's ontologies (TASK_ONTOLOGIES below) are copied from data/raw/ into data/<task>/original/ when
missing; files already in original/ are used as they are.

Tasks (each writes data/<task>/altered/, data/<task>/manifest/<ontology>.md and data/<task>/ground_truth.json):

* iri          injected defects in external references, only on references that are `valid` in the original:
                 - typo        an external IRI's local name is misspelled (every occurrence) → expected `unverified`
                 - class_as_property / property_as_class
                               an external class used as a predicate, or an external property used as a
                               superclass                                            → expected `type_not_declared`
                 - deprecated  a deprecated term of an already-used vocabulary is referenced → expected `deprecated`
                 - missed_reuse an external term is re-created locally (same local name, label and type) and every
                               use is switched to the local copy → expected OR029 with the original IRI as candidate
* definition   held-out definitions: every definition (skos:definition, IAO:0000115, rdfs:comment) of sampled own
               classes is removed; the gold text and the gold parents are recorded.
* domainrange  held-out rdfs:domain (file <id>_domain.ttl) and rdfs:range (file <id>_range.ttl) of sampled own
               properties; the gold IRIs are recorded, and whether they are among the first 80 classes
               OntoReview's prompt lists.

Deterministic: random.Random(f"{SEED}:{task}:{ontology}").

    uv run --project ~/Documents/ontology-docs --extra all python scripts/01_make_datasets.py [iri|definition|domainrange]
"""

from __future__ import annotations

import random
import sqlite3
import sys
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, Literal, URIRef

from common import (DEF_PROPS, RDFS_DOMAIN, RDFS_RANGE, RDFS_SUBCLASS, ROOT, OfflineValidator, gold_definition,
                    iri_references, load, named_objects, save_json)

SEED = 42
DATA = ROOT / "data"
N_TYPO, N_DEPRECATED, N_REUSE = 5, 2, 3
N_DEFINITIONS, N_DOMAIN, N_RANGE = 50, 30, 30
PROMPT_CLASS_LIMIT = 80
XSD = "http://www.w3.org/2001/XMLSchema#"
XSD_CHOICES = {f"{XSD}{x}" for x in ("string", "boolean", "integer", "decimal", "double", "dateTime", "date", "anyURI")}
CLASS_TYPES = {str(OWL.Class), str(RDFS.Class)}
PROP_TYPES = {str(OWL.ObjectProperty), str(OWL.DatatypeProperty), str(RDF.Property), str(OWL.AnnotationProperty)}
OBO = "http://purl.obolibrary.org/obo/"


# which ontologies of data/raw/ each task uses (chosen with the survey, results/survey.md)
TASK_ONTOLOGIES = {
    "iri": ["adms", "dcat", "locn", "org", "saref", "sosa", "ssn", "time", "void"],
    "definition": ["duo", "gufo", "iao", "ogms", "org", "prov", "saref", "time"],
    "domainrange": ["dcat", "gufo", "iao", "org", "prov", "saref", "time"],
}
RAW = DATA / "raw"


def originals(task: str) -> list[Path]:
    """The task's ontologies in data/<task>/original/, copied there from data/raw/ when missing.

    A file already in original/ is used as is, so an ontology can be replaced or added by hand."""
    import shutil
    folder = DATA / task / "original"
    folder.mkdir(parents=True, exist_ok=True)
    for oid in TASK_ONTOLOGIES[task]:
        if any(folder.glob(f"{oid}.*")):
            continue
        src = sorted(RAW.glob(f"{oid}.*"))
        if not src:
            raise SystemExit(f"{oid}: not in {folder} and no {oid}.* in {RAW}")
        shutil.copy2(src[0], folder / src[0].name)
        print(f"  copied {src[0].name} from data/raw/ to data/{task}/original/", flush=True)
    return sorted(p for p in folder.iterdir() if p.is_file() and not p.name.startswith("."))


def own_prefix(onto_id: str, namespace: str | None) -> str:
    """OBO ontologies share one namespace: own terms are those with the ontology's ID prefix (IAO_, OGMS_ …)."""
    return f"{OBO}{onto_id.upper()}_" if (namespace or "").startswith(OBO) else (namespace or "")


def label_of(g: Graph, iri: str) -> str:
    for o in g.objects(URIRef(iri), RDFS.label):
        if getattr(o, "language", None) in (None, "en"):
            return str(o)
    return iri.rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def replace_iri(g: Graph, old: str, new: str) -> int:
    """Replace every occurrence of ``old`` (subject, predicate, object) with ``new``; returns triples changed."""
    o_, n_ = URIRef(old), URIRef(new)
    hits = [t for t in g if o_ in t]
    for t in hits:
        g.remove(t)
        g.add(tuple(n_ if x == o_ else x for x in t))
    return len(hits)


def write_md(path: Path, title: str, intro: str, sections: list[tuple[str, list[str], list[list[str]]]]) -> None:
    def cell(x) -> str:
        return str(x).replace("|", "\\|").replace("\n", " ")
    out = [f"# {title}", "", intro, ""]
    for name, head, rows in sections:
        out += [f"## {name} ({len(rows)})", ""]
        if not rows:
            out += ["None.", ""]
            continue
        out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        out += ["| " + " | ".join(cell(c) for c in r) + " |" for r in rows] + [""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out))


# ------------------------------------------------------------------------------------------------ IRI
def misspell(local: str, rng: random.Random) -> str:
    ops = ["swap", "drop", "double"] if len(local) >= 4 else ["double"]
    op = rng.choice(ops)
    i = rng.randrange(1, len(local) - 1) if len(local) > 2 else 0
    if op == "swap":
        return local[:i] + local[i + 1] + local[i] + local[i + 2:]
    if op == "drop":
        return local[:i] + local[i + 1:]
    return local[:i] + local[i] + local[i:]


def split_iri(iri: str) -> tuple[str, str]:
    cut = max(iri.rfind("#"), iri.rfind("/"))
    return iri[:cut + 1], iri[cut + 1:]


def make_iri(src: Path, validator: OfflineValidator, registry: sqlite3.Connection) -> dict:
    onto_id = src.stem
    rng = random.Random(f"{SEED}:iri:{onto_id}")
    L = load(src)
    g = L.loaded.graph
    refs, _ = iri_references(L)
    valid = {}
    for iri, roles in sorted(refs.items()):
        r = validator.validate(iri, roles)
        if r["status"] == "valid":
            valid[iri] = {"roles": sorted(roles), "types": set(r.get("types") or []), "labels": r.get("labels") or [],
                          "document": (r.get("release") or {}).get("document")}
    own_classes = sorted(t.iri for t in L.onto.terms.values() if t.kind == "class" and not t.imported
                         and not t.external)
    ns = L.onto.namespace
    in_registry = lambda i: registry.execute("SELECT 1 FROM terms WHERE iri=? LIMIT 1", (i,)).fetchone() is not None  # noqa: E731
    used: set[str] = set()
    pool = sorted(valid)
    rng.shuffle(pool)
    items: list[dict] = []

    # missed reuse first: needs labelled classes/properties with a free local name
    own_locals = {split_iri(str(t))[1] for t in set(g.subjects()) if str(t).startswith(ns or "\0")}
    for iri in pool:
        if sum(i["type"] == "missed_reuse" for i in items) >= N_REUSE:
            break
        v = valid[iri]
        kind = OWL.Class if v["types"] & CLASS_TYPES else OWL.ObjectProperty if str(OWL.ObjectProperty) in v["types"] \
            else OWL.DatatypeProperty if str(OWL.DatatypeProperty) in v["types"] else None
        label = next((lab for lab in v["labels"] if lab), None)
        local = split_iri(iri)[1]
        if kind is None or not label or not local or local in own_locals or not ns:
            continue
        new = ns + local
        n = replace_iri(g, iri, new)
        g.add((URIRef(new), RDF.type, kind))
        g.add((URIRef(new), RDFS.label, Literal(label, lang="en")))
        used.update({iri, new})
        own_locals.add(local)
        items.append({"type": "missed_reuse", "original": iri, "altered": new, "label": label,
                      "kind": str(kind).rsplit("#", 1)[1], "triples_changed": n,
                      "expected": {"rule": "OR029", "subject": new, "candidate": iri}})

    for iri in pool:
        if sum(i["type"] == "typo" for i in items) >= N_TYPO:
            break
        if iri in used:
            continue
        base, local = split_iri(iri)
        for _ in range(10):
            new = base + misspell(local, rng)
            if new != iri and not in_registry(new) and (URIRef(new), None, None) not in g:
                break
        else:
            continue
        n = replace_iri(g, iri, new)
        used.update({iri, new})
        items.append({"type": "typo", "original": iri, "altered": new, "roles": valid[iri]["roles"],
                      "triples_changed": n, "expected": {"status": "unverified"}})

    subject = URIRef(own_classes[0]) if own_classes else None
    cls = next((i for i in pool if i not in used and valid[i]["types"] & CLASS_TYPES
                and not valid[i]["types"] & PROP_TYPES), None)
    if cls and subject is not None:
        g.add((subject, URIRef(cls), Literal("injected")))
        used.add(cls)
        items.append({"type": "class_as_property", "original": cls, "altered": cls,
                      "added_triple": f"<{subject}> <{cls}> \"injected\"", "expected": {"status": "type_not_declared"}})
    prop = next((i for i in pool if i not in used and valid[i]["types"] & PROP_TYPES
                 and not valid[i]["types"] & CLASS_TYPES), None)
    if prop and subject is not None:
        g.add((subject, RDFS.subClassOf, URIRef(prop)))
        used.add(prop)
        items.append({"type": "property_as_class", "original": prop, "altered": prop,
                      "added_triple": f"<{subject}> rdfs:subClassOf <{prop}>", "expected": {"status": "type_not_declared"}})

    docs = sorted({v["document"] for v in valid.values() if v["document"]})
    deprecated = []
    if docs:
        q = f"SELECT iri, types FROM terms WHERE deprecated=1 AND document_key IN ({','.join('?' * len(docs))}) ORDER BY iri"
        deprecated = [(i, set(__import__("json").loads(t))) for i, t in registry.execute(q, docs)]
    rng.shuffle(deprecated)
    for iri, types in deprecated:
        if sum(i["type"] == "deprecated" for i in items) >= N_DEPRECATED or subject is None:
            break
        if (URIRef(iri), None, None) in g or (None, None, URIRef(iri)) in g or (None, URIRef(iri), None) in g:
            continue
        if types & CLASS_TYPES:
            g.add((subject, RDFS.subClassOf, URIRef(iri)))
            how = f"<{subject}> rdfs:subClassOf <{iri}>"
        elif types & PROP_TYPES:
            g.add((subject, URIRef(iri), Literal("injected")))
            how = f"<{subject}> <{iri}> \"injected\""
        else:
            continue
        items.append({"type": "deprecated", "original": iri, "altered": iri, "added_triple": how,
                      "expected": {"status": "deprecated"}})

    out = DATA / "iri" / "altered" / f"{onto_id}.ttl"
    out.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(out), format="turtle")
    untouched = sorted(set(valid) - used)
    rows = lambda t: [[i["original"], i["altered"], i.get("triples_changed", i.get("added_triple", "")),  # noqa: E731
                       i["expected"].get("status") or f"OR029 → {i['expected']['candidate']}"]
                      for i in items if i["type"] == t]
    head = ["original IRI", "altered IRI / injected", "triples changed / added triple", "expected"]
    write_md(DATA / "iri" / "manifest" / f"{onto_id}.md", f"IRI dataset: {onto_id}",
             f"Original: `data/iri/original/{src.name}` · altered: `data/iri/altered/{onto_id}.ttl` · seed {SEED}. "
             f"{len(refs)} external references, {len(valid)} valid in the original (offline, bundled registry); "
             f"only valid references were altered. {len(untouched)} valid references were left unchanged and serve "
             f"as negatives (expected: still `valid`).",
             [("Misspelled external IRIs (typo)", head, rows("typo")),
              ("External class used as a property", head, rows("class_as_property")),
              ("External property used as a class", head, rows("property_as_class")),
              ("Deprecated terms referenced", head, rows("deprecated")),
              ("Missed reuse (external term re-created locally)",
               ["original IRI", "local copy", "triples changed", "expected"], rows("missed_reuse")),
              ("Unchanged valid references (negatives)", ["IRI", "roles"],
               [[i, ", ".join(valid[i]["roles"])] for i in untouched])])
    return {"original": src.name, "altered": out.name, "external_refs": len(refs), "valid_in_original": len(valid),
            "items": items, "negatives": untouched}


# ------------------------------------------------------------------------------------------------ definitions
def make_definition(src: Path) -> dict:
    onto_id = src.stem
    rng = random.Random(f"{SEED}:definition:{onto_id}")
    L = load(src)
    g = L.loaded.graph
    pre = own_prefix(onto_id, L.onto.namespace)
    cands = sorted(t.iri for t in L.onto.terms.values() if t.kind == "class" and not t.imported and not t.deprecated
                   and t.iri.startswith(pre) and gold_definition(g, t.iri))
    picked = sorted(rng.sample(cands, min(N_DEFINITIONS, len(cands))))
    items = []
    for iri in picked:
        p, lit = gold_definition(g, iri)
        parents = named_objects(g, iri, RDFS_SUBCLASS)
        removed = [(p_, o) for p_ in DEF_PROPS for o in g.objects(URIRef(iri), p_)]
        for p_, o in removed:
            g.remove((URIRef(iri), p_, o))
        items.append({"iri": iri, "label": label_of(g, iri), "gold_property": str(p), "gold": str(lit),
                      "parents": [{"iri": x, "label": label_of(g, x)} for x in parents],
                      "removed": [{"property": str(p_), "value": str(o)} for p_, o in removed]})
    out = DATA / "definition" / "altered" / f"{onto_id}.ttl"
    out.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(out), format="turtle")
    short = lambda p: p.rsplit("/", 1)[-1].replace("rdf-schema#", "rdfs:").replace("core#", "skos:")  # noqa: E731
    write_md(DATA / "definition" / "manifest" / f"{onto_id}.md", f"Definition dataset: {onto_id}",
             f"Original: `data/definition/original/{src.name}` · altered: `data/definition/altered/{onto_id}.ttl` · "
             f"seed {SEED}. {len(picked)} of {len(cands)} own classes with a definition were held out "
             f"(own = {'IRI prefix ' + pre if pre.startswith(OBO) else 'ontology namespace'}). All their definition "
             f"literals (skos:definition, IAO:0000115, rdfs:comment) were removed.",
             [("Held-out definitions", ["class", "label", "parents (gold genus)", "gold property", "gold definition",
                                        "literals removed"],
               [[i["iri"], i["label"], "; ".join(p["label"] for p in i["parents"]) or "—", short(i["gold_property"]),
                 i["gold"], len(i["removed"])] for i in items])])
    return {"original": src.name, "altered": out.name, "own_prefix": pre, "candidates": len(cands), "items": items}


# ------------------------------------------------------------------------------------------------ domain / range
def make_domainrange(src: Path) -> dict:
    onto_id = src.stem
    L = load(src)
    g0 = L.loaded.graph
    pre = own_prefix(onto_id, L.onto.namespace)
    listed_all = [c.iri for c in L.onto.terms.values() if c.kind == "class" and not c.imported]
    listed = set(listed_all[:PROMPT_CLASS_LIMIT])
    own_classes = set(listed_all)
    props = [t for t in L.onto.terms.values() if t.kind in ("object_property", "datatype_property")
             and not t.imported and not t.deprecated and t.iri.startswith(pre)]
    result = {"original": src.name, "own_prefix": pre, "prompt_classes": len(listed_all)}
    sections = []
    for which, pred, n in (("domain", RDFS_DOMAIN, N_DOMAIN), ("range", RDFS_RANGE, N_RANGE)):
        rng = random.Random(f"{SEED}:{which}:{onto_id}")
        g = Graph()
        for prefix, ns_ in g0.namespaces():
            g.bind(prefix, ns_)
        g += g0

        def gold_ok(p):
            gold = set(named_objects(g0, p.iri, pred))
            allowed = XSD_CHOICES if (which == "range" and p.kind == "datatype_property") else own_classes
            return sorted(gold & allowed)
        cands = sorted((p for p in props if gold_ok(p)), key=lambda p: p.iri)
        picked = sorted(rng.sample(cands, min(n, len(cands))), key=lambda p: p.iri)
        items = []
        for p in picked:
            gold = gold_ok(p)
            removed = named_objects(g, p.iri, pred)
            for o in removed:
                g.remove((URIRef(p.iri), pred, URIRef(o)))
            in_list = any(x in listed or x in XSD_CHOICES for x in gold)
            items.append({"iri": p.iri, "label": label_of(g0, p.iri), "kind": p.kind,
                          "gold": [{"iri": x, "label": label_of(g0, x)} for x in gold],
                          "removed": removed, "gold_in_prompt_list": in_list})
        out = DATA / "domainrange" / "altered" / f"{onto_id}_{which}.ttl"
        out.parent.mkdir(parents=True, exist_ok=True)
        g.serialize(destination=str(out), format="turtle")
        result[which] = {"altered": out.name, "candidates": len(cands), "items": items}
        sections.append((f"Held-out {which}s (altered: `data/domainrange/altered/{out.name}`)",
                         ["property", "label", "kind", f"gold {which}", "triples removed", "gold in prompt list (≤80)"],
                         [[i["iri"], i["label"], i["kind"].replace("_property", ""),
                           "; ".join(f"{x['label']} <{x['iri']}>" for x in i["gold"]), len(i["removed"]),
                           "yes" if i["gold_in_prompt_list"] else "**no**"] for i in items]))
    write_md(DATA / "domainrange" / "manifest" / f"{onto_id}.md", f"Domain/range dataset: {onto_id}",
             f"Original: `data/domainrange/original/{src.name}` · seed {SEED}. Domains and ranges are held out in "
             f"separate files, so the other one stays available as context. The gold value is a named own class "
             f"(or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists the first "
             f"{PROMPT_CLASS_LIMIT} of {len(listed_all)} classes; rows marked **no** cannot be answered correctly. "
             f"Which classes are listed can change between runs when there are more than {PROMPT_CLASS_LIMIT}, so "
             f"03_repair.py decides this again for every call; this column is only indicative.",
             sections)
    return result


def main(tasks: list[str]) -> None:
    tasks = tasks or ["iri", "definition", "domainrange"]
    if "iri" in tasks:
        validator = OfflineValidator()
        from ontoreview.quality_checks.iri import bundled_db
        registry = sqlite3.connect(f"file:{bundled_db()}?mode=ro", uri=True)
        try:
            gt = {}
            for src in originals("iri"):
                print(f"iri … {src.stem}", flush=True)
                gt[src.stem] = make_iri(src, validator, registry)
            save_json({"seed": SEED, "ontologies": gt}, DATA / "iri" / "ground_truth.json")
        finally:
            validator.close()
            registry.close()
    if "definition" in tasks:
        gt = {}
        for src in originals("definition"):
            print(f"definition … {src.stem}", flush=True)
            gt[src.stem] = make_definition(src)
        save_json({"seed": SEED, "ontologies": gt}, DATA / "definition" / "ground_truth.json")
    if "domainrange" in tasks:
        gt = {}
        for src in originals("domainrange"):
            print(f"domainrange … {src.stem}", flush=True)
            gt[src.stem] = make_domainrange(src)
        save_json({"seed": SEED, "ontologies": gt}, DATA / "domainrange" / "ground_truth.json")


if __name__ == "__main__":
    main(sys.argv[1:])
