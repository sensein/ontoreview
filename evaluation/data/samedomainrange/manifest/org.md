# Same-suggestion dataset: org

A sample of at most 10 domains and 10 ranges from `data/domainrange/manifest/org.md` (seed 42), on the same altered files. `scripts/04_consistency.py` asks each property 3 times (default), each run in a new process, and checks that the prompt and the suggested classes are the same every time.

## Properties asked for a domain (altered: `data/samedomainrange/altered/org_domain.ttl`) (10)

| property | label | gold domain | gold shown in prompt |
|---|---|---|---|
| http://www.w3.org/ns/org#changedBy | changed by | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#classification | classification | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#hasMember | has member | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#hasSite | has site | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#hasSubOrganization | has SubOrganization | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#linkedTo | linked to | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#organization | organization | Membership <http://www.w3.org/ns/org#Membership> | yes |
| http://www.w3.org/ns/org#postIn | post in | Post <http://www.w3.org/ns/org#Post> | yes |
| http://www.w3.org/ns/org#subOrganizationOf | subOrganization of | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#unitOf | unit Of | OrganizationalUnit <http://www.w3.org/ns/org#OrganizationalUnit> | yes |

## Properties asked for a range (altered: `data/samedomainrange/altered/org_range.ttl`) (10)

| property | label | gold range | gold shown in prompt |
|---|---|---|---|
| http://www.w3.org/ns/org#basedAt | based At | Site <http://www.w3.org/ns/org#Site> | yes |
| http://www.w3.org/ns/org#hasMembership | membership | Membership <http://www.w3.org/ns/org#Membership> | yes |
| http://www.w3.org/ns/org#hasPrimarySite | primary Site | Site <http://www.w3.org/ns/org#Site> | yes |
| http://www.w3.org/ns/org#hasRegisteredSite | registered Site | Site <http://www.w3.org/ns/org#Site> | yes |
| http://www.w3.org/ns/org#hasSubOrganization | has SubOrganization | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#hasUnit | has Unit | OrganizationalUnit <http://www.w3.org/ns/org#OrganizationalUnit> | yes |
| http://www.w3.org/ns/org#headOf | head of | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#resultedFrom | resulted from | Change Event <http://www.w3.org/ns/org#ChangeEvent> | yes |
| http://www.w3.org/ns/org#subOrganizationOf | subOrganization of | Organization <http://www.w3.org/ns/org#Organization> | yes |
| http://www.w3.org/ns/org#transitiveSubOrganizationOf | transitive sub-organization | Organization <http://www.w3.org/ns/org#Organization> | yes |
