# Domain/range dataset: dcat

Original: `data/domainrange/original/dcat.ttl` · seed 42. Domains and ranges are held out in separate files, so the other one stays available as context. For a held-out property every `rdfs:{domain,range}` assertion is removed, anonymous class expressions included. The gold value is the named class (or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists at most 80 of the 9 eligible classes, ranked by relevance to the property (the same in every run). Rows marked **no** have a gold class that is not shown; OntoReview still accepts it if the model names its IRI unprompted, so these items are reported separately.

## Held-out domains (altered: `data/domainrange/altered/dcat_domain.ttl`) (17)

| property | label | kind | gold domain | domain assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://www.w3.org/ns/dcat#accessURL | access address | object | Distribution <http://www.w3.org/ns/dcat#Distribution> | http://www.w3.org/ns/dcat#Distribution | yes |
| http://www.w3.org/ns/dcat#byteSize | byte size | datatype | Distribution <http://www.w3.org/ns/dcat#Distribution> | http://www.w3.org/ns/dcat#Distribution | yes |
| http://www.w3.org/ns/dcat#catalog | catalog | object | Catalog <http://www.w3.org/ns/dcat#Catalog> | http://www.w3.org/ns/dcat#Catalog | yes |
| http://www.w3.org/ns/dcat#compressFormat | compression format | object | Distribution <http://www.w3.org/ns/dcat#Distribution> | http://www.w3.org/ns/dcat#Distribution | yes |
| http://www.w3.org/ns/dcat#dataset | dataset | object | Catalog <http://www.w3.org/ns/dcat#Catalog> | http://www.w3.org/ns/dcat#Catalog | yes |
| http://www.w3.org/ns/dcat#distribution | distribution | object | Dataset <http://www.w3.org/ns/dcat#Dataset> | http://www.w3.org/ns/dcat#Dataset | yes |
| http://www.w3.org/ns/dcat#downloadURL | download URL | object | Distribution <http://www.w3.org/ns/dcat#Distribution> | http://www.w3.org/ns/dcat#Distribution | yes |
| http://www.w3.org/ns/dcat#endpointDescription | description of service end-point | object | Data service <http://www.w3.org/ns/dcat#DataService> | http://www.w3.org/ns/dcat#DataService | yes |
| http://www.w3.org/ns/dcat#endpointURL | service end-point | object | Data service <http://www.w3.org/ns/dcat#DataService> | http://www.w3.org/ns/dcat#DataService | yes |
| http://www.w3.org/ns/dcat#mediaType | media type | object | Distribution <http://www.w3.org/ns/dcat#Distribution> | http://www.w3.org/ns/dcat#Distribution | yes |
| http://www.w3.org/ns/dcat#packageFormat | packaging format | object | Distribution <http://www.w3.org/ns/dcat#Distribution> | http://www.w3.org/ns/dcat#Distribution | yes |
| http://www.w3.org/ns/dcat#qualifiedRelation | qualified relation | object | Catalogued resource <http://www.w3.org/ns/dcat#Resource> | http://www.w3.org/ns/dcat#Resource | yes |
| http://www.w3.org/ns/dcat#record | record | object | Catalog <http://www.w3.org/ns/dcat#Catalog> | http://www.w3.org/ns/dcat#Catalog | yes |
| http://www.w3.org/ns/dcat#resource | resource | object | Catalog <http://www.w3.org/ns/dcat#Catalog> | http://www.w3.org/ns/dcat#Catalog | yes |
| http://www.w3.org/ns/dcat#servesDataset | serves dataset | object | Data service <http://www.w3.org/ns/dcat#DataService> | http://www.w3.org/ns/dcat#DataService | yes |
| http://www.w3.org/ns/dcat#service | service | object | Catalog <http://www.w3.org/ns/dcat#Catalog> | http://www.w3.org/ns/dcat#Catalog | yes |
| http://www.w3.org/ns/dcat#themeTaxonomy | theme taxonomy | object | Catalog <http://www.w3.org/ns/dcat#Catalog> | http://www.w3.org/ns/dcat#Catalog | yes |

## Held-out ranges (altered: `data/domainrange/altered/dcat_range.ttl`) (11)

| property | label | kind | gold range | range assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://www.w3.org/ns/dcat#accessService | data access service | object | Data service <http://www.w3.org/ns/dcat#DataService> | http://www.w3.org/ns/dcat#DataService | yes |
| http://www.w3.org/ns/dcat#catalog | catalog | object | Catalog <http://www.w3.org/ns/dcat#Catalog> | http://www.w3.org/ns/dcat#Catalog | yes |
| http://www.w3.org/ns/dcat#dataset | dataset | object | Dataset <http://www.w3.org/ns/dcat#Dataset> | http://www.w3.org/ns/dcat#Dataset | yes |
| http://www.w3.org/ns/dcat#distribution | distribution | object | Distribution <http://www.w3.org/ns/dcat#Distribution> | http://www.w3.org/ns/dcat#Distribution | yes |
| http://www.w3.org/ns/dcat#hadRole | hadRole | object | Role <http://www.w3.org/ns/dcat#Role> | http://www.w3.org/ns/dcat#Role | yes |
| http://www.w3.org/ns/dcat#qualifiedRelation | qualified relation | object | Relationship <http://www.w3.org/ns/dcat#Relationship> | http://www.w3.org/ns/dcat#Relationship | yes |
| http://www.w3.org/ns/dcat#record | record | object | Catalog Record <http://www.w3.org/ns/dcat#CatalogRecord> | http://www.w3.org/ns/dcat#CatalogRecord | yes |
| http://www.w3.org/ns/dcat#resource | resource | object | Catalogued resource <http://www.w3.org/ns/dcat#Resource> | http://www.w3.org/ns/dcat#Resource | yes |
| http://www.w3.org/ns/dcat#servesDataset | serves dataset | object | Dataset <http://www.w3.org/ns/dcat#Dataset> | http://www.w3.org/ns/dcat#Dataset | yes |
| http://www.w3.org/ns/dcat#service | service | object | Data service <http://www.w3.org/ns/dcat#DataService> | http://www.w3.org/ns/dcat#DataService | yes |
| http://www.w3.org/ns/dcat#spatialResolutionInMeters | spatialResolutionInMeters | datatype | decimal <http://www.w3.org/2001/XMLSchema#decimal> | http://www.w3.org/2001/XMLSchema#decimal | yes |
