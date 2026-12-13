# IRI dataset: locn

Original: `data/iri/original/locn.ttl` · altered: `data/iri/altered/locn.ttl` · seed 42. 33 external references, 23 valid in the original (offline, bundled registry). 9 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 0 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 14 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/mediator | http://purl.org/dc/terms/meiator | 1 | unverified |
| http://purl.org/vocab/vann/preferredNamespaceUri | http://purl.org/vocab/vann/preferredNamespacceUri | 1 | unverified |
| http://purl.org/vocab/vann/preferredNamespacePrefix | http://purl.org/vocab/vann/preferredNamespacePrefxi | 1 | unverified |
| http://www.w3.org/ns/dcat#mediaType | http://www.w3.org/ns/dcat#mediayTpe | 3 | unverified |
| http://purl.org/vocab/vann/example | http://purl.org/vocab/vann/exapmle | 1 | unverified |

## External class used as a property (0)

None.

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/hasFormat | http://purl.org/dc/terms/hasFormat | <http://www.w3.org/ns/locn#Address> rdfs:subClassOf <http://purl.org/dc/terms/hasFormat> | type_not_declared |

## Deprecated terms referenced (0)

None.

## Missed reuse (external term re-created locally) (3)

| original IRI | local copy | triples changed | expected |
|---|---|---|---|
| http://purl.org/dc/terms/Location | http://www.w3.org/ns/locn#Location | 7 | OR029 → http://purl.org/dc/terms/Location |
| http://xmlns.com/foaf/0.1/maker | http://www.w3.org/ns/locn#maker | 1 | OR029 → http://xmlns.com/foaf/0.1/maker |
| http://xmlns.com/foaf/0.1/depiction | http://www.w3.org/ns/locn#depiction | 1 | OR029 → http://xmlns.com/foaf/0.1/depiction |

## Unchanged valid references (negatives) (14)

| IRI | roles |
|---|---|
| http://purl.org/dc/terms/abstract | property |
| http://purl.org/dc/terms/conformsTo | property |
| http://purl.org/dc/terms/format | property |
| http://purl.org/dc/terms/identifier | property |
| http://purl.org/dc/terms/issued | property |
| http://purl.org/dc/terms/license | property |
| http://purl.org/dc/terms/modified | property |
| http://purl.org/dc/terms/rights | property |
| http://purl.org/dc/terms/title | property |
| http://purl.org/vocab/vann/changes | property |
| http://purl.org/vocab/vann/usageNote | property |
| http://xmlns.com/foaf/0.1/homepage | property |
| http://xmlns.com/foaf/0.1/mbox | property |
| http://xmlns.com/foaf/0.1/name | property |
