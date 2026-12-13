# Domain/range dataset: iao

Original: `data/domainrange/original/iao.owl` · seed 42. Domains and ranges are held out in separate files, so the other one stays available as context. For a held-out property every `rdfs:{domain,range}` assertion is removed, anonymous class expressions included. The gold value is the named class (or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists at most 80 of the 266 eligible classes, ranked by relevance to the property (the same in every run). Rows marked **no** have a gold class that is not shown; OntoReview still accepts it if the model names its IRI unprompted, so these items are reported separately.

## Held-out domains (altered: `data/domainrange/altered/iao_domain.ttl`) (12)

| property | label | kind | gold domain | domain assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://purl.obolibrary.org/obo/IAO_0000004 | has measurement value | datatype | scalar measurement datum <http://purl.obolibrary.org/obo/IAO_0000032> | http://purl.obolibrary.org/obo/IAO_0000032 | yes |
| http://purl.obolibrary.org/obo/IAO_0000136 | is about | object | information content entity <http://purl.obolibrary.org/obo/IAO_0000030> | http://purl.obolibrary.org/obo/IAO_0000030 | yes |
| http://purl.obolibrary.org/obo/IAO_0000219 | denotes | object | information content entity <http://purl.obolibrary.org/obo/IAO_0000030> | http://purl.obolibrary.org/obo/IAO_0000030 | yes |
| http://purl.obolibrary.org/obo/IAO_0000221 | is quality measurement of | object | measurement datum <http://purl.obolibrary.org/obo/IAO_0000109> | http://purl.obolibrary.org/obo/IAO_0000109 | yes |
| http://purl.obolibrary.org/obo/IAO_0000235 | denoted by | object | entity <http://purl.obolibrary.org/obo/BFO_0000001> | http://purl.obolibrary.org/obo/BFO_0000001 | yes |
| http://purl.obolibrary.org/obo/IAO_0000404 | has x coordinate value | datatype | cartesian spatial coordinate datum <http://purl.obolibrary.org/obo/IAO_0000400> | http://purl.obolibrary.org/obo/IAO_0000400 | yes |
| http://purl.obolibrary.org/obo/IAO_0000405 | has z coordinate value | datatype | cartesian spatial coordinate datum <http://purl.obolibrary.org/obo/IAO_0000400> | http://purl.obolibrary.org/obo/IAO_0000400 | yes |
| http://purl.obolibrary.org/obo/IAO_0000406 | has y coordinate value | datatype | cartesian spatial coordinate datum <http://purl.obolibrary.org/obo/IAO_0000400> | http://purl.obolibrary.org/obo/IAO_0000400 | yes |
| http://purl.obolibrary.org/obo/IAO_0000407 | has coordinate unit label | object | cartesian spatial coordinate datum <http://purl.obolibrary.org/obo/IAO_0000400> | http://purl.obolibrary.org/obo/IAO_0000400 | yes |
| http://purl.obolibrary.org/obo/IAO_0000413 | is duration of | object | time measurement datum <http://purl.obolibrary.org/obo/IAO_0000416> | http://purl.obolibrary.org/obo/IAO_0000416 | yes |
| http://purl.obolibrary.org/obo/IAO_0000581 | has time stamp | object | time stamped measurement datum <http://purl.obolibrary.org/obo/IAO_0000582> | http://purl.obolibrary.org/obo/IAO_0000582 | yes |
| http://purl.obolibrary.org/obo/IAO_0000583 | has measurement datum | object | time stamped measurement datum <http://purl.obolibrary.org/obo/IAO_0000582> | http://purl.obolibrary.org/obo/IAO_0000582 | yes |

## Held-out ranges (altered: `data/domainrange/altered/iao_range.ttl`) (8)

| property | label | kind | gold range | range assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://purl.obolibrary.org/obo/IAO_0000004 | has measurement value | datatype | double <http://www.w3.org/2001/XMLSchema#double> | http://www.w3.org/2001/XMLSchema#double | yes |
| http://purl.obolibrary.org/obo/IAO_0000039 | has measurement unit label | object | measurement unit label <http://purl.obolibrary.org/obo/IAO_0000003> | http://purl.obolibrary.org/obo/IAO_0000003 | yes |
| http://purl.obolibrary.org/obo/IAO_0000219 | denotes | object | entity <http://purl.obolibrary.org/obo/BFO_0000001> | http://purl.obolibrary.org/obo/BFO_0000001 | yes |
| http://purl.obolibrary.org/obo/IAO_0000221 | is quality measurement of | object | quality <http://purl.obolibrary.org/obo/BFO_0000019> | http://purl.obolibrary.org/obo/BFO_0000019 | yes |
| http://purl.obolibrary.org/obo/IAO_0000235 | denoted by | object | information content entity <http://purl.obolibrary.org/obo/IAO_0000030> | http://purl.obolibrary.org/obo/IAO_0000030 | **no** |
| http://purl.obolibrary.org/obo/IAO_0000407 | has coordinate unit label | object | length unit <http://purl.obolibrary.org/obo/UO_0000001> | http://purl.obolibrary.org/obo/UO_0000001 | yes |
| http://purl.obolibrary.org/obo/IAO_0000413 | is duration of | object | process <http://purl.obolibrary.org/obo/BFO_0000015> | http://purl.obolibrary.org/obo/BFO_0000015 | yes |
| http://purl.obolibrary.org/obo/IAO_0000581 | has time stamp | object | time measurement datum <http://purl.obolibrary.org/obo/IAO_0000416> | http://purl.obolibrary.org/obo/IAO_0000416 | yes |
