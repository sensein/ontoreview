# Same-suggestion dataset: gufo

A sample of at most 10 domains and 10 ranges from `data/domainrange/manifest/gufo.md` (seed 42), on the same altered files. `scripts/04_consistency.py` asks each property 3 times (default), each run in a new process, and checks that the prompt and the suggested classes are the same every time.

## Properties asked for a domain (altered: `data/samedomainrange/altered/gufo_domain.ttl`) (10)

| property | label | gold domain | gold shown in prompt |
|---|---|---|---|
| http://purl.org/nemo/gufo#broughtAbout | broughtAbout | Event <http://purl.org/nemo/gufo#Event> | yes |
| http://purl.org/nemo/gufo#concernsRelatedEndurant | concernsRelatedEndurant | TemporaryRelationshipSituation <http://purl.org/nemo/gufo#TemporaryRelationshipSituation> | yes |
| http://purl.org/nemo/gufo#concernsRelationshipType | concernsRelationshipType | TemporaryRelationshipSituation <http://purl.org/nemo/gufo#TemporaryRelationshipSituation> | yes |
| http://purl.org/nemo/gufo#hasEndPoint | hasEndPoint | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | yes |
| http://purl.org/nemo/gufo#hasQualityValue | hasQualityValue | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | yes |
| http://purl.org/nemo/gufo#isEventProperPartOf | isEventProperPartOf | Event <http://purl.org/nemo/gufo#Event> | yes |
| http://purl.org/nemo/gufo#isSituationProperPartOf | isSituationProperPartOf | Situation <http://purl.org/nemo/gufo#Situation> | yes |
| http://purl.org/nemo/gufo#isSubQuantityOf | isSubQuantityOf | Quantity <http://purl.org/nemo/gufo#Quantity> | yes |
| http://purl.org/nemo/gufo#mediates | mediates | Relator <http://purl.org/nemo/gufo#Relator> | yes |
| http://purl.org/nemo/gufo#wasTerminatedIn | wasTerminatedIn | Endurant <http://purl.org/nemo/gufo#Endurant> | yes |

## Properties asked for a range (altered: `data/samedomainrange/altered/gufo_range.ttl`) (10)

| property | label | gold range | gold shown in prompt |
|---|---|---|---|
| http://purl.org/nemo/gufo#concernsNonRigidType | concernsNonRigidType | NonRigidType <http://purl.org/nemo/gufo#NonRigidType> | yes |
| http://purl.org/nemo/gufo#constitutes | constitutes | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | yes |
| http://purl.org/nemo/gufo#inheresIn | inheresIn | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | yes |
| http://purl.org/nemo/gufo#isDerivedFrom | isDerivedFrom | EndurantType <http://purl.org/nemo/gufo#EndurantType> | yes |
| http://purl.org/nemo/gufo#isEventProperPartOf | isEventProperPartOf | Event <http://purl.org/nemo/gufo#Event> | yes |
| http://purl.org/nemo/gufo#manifestedIn | manifestedIn | Event <http://purl.org/nemo/gufo#Event> | yes |
| http://purl.org/nemo/gufo#standsIn | standsIn | Situation <http://purl.org/nemo/gufo#Situation> | yes |
| http://purl.org/nemo/gufo#standsInQualifiedRelationship | standsInQualifiedRelationship | TemporaryRelationshipSituation <http://purl.org/nemo/gufo#TemporaryRelationshipSituation> | yes |
| http://purl.org/nemo/gufo#wasCreatedIn | wasCreatedIn | Event <http://purl.org/nemo/gufo#Event> | yes |
| http://purl.org/nemo/gufo#wasTerminatedIn | wasTerminatedIn | Event <http://purl.org/nemo/gufo#Event> | yes |
