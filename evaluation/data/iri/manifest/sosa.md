# IRI dataset: sosa

Original: `data/iri/original/sosa.ttl` · altered: `data/iri/altered/sosa.ttl` · seed 42. 16 external references, 13 valid in the original (offline, bundled registry). 8 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 0 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 5 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/description | http://purl.org/dc/terms/desciption | 2 | unverified |
| http://www.w3.org/2004/02/skos/core#definition | http://www.w3.org/2004/02/skos/core#dfeinition | 37 | unverified |
| http://purl.org/dc/terms/title | http://purl.org/dc/terms/titlle | 2 | unverified |
| http://purl.org/dc/terms/created | http://purl.org/dc/terms/creaated | 2 | unverified |
| http://www.w3.org/2004/02/skos/core#note | http://www.w3.org/2004/02/skos/core#nte | 3 | unverified |

## External class used as a property (0)

None.

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/rights | http://purl.org/dc/terms/rights | <http://www.w3.org/ns/sosa/ActuatableProperty> rdfs:subClassOf <http://purl.org/dc/terms/rights> | type_not_declared |

## Deprecated terms referenced (0)

None.

## Missed reuse (external term re-created locally) (2)

| original IRI | local copy | triples changed | expected |
|---|---|---|---|
| http://xmlns.com/foaf/0.1/Agent | http://www.w3.org/ns/sosa/Agent | 2 | OR029 → http://xmlns.com/foaf/0.1/Agent |
| http://xmlns.com/foaf/0.1/name | http://www.w3.org/ns/sosa/name | 2 | OR029 → http://xmlns.com/foaf/0.1/name |

## Unchanged valid references (negatives) (5)

| IRI | roles |
|---|---|
| http://purl.org/dc/terms/creator | property |
| http://purl.org/dc/terms/license | property |
| http://purl.org/vocab/vann/preferredNamespacePrefix | property |
| http://purl.org/vocab/vann/preferredNamespaceUri | property |
| http://www.w3.org/2004/02/skos/core#example | property |
