# IRI dataset: org

Original: `data/iri/original/org.ttl` · altered: `data/iri/altered/org.ttl` · seed 42. 19 external references, 19 valid in the original (offline, bundled registry). 10 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 2 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 9 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/license | http://purl.org/dc/terms/licnese | 1 | unverified |
| http://purl.org/dc/terms/created | http://purl.org/dc/terms/creeated | 1 | unverified |
| http://purl.org/dc/terms/title | http://purl.org/dc/terms/titlle | 4 | unverified |
| http://purl.org/dc/terms/contributor | http://purl.org/dc/terms/contribuotr | 9 | unverified |
| http://purl.org/dc/terms/modified | http://purl.org/dc/terms/mdified | 10 | unverified |

## External class used as a property (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/ns/prov#Activity | http://www.w3.org/ns/prov#Activity | <http://www.w3.org/ns/org#ChangeEvent> <http://www.w3.org/ns/prov#Activity> "injected" | type_not_declared |

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/2004/02/skos/core#notation | http://www.w3.org/2004/02/skos/core#notation | <http://www.w3.org/ns/org#ChangeEvent> rdfs:subClassOf <http://www.w3.org/2004/02/skos/core#notation> | type_not_declared |

## Deprecated terms referenced (2)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/goodrelations/v1#LocationOfSalesOrServiceProvisioning | http://purl.org/goodrelations/v1#LocationOfSalesOrServiceProvisioning | <http://www.w3.org/ns/org#ChangeEvent> rdfs:subClassOf <http://purl.org/goodrelations/v1#LocationOfSalesOrServiceProvisioning> | deprecated |
| http://purl.org/goodrelations/v1#N-Ary-Relations | http://purl.org/goodrelations/v1#N-Ary-Relations | <http://www.w3.org/ns/org#ChangeEvent> rdfs:subClassOf <http://purl.org/goodrelations/v1#N-Ary-Relations> | deprecated |

## Missed reuse (external term re-created locally) (3)

| original IRI | local copy | triples changed | expected |
|---|---|---|---|
| http://xmlns.com/foaf/0.1/mbox | http://www.w3.org/ns/org#mbox | 8 | OR029 → http://xmlns.com/foaf/0.1/mbox |
| http://xmlns.com/foaf/0.1/homepage | http://www.w3.org/ns/org#homepage | 1 | OR029 → http://xmlns.com/foaf/0.1/homepage |
| http://www.w3.org/ns/prov#wasGeneratedBy | http://www.w3.org/ns/org#wasGeneratedBy | 1 | OR029 → http://www.w3.org/ns/prov#wasGeneratedBy |

## Unchanged valid references (negatives) (9)

| IRI | roles |
|---|---|
| http://purl.org/goodrelations/v1#BusinessEntity | class |
| http://www.w3.org/2004/02/skos/core#Concept | class, class_or_datatype |
| http://www.w3.org/2004/02/skos/core#prefLabel | property |
| http://www.w3.org/ns/prov#used | property |
| http://xmlns.com/foaf/0.1/Agent | class, class_or_datatype |
| http://xmlns.com/foaf/0.1/Organization | class |
| http://xmlns.com/foaf/0.1/Person | class_or_datatype |
| http://xmlns.com/foaf/0.1/member | property |
| http://xmlns.com/foaf/0.1/name | property |
