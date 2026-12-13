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
* generality   a stratified sample of class definitions (at most 15 per ontology of INTEROP), as OntoReview's
               CDI loader reads them, in a blind annotation sheet (annotation.csv: item id and definition only)
               for rating on the five specificity levels; the key (ontology, group, class) is in sample.json.
               Ratings already entered are kept when the sheet is rebuilt.
* cdi_si       the INTEROP ontologies with their group and own scientific domain (ontologies.json), for
               scripts/07_cdi_si.py.
* samedomainrange  consistency subset of domainrange: at most 10 held-out domains and 10 ranges per ontology,
               sampled from the domainrange items, on the same altered files (copied). Each is asked several
               times by scripts/04_consistency.py to check that the suggestion is the same in every run.

Deterministic: random.Random(f"{SEED}:{task}:{ontology}").

    uv run --project ~/Documents/ontology-docs --extra all python scripts/01_make_datasets.py [iri|definition|domainrange|samedomainrange|generality|cdi_si]
"""

from __future__ import annotations

import random
import sqlite3
import sys
from pathlib import Path

from rdflib import OWL, RDF, RDFS, BNode, Graph, Literal, URIRef

from common import (DEF_PROPS, RDFS_DOMAIN, RDFS_RANGE, RDFS_SUBCLASS, ROOT, OfflineValidator, gold_definition,
                    VERSION, iri_references, load, named_objects, prompt_classes, save_json)

SEED = 42
DATA = ROOT / "data"
N_TYPO, N_DEPRECATED, N_REUSE = 5, 2, 3
N_DEFINITIONS, N_DOMAIN, N_RANGE = 50, 30, 30
N_GENERALITY = 15               # generality: definitions per ontology in the human annotation sample
N_SAME, N_RUNS = 10, 3          # samedomainrange: properties per ontology and side, suggested runs per property
PROMPT_CLASS_LIMIT = 80
XSD = "http://www.w3.org/2001/XMLSchema#"
XSD_CHOICES = {f"{XSD}{x}" for x in ("string", "boolean", "integer", "decimal", "double", "dateTime", "date", "anyURI")}
CLASS_TYPES = {str(OWL.Class), str(RDFS.Class)}
PROP_TYPES = {str(OWL.ObjectProperty), str(OWL.DatatypeProperty), str(RDF.Property), str(OWL.AnnotationProperty)}
OBO = "http://purl.obolibrary.org/obo/"


# which ontologies of data/raw/ each task uses (chosen from the statistics in data/ontologies.json)
TASK_ONTOLOGIES = {
    "iri": ["adms", "dcat", "locn", "org", "saref", "sosa", "ssn", "time", "void"],
    "definition": ["duo", "gufo", "iao", "ogms", "org", "prov", "saref", "time"],
    "domainrange": ["dcat", "gufo", "iao", "org", "prov", "saref", "time"],
}
RAW = DATA / "raw"

# CDI / SI evaluation: ontology -> (group, own OECD field D). Groups are the known groups of the
# evaluation: upper-level, cross-domain (documented reuse across scientific fields), domain-specific.
INTEROP = {
    "bfo": ("upper", "6.3"), "dul": ("upper", "6.3"), "gufo": ("upper", "6.3"),
    "prov": ("cross-domain", "1.2"), "sosa": ("cross-domain", "1.2"), "ssn": ("cross-domain", "1.2"),
    "time": ("cross-domain", "1.2"), "dcat": ("cross-domain", "1.2"), "iao": ("cross-domain", "1.2"),
    "duo": ("domain-specific", "3.3"), "ogms": ("domain-specific", "3.2"), "mf": ("domain-specific", "5.1"),
    "obcs": ("domain-specific", "1.1"), "saref": ("domain-specific", "2.2"),
}
TASK_ONTOLOGIES["generality"] = TASK_ONTOLOGIES["cdi_si"] = sorted(INTEROP)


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
             f"{len(refs)} external references, {len(valid)} valid in the original (offline, bundled registry). "
             f"{len(valid) - len(untouched)} of the valid references were altered (misspelled, used in the wrong "
             f"role, or re-created locally) and {sum(i['type'] == 'deprecated' for i in items)} deprecated "
             f"references were added; each defect involves a different reference, so no reference carries more "
             f"than one. The other {len(untouched)} valid references were left unchanged and serve as negatives "
             f"(expected: still `valid`).",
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
             f"literals (skos:definition, IAO:0000115, prov:definition, prov:editorsDefinition, rdfs:comment) were "
             f"removed; the gold text is the first of these present, in that order.",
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
    listed_all = [c.iri for c in L.onto.terms.values() if c.kind == "class" and not c.imported]   # eligible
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
            # remove every assertion of the held-out predicate, anonymous class expressions included (with
            # their blank-node structure), so nothing about the answer is left for the prompt
            removed = []
            for o in sorted(g.objects(URIRef(p.iri), pred), key=lambda x: (isinstance(x, BNode), str(x))):
                g.remove((URIRef(p.iri), pred, o))
                removed.append(str(o) if isinstance(o, URIRef) else "(anonymous class expression)")
                if isinstance(o, BNode):
                    drop_bnode(g, o)
            items.append({"iri": p.iri, "label": label_of(g0, p.iri), "kind": p.kind,
                          "gold": [{"iri": x, "label": label_of(g0, x)} for x in gold], "removed": removed})
        out = DATA / "domainrange" / "altered" / f"{onto_id}_{which}.ttl"
        out.parent.mkdir(parents=True, exist_ok=True)
        g.serialize(destination=str(out), format="turtle")
        # is the gold among the classes OntoReview's prompt lists (its ranking, on the altered ontology)?
        A = load(out)
        for it in items:
            gold = {x["iri"] for x in it["gold"]}
            it["gold_in_prompt_list"] = bool(gold & XSD_CHOICES) or bool(
                gold & set(prompt_classes(A.onto, A.onto.terms[it["iri"]], which)))
        result[which] = {"altered": out.name, "candidates": len(cands), "items": items}
        sections.append((f"Held-out {which}s (altered: `data/domainrange/altered/{out.name}`)",
                         ["property", "label", "kind", f"gold {which}", f"{which} assertions removed",
                          "gold shown in prompt"],
                         [[i["iri"], i["label"], i["kind"].replace("_property", ""),
                           "; ".join(f"{x['label']} <{x['iri']}>" for x in i["gold"]), "; ".join(i["removed"]),
                           "yes" if i["gold_in_prompt_list"] else "**no**"] for i in items]))
    write_md(DATA / "domainrange" / "manifest" / f"{onto_id}.md", f"Domain/range dataset: {onto_id}",
             f"Original: `data/domainrange/original/{src.name}` · seed {SEED}. Domains and ranges are held out in "
             f"separate files, so the other one stays available as context. For a held-out property every "
             f"`rdfs:{{domain,range}}` assertion is removed, anonymous class expressions included. The gold value is "
             f"the named class (or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists at most "
             f"{PROMPT_CLASS_LIMIT} of the {len(listed_all)} eligible classes, ranked by relevance to the property "
             f"(the same in every run). Rows marked **no** have a gold class that is not shown; OntoReview still "
             f"accepts it if the model names its IRI unprompted, so these items are reported separately.",
             sections)
    return result


def make_samedomainrange(dr: dict) -> dict:
    """A sample of the domain/range items for the consistency check, on copies of the same altered files."""
    import shutil
    gt = {}
    for oid, o in dr.items():
        result, sections = {"original": o["original"]}, []
        for which in ("domain", "range"):
            part = o[which]
            rng = random.Random(f"{SEED}:same:{which}:{oid}")
            picked = sorted(rng.sample(part["items"], min(N_SAME, len(part["items"]))), key=lambda i: i["iri"])
            dst = DATA / "samedomainrange" / "altered" / part["altered"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(DATA / "domainrange" / "altered" / part["altered"], dst)
            result[which] = {"altered": part["altered"], "candidates": len(part["items"]), "items": picked}
            sections.append((f"Properties asked for a {which} (altered: `data/samedomainrange/altered/{dst.name}`)",
                             ["property", "label", f"gold {which}", "gold shown in prompt"],
                             [[i["iri"], i["label"], "; ".join(f"{x['label']} <{x['iri']}>" for x in i["gold"]),
                               "yes" if i["gold_in_prompt_list"] else "**no**"] for i in picked]))
        write_md(DATA / "samedomainrange" / "manifest" / f"{oid}.md", f"Same-suggestion dataset: {oid}",
                 f"A sample of at most {N_SAME} domains and {N_SAME} ranges from `data/domainrange/manifest/{oid}.md` "
                 f"(seed {SEED}), on the same altered files. `scripts/04_consistency.py` asks each property "
                 f"{N_RUNS} times (default), each run in a new process, and checks that the prompt and the "
                 f"suggested classes are the same every time.", sections)
        gt[oid] = result
    return gt


ANNOTATORS = ("annotator_1", "annotator_2", "annotator_3")


def make_generality() -> None:
    """Blind annotation sheet + key. Item ids are stable (hash of the class IRI), so ratings survive rebuilds."""
    import csv
    import hashlib
    from ontoreview.quality_checks.cdi import core

    from common import cdi_namespace
    folder = DATA / "generality"
    old = {}
    sheet = folder / "annotation.csv"
    if sheet.is_file():
        with sheet.open() as f:
            old = {r["item"]: r for r in csv.DictReader(f)}
    items, sections = [], []
    for src in originals("generality"):
        oid = src.stem
        o = core.load_ontology(src, cdi_namespace(src))
        defs = sorted(o.definitions.items())
        rng = random.Random(f"{SEED}:generality:{oid}")
        picked = sorted(rng.sample(defs, min(N_GENERALITY, len(defs))))
        rows = []
        for iri, text in picked:
            it = {"item": hashlib.sha256(iri.encode()).hexdigest()[:10], "ontology": oid, "group": INTEROP[oid][0],
                  "iri": iri, "label": o.terms[iri].label, "definition": text.strip()}
            items.append(it)
            rows.append([it["item"], iri, it["label"], it["definition"]])
        sections.append((f"{oid} ({INTEROP[oid][0]}): {len(picked)} of {len(defs)} defined classes",
                         ["item", "class", "label", "definition"], rows))
    order = sorted(items, key=lambda i: random.Random(f"{SEED}:order:{i['item']}").random())   # blind, mixed
    folder.mkdir(parents=True, exist_ok=True)
    with sheet.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "definition", *ANNOTATORS])
        for it in order:
            prev = old.get(it["item"], {})
            w.writerow([it["item"], it["definition"], *(prev.get(a, "") for a in ANNOTATORS)])
    save_json({"seed": SEED, "levels": list(core.SPECIFICITY_LEVELS), "items": items}, folder / "sample.json")
    levels = "\n".join(f"{k}. {lv}" for k, lv in enumerate(core.SPECIFICITY_LEVELS, 1))
    write_md(folder / "manifest.md", "Generality annotation sample",
             f"At most {N_GENERALITY} definitions per ontology (seed {SEED}), the text OntoReview's generality "
             f"score reads. Annotators rate each row of `annotation.csv` independently, without seeing the "
             f"ontology, with the level (1–5) that best describes the definition:\n\n{levels}\n\n"
             f"Enter the number in your column ({', '.join(ANNOTATORS)}); leave unused columns empty.", sections)


EXPERTS = ("expert_1", "expert_2", "expert_3")
# shown to experts instead of the ontology header (missing, or not a description: PROV-O's comment is a
# publication notice)
SHEET_TEXT = {
    "duo": ("Data Use Ontology (DUO)", "Terms that describe the permitted uses of and restrictions on datasets (GA4GH)."),
    "prov": ("W3C PROVenance Interchange Ontology (PROV-O)", "Classes and properties to represent and interchange "
             "provenance information: entities, activities and agents."),
    "time": ("OWL-Time", "An ontology of temporal concepts for describing the temporal properties of resources."),
}


def keep_csv(path: Path, key: str, head: list[str], rows: list[dict], keep: tuple[str, ...]) -> None:
    """Write a sheet people fill in; values already entered in the ``keep`` columns survive a rebuild."""
    import csv
    old = {}
    if path.is_file():
        with path.open() as f:
            old = {r[key]: r for r in csv.DictReader(f)}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, head)
        w.writeheader()
        for r in rows:
            prev = old.get(r[key], {})
            w.writerow(r | {c: prev.get(c, "") for c in keep})


def make_cdi_si() -> None:
    from ontoreview.quality_checks.cdi.core import read_ontology_header
    from ontoreview.quality_checks.cdi.si import fos_label
    rows = {}
    for src in originals("cdi_si"):
        group, home = INTEROP[src.stem]
        h = read_ontology_header(src)
        title, desc = (h.get("title") or "").strip(), " ".join((h.get("description") or "").split())[:300]
        if src.stem in SHEET_TEXT:
            title, desc = SHEET_TEXT[src.stem]
        rows[src.stem] = {"file": src.name, "group": group, "home_domain": home,
                          "title": title or src.stem, "description": desc}
    save_json({"ontologies": rows}, DATA / "cdi_si" / "ontologies.json")
    # blind expert ranking: no group, no score, mixed order
    order = sorted(rows, key=lambda k: random.Random(f"{SEED}:rank:{k}").random())
    keep_csv(DATA / "cdi_si" / "expert_ranking.csv", "ontology", ["ontology", "title", "description", *EXPERTS],
             [{"ontology": k, "title": rows[k]["title"], "description": rows[k]["description"]} for k in order], EXPERTS)
    # observed adoption, filled in by hand
    keep_csv(DATA / "cdi_si" / "reuse.csv", "ontology",
             ["ontology", "title", "reused_by_lov", "reused_by_ols", "source_note"],
             [{"ontology": k, "title": rows[k]["title"]} for k in sorted(rows)],
             ("reused_by_lov", "reused_by_ols", "source_note"))
    write_md(DATA / "cdi_si" / "manifest.md", "CDI / SI ontologies",
             "Known groups and each ontology's own scientific domain D (OECD field), set in `INTEROP` in "
             "`scripts/01_make_datasets.py`. Upper-level: foundational ontologies. Cross-domain: documented "
             "reuse across scientific fields. Domain-specific: built for one field.\n\n"
             "Sheets to fill in (entries are kept when the datasets are rebuilt):\n\n"
             "- `expert_ranking.csv`: each expert ranks all ontologies in their column, 1 = most usable outside "
             "its own field, without seeing the groups or any score. Every rank 1–N once.\n"
             "- `reuse.csv`: observed adoption, e.g. the number of vocabularies that reuse it in LOV "
             "(`reused_by_lov`) and the number of OLS ontologies that import or reuse it (`reused_by_ols`), with "
             "where and when it was counted (`source_note`).\n"
             "- `si_domain_review.csv` (written by `scripts/07_cdi_si.py`): for each domain SI counts, an expert "
             "answers `yes` or `no` in `verdict`: do the listed correspondences really link the ontology to that "
             "field?",
             [("Ontologies", ["ontology", "group", "own domain D"],
               [[k, v["group"], fos_label(v["home_domain"])] for k, v in rows.items()])])


def drop_bnode(g: Graph, b: BNode) -> None:
    """Remove a blank node's description and, recursively, the blank nodes it uses (lists, restrictions)."""
    for p, o in list(g.predicate_objects(b)):
        g.remove((b, p, o))
        if isinstance(o, BNode) and not any(True for _ in g.subjects(None, o)):
            drop_bnode(g, o)


