# Domain/range dataset: org

Original: `data/domainrange/original/org.ttl` · seed 42. Domains and ranges are held out in separate files, so the other one stays available as context. For a held-out property every `rdfs:{domain,range}` assertion is removed, anonymous class expressions included. The gold value is the named class (or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists at most 80 of the 9 eligible classes, ranked by relevance to the property (the same in every run). Rows marked **no** have a gold class that is not shown; OntoReview still accepts it if the model names its IRI unprompted, so these items are reported separately.

## Held-out domains (altered: `data/domainrange/altered/org_domain.ttl`) (25)

| property | label | kind | gold domain | domain assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://www.w3.org/ns/org#changedBy | changed by | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#classification | classification | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#hasMember | has member | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#hasPost | post | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#hasPrimarySite | primary Site | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#hasRegisteredSite | registered Site | object | Formal Organization <http://www.w3.org/ns/org#FormalOrganization> | http://www.w3.org/ns/org#FormalOrganization | yes |
| http://www.w3.org/ns/org#hasSite | has site | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#hasSubOrganization | has SubOrganization | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#hasUnit | has Unit | object | Formal Organization <http://www.w3.org/ns/org#FormalOrganization> | http://www.w3.org/ns/org#FormalOrganization | yes |
| http://www.w3.org/ns/org#heldBy | held by | object | Post <http://www.w3.org/ns/org#Post> | http://www.w3.org/ns/org#Post | yes |
| http://www.w3.org/ns/org#identifier | identifier | datatype | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#linkedTo | linked to | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#member | member | object | Membership <http://www.w3.org/ns/org#Membership> | http://www.w3.org/ns/org#Membership | yes |
| http://www.w3.org/ns/org#memberDuring | member During | object | Membership <http://www.w3.org/ns/org#Membership> | http://www.w3.org/ns/org#Membership | yes |
| http://www.w3.org/ns/org#organization | organization | object | Membership <http://www.w3.org/ns/org#Membership> | http://www.w3.org/ns/org#Membership | yes |
| http://www.w3.org/ns/org#originalOrganization | original organization | object | Change Event <http://www.w3.org/ns/org#ChangeEvent> | http://www.w3.org/ns/org#ChangeEvent | yes |
| http://www.w3.org/ns/org#postIn | post in | object | Post <http://www.w3.org/ns/org#Post> | http://www.w3.org/ns/org#Post | yes |
| http://www.w3.org/ns/org#remuneration | remuneration | object | Role <http://www.w3.org/ns/org#Role> | http://www.w3.org/ns/org#Role | yes |
| http://www.w3.org/ns/org#resultedFrom | resulted from | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#resultingOrganization | resulted in | object | Change Event <http://www.w3.org/ns/org#ChangeEvent> | http://www.w3.org/ns/org#ChangeEvent | yes |
| http://www.w3.org/ns/org#siteAddress | site Address | object | Site <http://www.w3.org/ns/org#Site> | http://www.w3.org/ns/org#Site | yes |
| http://www.w3.org/ns/org#siteOf | site Of | object | Site <http://www.w3.org/ns/org#Site> | http://www.w3.org/ns/org#Site | yes |
| http://www.w3.org/ns/org#subOrganizationOf | subOrganization of | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#transitiveSubOrganizationOf | transitive sub-organization | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#unitOf | unit Of | object | OrganizationalUnit <http://www.w3.org/ns/org#OrganizationalUnit> | http://www.w3.org/ns/org#OrganizationalUnit | yes |

## Held-out ranges (altered: `data/domainrange/altered/org_range.ttl`) (24)

| property | label | kind | gold range | range assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://www.w3.org/ns/org#basedAt | based At | object | Site <http://www.w3.org/ns/org#Site> | http://www.w3.org/ns/org#Site | yes |
| http://www.w3.org/ns/org#changedBy | changed by | object | Change Event <http://www.w3.org/ns/org#ChangeEvent> | http://www.w3.org/ns/org#ChangeEvent | yes |
| http://www.w3.org/ns/org#hasMembership | membership | object | Membership <http://www.w3.org/ns/org#Membership> | http://www.w3.org/ns/org#Membership | yes |
| http://www.w3.org/ns/org#hasPost | post | object | Post <http://www.w3.org/ns/org#Post> | http://www.w3.org/ns/org#Post | yes |
| http://www.w3.org/ns/org#hasPrimarySite | primary Site | object | Site <http://www.w3.org/ns/org#Site> | http://www.w3.org/ns/org#Site | yes |
| http://www.w3.org/ns/org#hasRegisteredSite | registered Site | object | Site <http://www.w3.org/ns/org#Site> | http://www.w3.org/ns/org#Site | yes |
| http://www.w3.org/ns/org#hasSite | has site | object | Site <http://www.w3.org/ns/org#Site> | http://www.w3.org/ns/org#Site | yes |
| http://www.w3.org/ns/org#hasSubOrganization | has SubOrganization | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#hasUnit | has Unit | object | OrganizationalUnit <http://www.w3.org/ns/org#OrganizationalUnit> | http://www.w3.org/ns/org#OrganizationalUnit | yes |
| http://www.w3.org/ns/org#headOf | head of | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#holds | holds | object | Post <http://www.w3.org/ns/org#Post> | http://www.w3.org/ns/org#Post | yes |
| http://www.w3.org/ns/org#linkedTo | linked to | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#location | location | datatype | string <http://www.w3.org/2001/XMLSchema#string> | http://www.w3.org/2001/XMLSchema#string | yes |
| http://www.w3.org/ns/org#memberOf | member of | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#organization | organization | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#originalOrganization | original organization | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#postIn | post in | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#resultedFrom | resulted from | object | Change Event <http://www.w3.org/ns/org#ChangeEvent> | http://www.w3.org/ns/org#ChangeEvent | yes |
| http://www.w3.org/ns/org#resultingOrganization | resulted in | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#role | role | object | Role <http://www.w3.org/ns/org#Role> | http://www.w3.org/ns/org#Role | yes |
| http://www.w3.org/ns/org#siteOf | site Of | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#subOrganizationOf | subOrganization of | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#transitiveSubOrganizationOf | transitive sub-organization | object | Organization <http://www.w3.org/ns/org#Organization> | http://www.w3.org/ns/org#Organization | yes |
| http://www.w3.org/ns/org#unitOf | unit Of | object | Formal Organization <http://www.w3.org/ns/org#FormalOrganization> | http://www.w3.org/ns/org#FormalOrganization | yes |
