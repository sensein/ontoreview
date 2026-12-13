"""AI drafts for fixes: definitions for terms without one, refined definitions, and an ontology
description. Each draft is an ``L`` suggestion: shown with the model that wrote it, applied only
when the user accepts it (as is, or edited).

    src = pick_source(cfg.ai)                       # Hugging Face → Ollama → API, per priority
    s = draft_definition(session, term_iri, src)    # Suggestion; session.accept(s.id, text=…)
"""

from __future__ import annotations

import hashlib

from rdflib import Literal, URIRef
from rdflib.namespace import DCTERMS, RDFS, SKOS

from ..model import Option, Suggestion, n3
from .prompts import prompt
from .sources import AIError, extract_json, make_source, pick_source

# the prompt texts live in prompts.md (editable; ONTOREVIEW_PROMPTS overrides sections)
DEF_SCHEMA = {"type": "object", "properties": {"definition": {"type": "string"}, "reason": {"type": "string"}},
              "required": ["definition"]}
DESC_SCHEMA = {"type": "object", "properties": {"description": {"type": "string"}}, "required": ["description"]}
IAO_DEF = URIRef("http://purl.obolibrary.org/obo/IAO_0000115")
DEF_PROPS = (SKOS.definition, IAO_DEF, RDFS.comment)


def _ask(source, user: str, schema: dict, key: str) -> tuple[dict, dict]:
    """Ask once, retry once on invalid output; return (answer, provenance)."""
    last = None
    for _ in range(2):
        try:
            ans = source.generate(prompt("system"), user, schema)
            text = ans.get(key)
            if (isinstance(text, str) and text.strip()) or (isinstance(text, list) and text):
                prov = source.describe() | {"type": "llm",
                                            "prompt_sha256": hashlib.sha256(user.encode()).hexdigest()[:16]}
                from ... import telemetry
                telemetry.note_ai(prov)
                return ans, prov
            last = f"the answer has no {key}"
        except (ValueError, KeyError, TypeError) as e:
            last = str(e)
    raise AIError(f"The model's answer was not usable ({last}); nothing was suggested.")


def _expr_label(expr) -> str:
    """A class expression as readable text with labels ("Delegation or Derivation"), not the token list."""
    return "".join(v.label if k == "ref" else str(v) for k, v in expr).strip()


def _by_label(refs):
    return sorted(refs, key=lambda r: (r.label.lower(), r.iri))


def _context(onto, t) -> str:
    """The term's context for a prompt. Everything is listed in a fixed order (by label), so the same
    ontology gives the same prompt in every run."""
    lines = [f"Term: {t.label} ({t.kind_label})", f"IRI: {t.iri}"]
    if t.superclasses:
        lines.append("Parents: " + ", ".join(r.label for r in _by_label(t.superclasses)[:5]))
    if t.subclasses:
        lines.append("Children: " + ", ".join(r.label for r in _by_label(t.subclasses)[:5]))
    if getattr(t, "domain", None):
        lines.append("Domain: " + "; ".join(sorted(_expr_label(d) for d in t.domain)[:3]))
    if getattr(t, "range", None):
        lines.append("Range: " + "; ".join(sorted(_expr_label(r) for r in t.range)[:3]))
    syn = sorted({x for v in t.labels.values() for x in v if x != t.label})[:5]
    if syn:
        lines.append("Other labels: " + ", ".join(syn))
    if onto.metadata.title:
        lines.append(f"Ontology: {onto.metadata.title}")
    return "\n".join(lines)


def draft_definition(session, iri: str, source) -> Suggestion:
    """A definition for a term that has none (genus–differentia: "A <parent> that …")."""
    t = session.onto.terms[iri]
    user = prompt("definition", context=_context(session.onto, t))
    ans, prov = _ask(source, user, DEF_SCHEMA, "definition")
    text = ans["definition"].strip()
    return Suggestion("OR011", iri, "L", "Add a definition (AI draft)",
                      f"Drafted from the label, parents and children of “{t.label}”. Check it before accepting.",
                      options=[Option("Use this definition", add=[n3((URIRef(iri), SKOS.definition, Literal(text, lang="en")))],
                                      confidence="medium", reason=ans.get("reason", ""))],
                      made_by=prov)


def refine_definition(session, iri: str, source, instruction: str = "") -> Suggestion:
    """A clearer (or more general) version of an existing definition, on the same property."""
    t = session.onto.terms[iri]
    g = session.graph
    old = next(((p, o) for p in DEF_PROPS for o in g.objects(URIRef(iri), p) if isinstance(o, Literal)), None)
    if old is None:
        return draft_definition(session, iri, source)
    p, o = old
    how = instruction or prompt("refine_default")
    user = prompt("refine", context=_context(session.onto, t), current=str(o), how=how)
    ans, prov = _ask(source, user, DEF_SCHEMA, "definition")
    text = ans["definition"].strip()
    s = Suggestion("FX010", iri, "L", "Refined definition: AI draft",
                   f"Current: “{o}”.",
                   options=[Option("Use the refined definition", remove=[n3((URIRef(iri), p, o))],
                                   add=[n3((URIRef(iri), p, Literal(text, lang=o.language or "en")))],
                                   confidence="medium", reason=ans.get("reason", ""))],
                   made_by=prov)
    return s


