# IRI dataset: saref

Original: `data/iri/original/saref.ttl` · altered: `data/iri/altered/saref.ttl` · seed 42. 17 external references, 17 valid in the original (offline, bundled registry). 9 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 2 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 8 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/description | http://purl.org/dc/terms/descritpion | 2 | unverified |
| http://www.w3.org/2004/02/skos/core#example | http://www.w3.org/2004/02/skos/core#exampel | 21 | unverified |
| http://purl.org/dc/terms/modified | http://purl.org/dc/terms/modfiied | 2 | unverified |
| http://www.w3.org/2004/02/skos/core#note | http://www.w3.org/2004/02/skos/core#ntoe | 28 | unverified |
| http://purl.org/dc/terms/creator | http://purl.org/dc/terms/creatro | 8 | unverified |

## External class used as a property (0)

None.

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/publisher | http://purl.org/dc/terms/publisher | <https://saref.etsi.org/core/ActuatingFunction> rdfs:subClassOf <http://purl.org/dc/terms/publisher> | type_not_declared |

## Deprecated terms referenced (2)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/2006/time#inXSDDateTime | http://www.w3.org/2006/time#inXSDDateTime | <https://saref.etsi.org/core/ActuatingFunction> <http://www.w3.org/2006/time#inXSDDateTime> "injected" | deprecated |
| http://www.w3.org/2006/time#Year | http://www.w3.org/2006/time#Year | <https://saref.etsi.org/core/ActuatingFunction> rdfs:subClassOf <http://www.w3.org/2006/time#Year> | deprecated |

## Missed reuse (external term re-created locally) (3)

| original IRI | local copy | triples changed | expected |
|---|---|---|---|
| http://www.w3.org/2004/02/skos/core#narrower | https://saref.etsi.org/core/narrower | 10 | OR029 → http://www.w3.org/2004/02/skos/core#narrower |
| http://www.w3.org/2006/time#TemporalEntity | https://saref.etsi.org/core/TemporalEntity | 3 | OR029 → http://www.w3.org/2006/time#TemporalEntity |
| http://www.w3.org/2004/02/skos/core#broader | https://saref.etsi.org/core/broader | 21 | OR029 → http://www.w3.org/2004/02/skos/core#broader |

## Unchanged valid references (negatives) (8)

| IRI | roles |
|---|---|
| http://purl.org/dc/terms/issued | property |
| http://purl.org/dc/terms/license | property |
| http://purl.org/dc/terms/source | property |
| http://purl.org/dc/terms/title | property |
| http://purl.org/vocab/vann/preferredNamespacePrefix | property |
| http://purl.org/vocab/vann/preferredNamespaceUri | property |
| http://www.w3.org/2004/02/skos/core#historyNote | property |
| http://www.w3.org/2004/02/skos/core#scopeNote | property |
