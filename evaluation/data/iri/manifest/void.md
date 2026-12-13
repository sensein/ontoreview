# IRI dataset: void

Original: `data/iri/original/void.ttl` · altered: `data/iri/altered/void.ttl` · seed 42. 23 external references, 17 valid in the original (offline, bundled registry). 10 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 1 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 7 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/type | http://purl.org/dc/terms/tyype | 1 | unverified |
| http://purl.org/dc/elements/1.1/creator | http://purl.org/dc/elements/1.1/creeator | 4 | unverified |
| http://purl.org/dc/terms/publisher | http://purl.org/dc/terms/pbulisher | 1 | unverified |
| http://purl.org/dc/terms/description | http://purl.org/dc/terms/desciption | 1 | unverified |
| http://xmlns.com/foaf/0.1/homepage | http://xmlns.com/foaf/0.1/hommepage | 9 | unverified |

## External class used as a property (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://xmlns.com/foaf/0.1/Person | http://xmlns.com/foaf/0.1/Person | <http://rdfs.org/ns/void#Dataset> <http://xmlns.com/foaf/0.1/Person> "injected" | type_not_declared |

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/ns/adms#status | http://www.w3.org/ns/adms#status | <http://rdfs.org/ns/void#Dataset> rdfs:subClassOf <http://www.w3.org/ns/adms#status> | type_not_declared |

## Deprecated terms referenced (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/ns/adms#schemeAgency | http://www.w3.org/ns/adms#schemeAgency | <http://rdfs.org/ns/void#Dataset> <http://www.w3.org/ns/adms#schemeAgency> "injected" | deprecated |

## Missed reuse (external term re-created locally) (3)

| original IRI | local copy | triples changed | expected |
|---|---|---|---|
| http://xmlns.com/foaf/0.1/Document | http://rdfs.org/ns/void#Document | 3 | OR029 → http://xmlns.com/foaf/0.1/Document |
| http://xmlns.com/foaf/0.1/name | http://rdfs.org/ns/void#name | 8 | OR029 → http://xmlns.com/foaf/0.1/name |
| http://xmlns.com/foaf/0.1/member | http://rdfs.org/ns/void#member | 4 | OR029 → http://xmlns.com/foaf/0.1/member |

## Unchanged valid references (negatives) (7)

| IRI | roles |
|---|---|
| http://purl.org/dc/terms/Agent | class |
| http://purl.org/dc/terms/created | property |
| http://purl.org/dc/terms/modified | property |
| http://purl.org/dc/terms/title | property |
| http://purl.org/vocab/vann/preferredNamespacePrefix | property |
| http://purl.org/vocab/vann/preferredNamespaceUri | property |
| http://xmlns.com/foaf/0.1/mbox | property |
