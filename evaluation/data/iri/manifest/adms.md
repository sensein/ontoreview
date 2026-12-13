# IRI dataset: adms

Original: `data/iri/original/adms.ttl` · altered: `data/iri/altered/adms.ttl` · seed 42. 17 external references, 13 valid in the original (offline, bundled registry). 9 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 0 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 4 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| https://schema.org/affiliation | https://schema.org/affiliatiion | 3 | unverified |
| http://purl.org/dc/terms/license | http://purl.org/dc/terms/licene | 1 | unverified |
| http://purl.org/dc/terms/isReplacedBy | http://purl.org/dc/terms/iReplacedBy | 1 | unverified |
| http://www.w3.org/2004/02/skos/core#Concept | http://www.w3.org/2004/02/skos/core#Cnocept | 3 | unverified |
| http://purl.org/dc/terms/issued | http://purl.org/dc/terms/isssued | 1 | unverified |

## External class used as a property (0)

None.

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://xmlns.com/foaf/0.1/mbox | http://xmlns.com/foaf/0.1/mbox | <http://www.w3.org/ns/adms#Asset> rdfs:subClassOf <http://xmlns.com/foaf/0.1/mbox> | type_not_declared |

## Deprecated terms referenced (0)

None.

## Missed reuse (external term re-created locally) (3)

| original IRI | local copy | triples changed | expected |
|---|---|---|---|
| http://xmlns.com/foaf/0.1/homepage | http://www.w3.org/ns/adms#homepage | 1 | OR029 → http://xmlns.com/foaf/0.1/homepage |
| http://xmlns.com/foaf/0.1/Person | http://www.w3.org/ns/adms#Person | 5 | OR029 → http://xmlns.com/foaf/0.1/Person |
| http://xmlns.com/foaf/0.1/firstName | http://www.w3.org/ns/adms#firstName | 5 | OR029 → http://xmlns.com/foaf/0.1/firstName |

## Unchanged valid references (negatives) (4)

| IRI | roles |
|---|---|
| http://purl.org/dc/terms/mediator | property |
| http://xmlns.com/foaf/0.1/lastName | property |
| http://xmlns.com/foaf/0.1/maker | property |
| http://xmlns.com/foaf/0.1/name | property |
