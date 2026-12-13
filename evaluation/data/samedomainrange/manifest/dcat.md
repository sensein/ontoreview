# Same-suggestion dataset: dcat

A sample of at most 10 domains and 10 ranges from `data/domainrange/manifest/dcat.md` (seed 42), on the same altered files. `scripts/04_consistency.py` asks each property 3 times (default), each run in a new process, and checks that the prompt and the suggested classes are the same every time.

## Properties asked for a domain (altered: `data/samedomainrange/altered/dcat_domain.ttl`) (10)

| property | label | gold domain | gold shown in prompt |
|---|---|---|---|
| http://www.w3.org/ns/dcat#accessURL | access address | Distribution <http://www.w3.org/ns/dcat#Distribution> | yes |
| http://www.w3.org/ns/dcat#catalog | catalog | Catalog <http://www.w3.org/ns/dcat#Catalog> | yes |
| http://www.w3.org/ns/dcat#dataset | dataset | Catalog <http://www.w3.org/ns/dcat#Catalog> | yes |
| http://www.w3.org/ns/dcat#distribution | distribution | Dataset <http://www.w3.org/ns/dcat#Dataset> | yes |
| http://www.w3.org/ns/dcat#downloadURL | download URL | Distribution <http://www.w3.org/ns/dcat#Distribution> | yes |
| http://www.w3.org/ns/dcat#endpointDescription | description of service end-point | Data service <http://www.w3.org/ns/dcat#DataService> | yes |
| http://www.w3.org/ns/dcat#mediaType | media type | Distribution <http://www.w3.org/ns/dcat#Distribution> | yes |
| http://www.w3.org/ns/dcat#packageFormat | packaging format | Distribution <http://www.w3.org/ns/dcat#Distribution> | yes |
| http://www.w3.org/ns/dcat#resource | resource | Catalog <http://www.w3.org/ns/dcat#Catalog> | yes |
| http://www.w3.org/ns/dcat#service | service | Catalog <http://www.w3.org/ns/dcat#Catalog> | yes |

## Properties asked for a range (altered: `data/samedomainrange/altered/dcat_range.ttl`) (10)

| property | label | gold range | gold shown in prompt |
|---|---|---|---|
| http://www.w3.org/ns/dcat#accessService | data access service | Data service <http://www.w3.org/ns/dcat#DataService> | yes |
| http://www.w3.org/ns/dcat#catalog | catalog | Catalog <http://www.w3.org/ns/dcat#Catalog> | yes |
| http://www.w3.org/ns/dcat#dataset | dataset | Dataset <http://www.w3.org/ns/dcat#Dataset> | yes |
| http://www.w3.org/ns/dcat#distribution | distribution | Distribution <http://www.w3.org/ns/dcat#Distribution> | yes |
| http://www.w3.org/ns/dcat#hadRole | hadRole | Role <http://www.w3.org/ns/dcat#Role> | yes |
| http://www.w3.org/ns/dcat#qualifiedRelation | qualified relation | Relationship <http://www.w3.org/ns/dcat#Relationship> | yes |
| http://www.w3.org/ns/dcat#record | record | Catalog Record <http://www.w3.org/ns/dcat#CatalogRecord> | yes |
| http://www.w3.org/ns/dcat#resource | resource | Catalogued resource <http://www.w3.org/ns/dcat#Resource> | yes |
| http://www.w3.org/ns/dcat#servesDataset | serves dataset | Dataset <http://www.w3.org/ns/dcat#Dataset> | yes |
| http://www.w3.org/ns/dcat#spatialResolutionInMeters | spatialResolutionInMeters | decimal <http://www.w3.org/2001/XMLSchema#decimal> | yes |
