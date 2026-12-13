# IRI dataset: dcat

Original: `data/iri/original/dcat.ttl` · altered: `data/iri/altered/dcat.ttl` · seed 42. 50 external references, 45 valid in the original (offline, bundled registry). 10 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 2 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 35 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://xmlns.com/foaf/0.1/Document | http://xmlns.com/foaf/0.1/Docuemnt | 1 | unverified |
| http://purl.org/dc/terms/Location | http://purl.org/dc/terms/Loctaion | 2 | unverified |
| http://xmlns.com/foaf/0.1/workInfoHomepage | http://xmlns.com/foaf/0.1/workInfoHHomepage | 1 | unverified |
| http://purl.org/dc/terms/MediaType | http://purl.org/dc/terms/MedaiType | 3 | unverified |
| http://purl.org/dc/dcmitype/Service | http://purl.org/dc/dcmitype/Srevice | 1 | unverified |

## External class used as a property (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/2004/02/skos/core#Concept | http://www.w3.org/2004/02/skos/core#Concept | <http://www.w3.org/ns/dcat#Catalog> <http://www.w3.org/2004/02/skos/core#Concept> "injected" | type_not_declared |

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://purl.org/dc/terms/description | http://purl.org/dc/terms/description | <http://www.w3.org/ns/dcat#Catalog> rdfs:subClassOf <http://purl.org/dc/terms/description> | type_not_declared |

## Deprecated terms referenced (2)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/2006/vcard/ns#extended-address | http://www.w3.org/2006/vcard/ns#extended-address | <http://www.w3.org/ns/dcat#Catalog> <http://www.w3.org/2006/vcard/ns#extended-address> "injected" | deprecated |
| http://www.w3.org/2006/vcard/ns#Modem | http://www.w3.org/2006/vcard/ns#Modem | <http://www.w3.org/ns/dcat#Catalog> rdfs:subClassOf <http://www.w3.org/2006/vcard/ns#Modem> | deprecated |

## Missed reuse (external term re-created locally) (3)

| original IRI | local copy | triples changed | expected |
|---|---|---|---|
| http://www.w3.org/ns/prov#wasRevisionOf | http://www.w3.org/ns/dcat#wasRevisionOf | 1 | OR029 → http://www.w3.org/ns/prov#wasRevisionOf |
| http://purl.org/dc/terms/PeriodOfTime | http://www.w3.org/ns/dcat#PeriodOfTime | 2 | OR029 → http://purl.org/dc/terms/PeriodOfTime |
| http://xmlns.com/foaf/0.1/homepage | http://www.w3.org/ns/dcat#homepage | 13 | OR029 → http://xmlns.com/foaf/0.1/homepage |

## Unchanged valid references (negatives) (35)

| IRI | roles |
|---|---|
| http://purl.org/dc/terms/contributor | property |
| http://purl.org/dc/terms/created | property |
| http://purl.org/dc/terms/creator | property |
| http://purl.org/dc/terms/format | property |
| http://purl.org/dc/terms/hasPart | property |
| http://purl.org/dc/terms/hasVersion | property |
| http://purl.org/dc/terms/isPartOf | property |
| http://purl.org/dc/terms/license | property |
| http://purl.org/dc/terms/modified | property |
| http://purl.org/dc/terms/publisher | property |
| http://purl.org/dc/terms/relation | property |
| http://purl.org/dc/terms/subject | property |
| http://purl.org/dc/terms/title | property |
| http://purl.org/ontology/bibo/editor | property |
| http://purl.org/ontology/bibo/translator | property |
| http://purl.org/pav/hasCurrentVersion | property |
| http://purl.org/pav/hasVersion | property |
| http://purl.org/pav/previousVersion | property |
| http://purl.org/pav/version | property |
| http://purl.org/vocab/vann/preferredNamespacePrefix | property |
| http://purl.org/vocab/vann/preferredNamespaceUri | property |
| http://www.w3.org/2004/02/skos/core#altLabel | property |
| http://www.w3.org/2004/02/skos/core#changeNote | property |
| http://www.w3.org/2004/02/skos/core#definition | property |
| http://www.w3.org/2004/02/skos/core#editorialNote | property |
| http://www.w3.org/2004/02/skos/core#scopeNote | property |
| http://www.w3.org/2006/vcard/ns#Kind | class_or_datatype |
| http://www.w3.org/ns/adms#versionNotes | property |
| http://www.w3.org/ns/org#Organization | class |
| http://www.w3.org/ns/org#memberOf | property |
| http://xmlns.com/foaf/0.1/Person | class |
| http://xmlns.com/foaf/0.1/depiction | property |
| http://xmlns.com/foaf/0.1/name | property |
| http://xmlns.com/foaf/0.1/page | property |
| http://xmlns.com/foaf/0.1/primaryTopic | property |