def draft_description(session, source) -> tuple[str, dict]:
    """Text for the ontology description (the required-metadata field), from its title and classes."""
    onto = session.onto
    classes = [t.label for t in onto.terms.values() if t.kind == "class" and not t.imported][:25]
    user = prompt("description", title=onto.metadata.title or "(none)", namespace=onto.namespace,
                  classes=", ".join(classes))
    ans, prov = _ask(source, user, DESC_SCHEMA, "description")
    return ans["description"].strip(), prov


CHOICE_SCHEMA = {"type": "object", "properties": {"choices": {"type": "array", "items": {
    "type": "object", "properties": {"iri": {"type": "string"}, "reason": {"type": "string"}}, "required": ["iri"]}}},
    "required": ["choices"]}
XSD = "http://www.w3.org/2001/XMLSchema#"


MAX_LISTED = 80          # candidate classes shown in a domain/range prompt


def _words(text: str | None) -> set[str]:
    import re
    return {w[:-1] if len(w) > 4 and w.endswith("s") else w for w in re.findall(r"[a-z]{3,}", (text or "").lower())}


def ranked_classes(onto, t, which: str) -> list:
    """The ontology's classes in the order a domain/range prompt lists them: most relevant first.

    Relevance = words a class label shares with the property's label, local name and definition. (The
    property's other side is not used: a range is rarely the domain class, so it would push the wrong classes
    up.) Ties: the ontology's own classes before external ones, then label and IRI. The order never depends on graph or set order, so the
    same ontology lists the same classes in every run, and with more than MAX_LISTED classes the relevant ones
    are the ones shown."""
    query = _words(" ".join([t.label, t.local_name or "", t.definition or ""]))
    classes = [c for c in onto.terms.values() if c.kind == "class" and not c.imported]
    return sorted(classes, key=lambda c: (-len(_words(c.label) & query), c.external, c.label.lower(), c.iri))


def suggest_domain_range(session, iri: str, which: str, source) -> Suggestion:
    """Up to three ranked domain (or range) candidates for a property, each with a reason. Only IRIs of the
    ontology's own classes (or XSD types for a datatype range) are kept; anything else is discarded. The prompt
    lists at most MAX_LISTED classes, most relevant first (:func:`ranked_classes`); a class the prompt did not
    list is still accepted."""
    from rdflib.namespace import RDFS as _RDFS
    t = session.onto.terms[iri]
    if which == "range" and t.kind == "datatype_property":
        cands = {f"{XSD}{x}": f"xsd:{x}" for x in ("string", "boolean", "integer", "decimal", "double", "dateTime",
                                                   "date", "anyURI")}
    else:
        cands = {c.iri: c.label for c in ranked_classes(session.onto, t, which)}
    if not cands:
        raise AIError("No classes to choose from.")
    listing = "\n".join(f"{k} | {v}" for k, v in list(cands.items())[:MAX_LISTED])
    user = prompt("domain_range", context=_context(session.onto, t), definition=t.definition or "(none)",
                  which=which, role=prompt(f"role_{which}"), listing=listing)
    ans, prov = _ask(source, user, CHOICE_SCHEMA, "choices")
    pred = _RDFS.domain if which == "domain" else _RDFS.range
    opts = []
    for i, c in enumerate([c for c in ans["choices"] if isinstance(c, dict) and c.get("iri") in cands][:3]):
        opts.append(Option(f"{which.title()}: {cands[c['iri']]}", add=[n3((URIRef(iri), pred, URIRef(c["iri"])))],
                           confidence=("high", "medium", "low")[i], reason=str(c.get("reason", ""))))
    if not opts:
        raise AIError("The model suggested no class of this ontology; pick one yourself.")
    return Suggestion("OR012" if which == "domain" else "OR013", iri, "L", f"Add a {which} (AI suggestion)",
                      "Suggested from the property's name, definition and the ontology's classes. Check before accepting.",
                      options=opts, made_by=prov)


def ai_suggestions(session, source, limit: int = 20) -> list[Suggestion]:
    """AI drafts for terms without a definition (OR011), added to the session."""
    out = []
    for f in session.report.findings:
        if len(out) >= limit or f.subject not in session.onto.terms:
            continue
        if f.rule == "OR011":
            out.append(session.replace(draft_definition(session, f.subject, source)))
        elif f.rule in ("OR012", "OR013") and any(x.rule == f.rule and x.subject == f.subject and x.kind == "U"
                                                 for x in session.suggestions):
            try:
                out.append(session.replace(suggest_domain_range(
                    session, f.subject, "domain" if f.rule == "OR012" else "range", source)))
            except AIError:
                pass        # keep the plain choice
    return out


__all__ = ["AIError", "DCTERMS", "ai_suggestions", "suggest_domain_range", "draft_definition", "draft_description", "extract_json",
           "make_source", "pick_source", "refine_definition"]
