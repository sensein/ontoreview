"""The AI repair prompts are readable and the same in every run: language choice (regional tags such as en-US),
the term context (labels, not token lists; fixed order) and the domain/range candidate list (relevance first)."""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap
from types import SimpleNamespace

from ontoreview.config import Config
from ontoreview.fixes.ai import MAX_LISTED, _context, ranked_classes
from ontoreview.loader import load_ontology
from ontoreview.model.extract import extract

EX = "http://example.org/x#"

TTL = textwrap.dedent(f"""\
    @prefix : <{EX}> .
    @prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    @prefix skos: <http://www.w3.org/2004/02/skos/core#> .
    <{EX[:-1]}> a owl:Ontology ; rdfs:label "X" .
    :Sensor a owl:Class ; rdfs:label "Sensor" .
    :Observation a owl:Class ; rdfs:label "Observation" .
    :Platform a owl:Class ; rdfs:label "Platform" .
    :Event a owl:Class ; rdfs:label "Event" .
    :resolution a owl:DatatypeProperty ;
        rdfs:label "resolución (metros)"@es, "spatial resolution (meters)"@en-US,
                   "spatial resolution (metres)"@en-GB, "rozlišení (metry)"@cs ;
        skos:definition "rozestup"@cs, "minimum separation"@en-GB, "separación mínima"@es .
    :madeBySensor a owl:ObjectProperty ; rdfs:label "made by sensor" ;
        rdfs:domain [ a owl:Class ; owl:unionOf (:Observation :Event) ] ; rdfs:range :Sensor .
    """)


def _onto(tmp_path):
    p = tmp_path / "x.ttl"
    p.write_text(TTL)
    return extract(load_ontology(str(p)), Config())


def test_regional_english_is_preferred_over_other_languages(tmp_path):
    t = _onto(tmp_path).terms[EX + "resolution"]
    assert t.label == "spatial resolution (metres)"        # en-GB before en-US (sorted), never cs/es
    assert t.definition == "minimum separation"


def test_context_shows_class_expressions_as_labels(tmp_path):
    onto = _onto(tmp_path)
    ctx = _context(onto, onto.terms[EX + "madeBySensor"])
    assert "Ref(" not in ctx and "('ref'" not in ctx
    assert "Domain: Observation or Event" in ctx
    assert "Range: Sensor" in ctx


def test_candidates_are_ranked_by_relevance_then_label(tmp_path):
    onto = _onto(tmp_path)
    ranked = [c.label for c in ranked_classes(onto, onto.terms[EX + "madeBySensor"], "range")]
    assert ranked[0] == "Sensor"                             # shares a word with "made by sensor"
    assert ranked[1:] == sorted(ranked[1:], key=str.lower)   # the rest: by label
    assert MAX_LISTED == 80


def test_prompt_inputs_do_not_depend_on_the_hash_seed(tmp_path):
    """Same ontology, different PYTHONHASHSEED: same label, definition, context and candidate order."""
    p = tmp_path / "x.ttl"
    p.write_text(TTL)
    code = textwrap.dedent(f"""
        from ontoreview.config import Config
        from ontoreview.fixes.ai import _context, ranked_classes
        from ontoreview.loader import load_ontology
        from ontoreview.model.extract import extract
        onto = extract(load_ontology({str(p)!r}), Config())
        for iri, t in sorted(onto.terms.items()):
            print(iri, t.label, t.definition)
            if t.kind.endswith("property"):
                print(_context(onto, t))
                print([c.iri for c in ranked_classes(onto, t, "domain")])
        """)
    outs = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True,
                           env={**os.environ, "PYTHONHASHSEED": seed, "DO_NOT_TRACK": "1"}).stdout
            for seed in ("0", "1", "7")}
    assert len(outs) == 1


def test_session_shape_is_enough_for_ranking(tmp_path):
    onto = _onto(tmp_path)
    s = SimpleNamespace(onto=onto, graph=None)
    assert {c.iri for c in ranked_classes(s.onto, onto.terms[EX + "resolution"], "domain")} == {
        EX + "Sensor", EX + "Observation", EX + "Platform", EX + "Event"}
