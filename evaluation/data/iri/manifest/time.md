# IRI dataset: time

Original: `data/iri/original/time.ttl` · altered: `data/iri/altered/time.ttl` · seed 42. 14 external references, 14 valid in the original (offline, bundled registry). 6 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 0 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 8 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/2004/02/skos/core#changeNote | http://www.w3.org/2004/02/skos/core#cangeNote | 7 | unverified |
| http://purl.org/dc/terms/rights | http://purl.org/dc/terms/rigts | 1 | unverified |
| http://purl.org/dc/terms/contributor | http://purl.org/dc/terms/contribuor | 2 | unverified |
| http://www.w3.org/2004/02/skos/core#note | http://www.w3.org/2004/02/skos/core#noet | 32 | unverified |
| http://purl.org/dc/terms/modified | http://purl.org/dc/terms/moified | 1 | unverified |

## External class used as a property (0)

None.

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/2004/02/skos/core#prefLabel | http://www.w3.org/2004/02/skos/core#prefLabel | <http://www.w3.org/2006/time#DateTimeDescription> rdfs:subClassOf <http://www.w3.org/2004/02/skos/core#prefLabel> | type_not_declared |

## Deprecated terms referenced (0)

None.

## Missed reuse (external term re-created locally) (0)

None.

## Unchanged valid references (negatives) (8)

| IRI | roles |
|---|---|
| http://purl.org/dc/terms/created | property |
| http://purl.org/dc/terms/creator | property |
| http://purl.org/dc/terms/isVersionOf | property |
| http://purl.org/dc/terms/license | property |
| http://www.w3.org/2004/02/skos/core#definition | property |
| http://www.w3.org/2004/02/skos/core#editorialNote | property |
| http://www.w3.org/2004/02/skos/core#historyNote | property |
| http://www.w3.org/2004/02/skos/core#scopeNote | property |