# ------------------------------------------------------------------------------------------------ summary
def _table(head: list[str], rows: list[list]) -> list[str]:
    return ["| " + " | ".join(head) + " |", "|" + "|".join("---" if i == 0 else "---:" for i in range(len(head))) + "|",
            *("| " + " | ".join(str(c) for c in r) + " |" for r in rows), ""]


def write_summary() -> None:
    """data/DATASET_SUMMARY.md: what each task hides or injects, per ontology, from the ground-truth files."""
    import json
    from collections import Counter

    def gt(task):
        p = DATA / task / "ground_truth.json"
        return json.loads(p.read_text())["ontologies"] if p.is_file() else None

    out = ["# Dataset summary", "",
           f"Generated by `scripts/01_make_datasets.py` with OntoReview {VERSION} (seed {SEED}). Every number below is something that was "
           "**changed or hidden and will be evaluated**; the \"available\" columns show how many existed in the "
           "original ontology. Each change is listed individually in `data/<task>/manifest/<ontology>.md`.", ""]

    iri = gt("iri")
    if iri:
        altered_kinds = [("typo", "misspelled"), ("class_as_property", "class used as property"),
                         ("property_as_class", "property used as class"), ("missed_reuse", "re-created locally")]
        rows, tot = [], Counter()
        for oid, o in iri.items():
            c = Counter(i["type"] for i in o["items"])
            n = [c[k] for k, _ in altered_kinds]
            row = {"ext": o["external_refs"], "valid": o["valid_in_original"], "altered": sum(n),
                   "neg": len(o["negatives"]), "dep": c["deprecated"]}
            row["total"] = row["altered"] + row["dep"]
            assert row["altered"] + row["neg"] == row["valid"], oid      # every valid reference is counted once
            tot.update({k: c[k] for k, _ in altered_kinds})
            tot.update(row)
            rows.append([oid, row["ext"], row["valid"], *n, row["altered"], row["neg"], row["dep"], row["total"]])
        rows.append(["**total**", tot["ext"], tot["valid"], *(tot[k] for k, _ in altered_kinds), tot["altered"],
                     tot["neg"], tot["dep"], f"**{tot['total']}**"])
        out += ["## IRI validation and missed reuse", "",
                f"Per ontology, at most {N_TYPO} misspelled IRIs, 1 class used as a property, 1 property used as a "
                f"class, {N_REUSE} terms re-created locally (missed reuse) and {N_DEPRECATED} deprecated terms; fewer "
                "when an ontology has too few suitable references.", "",
                "How the columns relate:", "",
                "- The first four defect types each **alter a different reference that was valid in the original**; "
                "no reference carries more than one defect. **Valid in original = valid references altered + "
                "negatives.**",
                "- **Deprecated terms are references added** to the ontology, not changes to an existing reference, "
                "so they are not part of \"valid in original\".",
                "- **Defects injected = valid references altered + deprecated references added.**",
                "- **Negatives** are the valid references left unchanged; they should still be reported as valid.", ""]
        out += _table(["ontology", "external refs", "valid in original", *(t for _, t in altered_kinds),
                       "valid refs altered", "negatives (unchanged)", "deprecated refs added", "defects injected"],
                      rows)

    defs = gt("definition")
    if defs:
        rows = [[oid, o["candidates"], len(o["items"]), sum(not i["parents"] for i in o["items"])]
                for oid, o in defs.items()]
        rows.append(["**total**", sum(r[1] for r in rows), f"**{sum(r[2] for r in rows)}**", sum(r[3] for r in rows)])
        out += ["## Definitions", "",
                f"Held-out class definitions, at most {N_DEFINITIONS} per ontology (sampled when there are more). "
                "**Available** = own classes with a definition in the original. Classes without a parent have no gold "
                "genus, so the genus check skips them.", ""]
        out += _table(["ontology", "classes with a definition (available)", "definitions held out",
                       "held out without a parent"], rows)

    dr = gt("domainrange")
    if dr:
        rows = []
        for oid, o in dr.items():
            d, r = o["domain"], o["range"]
            hidden = lambda part: sum(not i["gold_in_prompt_list"] for i in part["items"])  # noqa: E731
            rows.append([oid, o["prompt_classes"], min(o["prompt_classes"], PROMPT_CLASS_LIMIT), d["candidates"],
                         len(d["items"]), hidden(d), r["candidates"], len(r["items"]), hidden(r)])
        rows.append(["**total**", "", "", sum(r[3] for r in rows), f"**{sum(r[4] for r in rows)}**",
                     sum(r[5] for r in rows), sum(r[6] for r in rows), f"**{sum(r[7] for r in rows)}**",
                     sum(r[8] for r in rows)])
        out += ["## Domains and ranges", "",
                f"Held-out `rdfs:domain` and `rdfs:range` values, at most {N_DOMAIN} domains and {N_RANGE} ranges per "
                "ontology, in separate files. **Available** = own properties with a named domain (or range) in the "
                f"original. **Eligible classes** are all classes OntoReview could offer the model (its own classes and "
                f"the external classes it declares), counted before truncation; the prompt then shows the "
                f"{PROMPT_CLASS_LIMIT} most relevant to the property (**shown in prompt**), ranked the same way in "
                f"every run. Where eligible exceeds {PROMPT_CLASS_LIMIT}, some gold answers are not shown; OntoReview "
                "still accepts them if the model names the IRI unprompted, so they are reported separately "
                "(**gold not shown**). Held out = every domain (or range) assertion of the property removed, "
                "anonymous class expressions included.", ""]
        out += _table(["ontology", "eligible classes (before truncation)", "shown in prompt (max 80)",
                       "domains (available)", "domains held out", "domains: gold not shown",
                       "ranges (available)", "ranges held out",
                       "ranges: gold not shown"], rows)

    same = gt("samedomainrange")
    if same:
        rows = [[oid, len(o["domain"]["items"]), len(o["range"]["items"]),
                 sum(not i["gold_in_prompt_list"] for w in ("domain", "range") for i in o[w]["items"])]
                for oid, o in same.items()]
        rows.append(["**total**", f"**{sum(r[1] for r in rows)}**", f"**{sum(r[2] for r in rows)}**",
                     sum(r[3] for r in rows)])
        out += ["## Same suggestion across runs (samedomainrange)", "",
                f"A sample of the held-out domains and ranges above (at most {N_SAME} each per ontology, same altered "
                f"files). `scripts/04_consistency.py` asks each property {N_RUNS} times (default) in separate "
                "processes and checks that the prompt and the suggested classes are the same in every run.", ""]
        out += _table(["ontology", "domains asked", "ranges asked", "gold not shown"], rows)

    gen_p = DATA / "generality" / "sample.json"
    if gen_p.is_file():
        import csv
        items = json.loads(gen_p.read_text())["items"]
        with (DATA / "generality" / "annotation.csv").open() as f:
            rated = Counter(a for r in csv.DictReader(f) for a in ANNOTATORS if (r.get(a) or "").strip())
        by = Counter((i["group"], i["ontology"]) for i in items)
        rows = [[o, g, n] for (g, o), n in sorted(by.items())] + [["**total**", "", f"**{len(items)}**"]]
        out += ["## Generality annotation sample", "",
                f"At most {N_GENERALITY} class definitions per ontology, rated blind on OntoReview's five "
                "specificity levels in `data/generality/annotation.csv`. Ratings so far: "
                + (", ".join(f"{a} {rated[a]}" for a in ANNOTATORS if rated[a]) or "none") + ".", ""]
        out += _table(["ontology", "group", "definitions"], rows)
    cdi_p = DATA / "cdi_si" / "ontologies.json"
    if cdi_p.is_file():
        from ontoreview.quality_checks.cdi.si import fos_label
        rows = [[k, v["group"], fos_label(v["home_domain"])] for k, v in json.loads(cdi_p.read_text())["ontologies"].items()]
        out += ["## CDI / SI known groups", "", "Scored by `scripts/07_cdi_si.py`; groups and own domains are set in "
                "`INTEROP` in `scripts/01_make_datasets.py`.", ""]
        out += _table(["ontology", "group", "own domain D"], rows)

    (DATA / "DATASET_SUMMARY.md").write_text("\n".join(out))
    print(f"wrote {DATA / 'DATASET_SUMMARY.md'}", flush=True)


def main(tasks: list[str]) -> None:
    tasks = tasks or ["iri", "definition", "domainrange", "samedomainrange", "generality", "cdi_si"]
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
    if "samedomainrange" in tasks:
        import json
        p = DATA / "domainrange" / "ground_truth.json"
        if not p.is_file():
            raise SystemExit("samedomainrange is a sample of domainrange: build domainrange first")
        print("samedomainrange … from data/domainrange/", flush=True)
        save_json({"seed": SEED, "runs": N_RUNS, "ontologies": make_samedomainrange(json.loads(p.read_text())["ontologies"])},
                  DATA / "samedomainrange" / "ground_truth.json")
    if "generality" in tasks:
        print("generality …", flush=True)
        make_generality()
    if "cdi_si" in tasks:
        print("cdi_si …", flush=True)
        make_cdi_si()
    write_summary()


if __name__ == "__main__":
    main(sys.argv[1:])
