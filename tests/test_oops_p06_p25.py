"""OOPS! P06 and P25 merge with OR014 and OR025; the OR025 repair also clears P25."""

import pytest
from rdflib import URIRef
from rdflib.namespace import OWL, RDF

from ontoreview.fixes import FixSession
from ontoreview.fixes.external import external_suggestions
from ontoreview.report.models import ExternalItem, new_report

T = """@prefix : <http://example.org/s#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
<http://example.org/s> a owl:Ontology ; dcterms:title "S"@en ; dcterms:description "Test."@en ;
  dcterms:license <https://creativecommons.org/licenses/by/4.0/> ; dcterms:creator "Me" .
:A a owl:Class ; rdfs:label "a"@en ; rdfs:subClassOf :B .
:B a owl:Class ; rdfs:label "b"@en ; rdfs:subClassOf :A .
:nextTo a owl:ObjectProperty ; rdfs:label "next to"@en ; owl:inverseOf :nextTo .
:near a owl:ObjectProperty, owl:SymmetricProperty ; rdfs:label "near"@en ; owl:inverseOf :near .
"""
NS = "http://example.org/s#"


@pytest.fixture
def sess(tmp_path):
    p = tmp_path / "s.ttl"
    p.write_text(T)
    return FixSession(p)


def oops(*items):
    return new_report("oops", [ExternalItem(c, c, "warning", affected=a) for c, a in items])


def test_or025_not_symmetric_declares_and_drops_inverse(sess):
    x = next(x for x in sess.suggestions if x.rule == "OR025" and x.subject == NS + "nextTo")
    first = x.options[0]
    p = f"<{NS}nextTo>"
    assert (p, f"<{RDF.type}>", f"<{OWL.SymmetricProperty}>") in first.add
    assert (p, f"<{OWL.inverseOf}>", p) in first.remove
    after, g = sess._findings_after([first])
    assert not [f for f in after.findings if f.rule == "OR025"]
    assert (URIRef(NS + "nextTo"), OWL.inverseOf, None) not in g      # P25 would no longer fire


def test_p25_on_symmetric_property_gets_redundancy_fix(sess):
    assert not [x for x in sess.suggestions if x.rule == "OR025" and x.subject == NS + "near"]  # OR025 is silent
    external_suggestions(sess, [oops(("P25", [NS + "near"]))])
    x = next(x for x in sess.suggestions if x.rule == "OR025" and x.subject == NS + "near")
    assert "safe" in x.flags and len(x.options) == 1 and not x.options[0].add
    assert any("OOPS!" in r for r in x.reported_by)


def test_p06_and_p25_merge_into_one_issue_each(sess):
    rep = sess.report
    rep.external = [oops(("P06", [NS + "A"]), ("P25", [NS + "nextTo"]))]
    issues = {i["key"]: i for i in rep.merged_issues()}
    assert "OOPS!:P06" not in issues and "OOPS!:P25" not in issues
    assert set(issues["OR014"]["found_by"]) == {"OntoReview", "OOPS!"}
    assert set(issues["OR025"]["found_by"]) == {"OntoReview", "OOPS!"}
