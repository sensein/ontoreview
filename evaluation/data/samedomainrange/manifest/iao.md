# Same-suggestion dataset: iao

A sample of at most 10 domains and 10 ranges from `data/domainrange/manifest/iao.md` (seed 42), on the same altered files. `scripts/04_consistency.py` asks each property 3 times (default), each run in a new process, and checks that the prompt and the suggested classes are the same every time.

## Properties asked for a domain (altered: `data/samedomainrange/altered/iao_domain.ttl`) (10)

| property | label | gold domain | gold shown in prompt |
|---|---|---|---|
| http://purl.obolibrary.org/obo/IAO_0000004 | has measurement value | scalar measurement datum <http://purl.obolibrary.org/obo/IAO_0000032> | yes |
| http://purl.obolibrary.org/obo/IAO_0000219 | denotes | information content entity <http://purl.obolibrary.org/obo/IAO_0000030> | yes |
| http://purl.obolibrary.org/obo/IAO_0000221 | is quality measurement of | measurement datum <http://purl.obolibrary.org/obo/IAO_0000109> | yes |
| http://purl.obolibrary.org/obo/IAO_0000235 | denoted by | entity <http://purl.obolibrary.org/obo/BFO_0000001> | yes |
| http://purl.obolibrary.org/obo/IAO_0000404 | has x coordinate value | cartesian spatial coordinate datum <http://purl.obolibrary.org/obo/IAO_0000400> | yes |
| http://purl.obolibrary.org/obo/IAO_0000405 | has z coordinate value | cartesian spatial coordinate datum <http://purl.obolibrary.org/obo/IAO_0000400> | yes |
| http://purl.obolibrary.org/obo/IAO_0000406 | has y coordinate value | cartesian spatial coordinate datum <http://purl.obolibrary.org/obo/IAO_0000400> | yes |
| http://purl.obolibrary.org/obo/IAO_0000407 | has coordinate unit label | cartesian spatial coordinate datum <http://purl.obolibrary.org/obo/IAO_0000400> | yes |
| http://purl.obolibrary.org/obo/IAO_0000581 | has time stamp | time stamped measurement datum <http://purl.obolibrary.org/obo/IAO_0000582> | yes |
| http://purl.obolibrary.org/obo/IAO_0000583 | has measurement datum | time stamped measurement datum <http://purl.obolibrary.org/obo/IAO_0000582> | yes |

## Properties asked for a range (altered: `data/samedomainrange/altered/iao_range.ttl`) (8)

| property | label | gold range | gold shown in prompt |
|---|---|---|---|
| http://purl.obolibrary.org/obo/IAO_0000004 | has measurement value | double <http://www.w3.org/2001/XMLSchema#double> | yes |
| http://purl.obolibrary.org/obo/IAO_0000039 | has measurement unit label | measurement unit label <http://purl.obolibrary.org/obo/IAO_0000003> | yes |
| http://purl.obolibrary.org/obo/IAO_0000219 | denotes | entity <http://purl.obolibrary.org/obo/BFO_0000001> | yes |
| http://purl.obolibrary.org/obo/IAO_0000221 | is quality measurement of | quality <http://purl.obolibrary.org/obo/BFO_0000019> | yes |
| http://purl.obolibrary.org/obo/IAO_0000235 | denoted by | information content entity <http://purl.obolibrary.org/obo/IAO_0000030> | **no** |
| http://purl.obolibrary.org/obo/IAO_0000407 | has coordinate unit label | length unit <http://purl.obolibrary.org/obo/UO_0000001> | yes |
| http://purl.obolibrary.org/obo/IAO_0000413 | is duration of | process <http://purl.obolibrary.org/obo/BFO_0000015> | yes |
| http://purl.obolibrary.org/obo/IAO_0000581 | has time stamp | time measurement datum <http://purl.obolibrary.org/obo/IAO_0000416> | yes |
