"""Fixes for the three rules that used to be reported without a suggestion (fix.md):
OR016 duplicate labels, OR019 naming convention, OR028 multiple domains or ranges."""

import pytest
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS

from ontoreview.fixes import FixSession

T = """@prefix : <http://example.org/t#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
<http://example.org/t> a owl:Ontology ; dcterms:title "T"@en ; dcterms:description "Test."@en ;
  dcterms:license <https://creativecommons.org/licenses/by/4.0/> ; dcterms:creator "Me" .
:Food a owl:Class ; rdfs:label "food"@en .
:Pizza a owl:Class ; rdfs:label "pizza"@en ; rdfs:subClassOf :Food .
:Topping a owl:Class ; rdfs:label "topping"@en ; rdfs:subClassOf :Food .
:ToppingLayer a owl:Class ; rdfs:label "topping"@en ; rdfs:subClassOf :Pizza .
:spicy_pizza a owl:Class ; rdfs:subClassOf :Pizza .
:Base a owl:Class ; rdfs:label "base"@en .
:hasTopping a owl:ObjectProperty ; rdfs:label "has topping"@en ;
  rdfs:domain :Pizza, :Food ; rdfs:range :Topping .
:eats a owl:ObjectProperty ; rdfs:label "eats"@en ; rdfs:range :spicy_pizza .
"""
NS = "http://example.org/t#"


@pytest.fixture
def sess(tmp_path):
    p = tmp_path / "t.ttl"
    p.write_text(T)
    return FixSession(p)


def one(s, rule):
    xs = [x for x in s.suggestions if x.rule == rule]
    assert xs, f"no suggestion for {rule}"
    return xs[0]


def test_or016_distinguishing_labels(sess):
    x = one(sess, "OR016")
    assert x.kind == "U" and len(x.fields) == 2 and "guess" in x.flags
    vals = {f.name: f.value for f in x.fields}
    assert len({v.lower() for v in vals.values()}) == 2          # the pre-filled labels differ
    assert vals[NS + "ToppingLayer"] == "topping layer"         # from the readable local name
    sess.accept(x.id)                                            # accepting confirms the pre-filled labels
    after, g = sess._findings_after([sess.accepted[x.id].option])
    assert not [f for f in after.findings if f.rule == "OR016"]
    assert (URIRef(NS + "ToppingLayer"), RDFS.label, Literal("topping layer", lang="en")) in g


def test_or016_unchanged_field_keeps_label(sess):
    x = one(sess, "OR016")
    a = sess.accept(x.id, values={NS + "Topping": "topping", NS + "ToppingLayer": "topping layer"})
    assert all(NS + "Topping>" not in tr[0] for tr in a.option.add + a.option.remove)


def test_or019_label_then_breaking_rename(sess):
    x = one(sess, "OR019")
    labels = [o for o in x.options if o.label.startswith("Add the label")]
    rename = [o for o in x.options if o.label.startswith("Rename to `SpicyPizza`")]
    assert labels and rename
    g = Graph()
    g.parse(data=T, format="turtle")
    rename[0].apply_to(g)
    old, new = URIRef(NS + "spicy_pizza"), URIRef(NS + "SpicyPizza")
    assert (old, OWL.deprecated, Literal(True)) in g and (old, DCTERMS.isReplacedBy, new) in g
    assert (new, RDFS.subClassOf, URIRef(NS + "Pizza")) in g and (old, RDFS.subClassOf, None) not in g
    assert (URIRef(NS + "eats"), RDFS.range, new) in g and (URIRef(NS + "eats"), RDFS.range, old) not in g
    assert (old, RDF.type, OWL.Class) in g                      # the old IRI stays declared


def test_or028_union_or_keep_one(sess):
    x = one(sess, "OR028")
    assert "domain" in x.title and x.options[0].label.startswith("Any of:")
    assert [o.label for o in x.options[1:]] == ["Keep only food", "Keep only pizza"]
    after, g = sess._findings_after([x.options[0]])
    assert not [f for f in after.findings if f.rule == "OR028"]
    assert not [f for f in after.findings if f.rule == "OR012" and f.subject == NS + "hasTopping"]
    dom = list(g.objects(URIRef(NS + "hasTopping"), RDFS.domain))
    assert len(dom) == 1 and (dom[0], OWL.unionOf, None) in g


def test_all_26_rules_have_a_suggestion():
    from ontoreview.fixes.rules import FIXERS
    from ontoreview.quality_checks import REGISTRY
    from ontoreview.quality_checks import rules as _r  # noqa: F401
    assert {r.id for r in REGISTRY} <= set(FIXERS)
