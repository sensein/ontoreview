# Same-suggestion dataset: prov

A sample of at most 10 domains and 10 ranges from `data/domainrange/manifest/prov.md` (seed 42), on the same altered files. `scripts/04_consistency.py` asks each property 3 times (default), each run in a new process, and checks that the prompt and the suggested classes are the same every time.

## Properties asked for a domain (altered: `data/samedomainrange/altered/prov_domain.ttl`) (10)

| property | label | gold domain | gold shown in prompt |
|---|---|---|---|
| http://www.w3.org/ns/prov#hadActivity | hadActivity | Influence <http://www.w3.org/ns/prov#Influence> | yes |
| http://www.w3.org/ns/prov#hadMember | hadMember | Collection <http://www.w3.org/ns/prov#Collection> | yes |
| http://www.w3.org/ns/prov#qualifiedDerivation | qualifiedDerivation | Entity <http://www.w3.org/ns/prov#Entity> | yes |
| http://www.w3.org/ns/prov#qualifiedInvalidation | qualifiedInvalidation | Entity <http://www.w3.org/ns/prov#Entity> | yes |
| http://www.w3.org/ns/prov#qualifiedPrimarySource | qualifiedPrimarySource | Entity <http://www.w3.org/ns/prov#Entity> | yes |
| http://www.w3.org/ns/prov#specializationOf | specializationOf | Entity <http://www.w3.org/ns/prov#Entity> | yes |
| http://www.w3.org/ns/prov#used | used | Activity <http://www.w3.org/ns/prov#Activity> | yes |
| http://www.w3.org/ns/prov#value | value | Entity <http://www.w3.org/ns/prov#Entity> | yes |
| http://www.w3.org/ns/prov#wasAssociatedWith | wasAssociatedWith | Activity <http://www.w3.org/ns/prov#Activity> | yes |
| http://www.w3.org/ns/prov#wasStartedBy | wasStartedBy | Activity <http://www.w3.org/ns/prov#Activity> | yes |

## Properties asked for a range (altered: `data/samedomainrange/altered/prov_range.ttl`) (10)

| property | label | gold range | gold shown in prompt |
|---|---|---|---|
| http://www.w3.org/ns/prov#atLocation | atLocation | Location <http://www.w3.org/ns/prov#Location> | yes |
| http://www.w3.org/ns/prov#generated | generated | Entity <http://www.w3.org/ns/prov#Entity> | yes |
| http://www.w3.org/ns/prov#hadMember | hadMember | Entity <http://www.w3.org/ns/prov#Entity> | yes |
| http://www.w3.org/ns/prov#hadRole | hadRole | Role <http://www.w3.org/ns/prov#Role> | yes |
| http://www.w3.org/ns/prov#qualifiedCommunication | qualifiedCommunication | Communication <http://www.w3.org/ns/prov#Communication> | yes |
| http://www.w3.org/ns/prov#qualifiedEnd | qualifiedEnd | End <http://www.w3.org/ns/prov#End> | yes |
| http://www.w3.org/ns/prov#qualifiedStart | qualifiedStart | Start <http://www.w3.org/ns/prov#Start> | yes |
| http://www.w3.org/ns/prov#used | used | Entity <http://www.w3.org/ns/prov#Entity> | yes |
| http://www.w3.org/ns/prov#wasInformedBy | wasInformedBy | Activity <http://www.w3.org/ns/prov#Activity> | yes |
| http://www.w3.org/ns/prov#wasInvalidatedBy | wasInvalidatedBy | Activity <http://www.w3.org/ns/prov#Activity> | yes |
