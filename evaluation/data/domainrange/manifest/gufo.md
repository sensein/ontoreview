# Domain/range dataset: gufo

Original: `data/domainrange/original/gufo.ttl` · seed 42. Domains and ranges are held out in separate files, so the other one stays available as context. For a held-out property every `rdfs:{domain,range}` assertion is removed, anonymous class expressions included. The gold value is the named class (or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists at most 80 of the 50 eligible classes, ranked by relevance to the property (the same in every run). Rows marked **no** have a gold class that is not shown; OntoReview still accepts it if the model names its IRI unprompted, so these items are reported separately.

## Held-out domains (altered: `data/domainrange/altered/gufo_domain.ttl`) (30)

| property | label | kind | gold domain | domain assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://purl.org/nemo/gufo#broughtAbout | broughtAbout | object | Event <http://purl.org/nemo/gufo#Event> | http://purl.org/nemo/gufo#Event | yes |
| http://purl.org/nemo/gufo#concernsNonRigidType | concernsNonRigidType | object | TemporaryInstantiationSituation <http://purl.org/nemo/gufo#TemporaryInstantiationSituation> | http://purl.org/nemo/gufo#TemporaryInstantiationSituation | yes |
| http://purl.org/nemo/gufo#concernsReifiedQualityValue | concernsReifiedQualityValue | object | QualityValueAttributionSituation <http://purl.org/nemo/gufo#QualityValueAttributionSituation> | http://purl.org/nemo/gufo#QualityValueAttributionSituation | yes |
| http://purl.org/nemo/gufo#concernsRelatedEndurant | concernsRelatedEndurant | object | TemporaryRelationshipSituation <http://purl.org/nemo/gufo#TemporaryRelationshipSituation> | http://purl.org/nemo/gufo#TemporaryRelationshipSituation | yes |
| http://purl.org/nemo/gufo#concernsRelationshipType | concernsRelationshipType | object | TemporaryRelationshipSituation <http://purl.org/nemo/gufo#TemporaryRelationshipSituation> | http://purl.org/nemo/gufo#TemporaryRelationshipSituation | yes |
| http://purl.org/nemo/gufo#constitutes | constitutes | object | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#contributedToTrigger | contributedToTrigger | object | Situation <http://purl.org/nemo/gufo#Situation> | http://purl.org/nemo/gufo#Situation | yes |
| http://purl.org/nemo/gufo#externallyDependsOn | externallyDependsOn | object | ExtrinsicMode <http://purl.org/nemo/gufo#ExtrinsicMode> | http://purl.org/nemo/gufo#ExtrinsicMode | yes |
| http://purl.org/nemo/gufo#hasBeginPoint | hasBeginPoint | object | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#hasBeginPointInXSDDate | hasBeginPointInXSDDate | datatype | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#hasEndPoint | hasEndPoint | object | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#hasEndPointInXSDDateTimeStamp | hasEndPointInXSDDateTimeStamp | datatype | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#hasQualityValue | hasQualityValue | datatype | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#hasReifiedQualityValue | hasReifiedQualityValue | object | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#historicallyDependsOn | historicallyDependsOn | object | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#inheresIn | inheresIn | object | Aspect <http://purl.org/nemo/gufo#Aspect> | http://purl.org/nemo/gufo#Aspect | yes |
| http://purl.org/nemo/gufo#isComponentOf | isComponentOf | object | Object <http://purl.org/nemo/gufo#Object> | http://purl.org/nemo/gufo#Object | yes |
| http://purl.org/nemo/gufo#isEventProperPartOf | isEventProperPartOf | object | Event <http://purl.org/nemo/gufo#Event> | http://purl.org/nemo/gufo#Event | yes |
| http://purl.org/nemo/gufo#isObjectProperPartOf | isObjectProperPartOf | object | Object <http://purl.org/nemo/gufo#Object> | http://purl.org/nemo/gufo#Object | yes |
| http://purl.org/nemo/gufo#isSituationProperPartOf | isSituationProperPartOf | object | Situation <http://purl.org/nemo/gufo#Situation> | http://purl.org/nemo/gufo#Situation | yes |
| http://purl.org/nemo/gufo#isSubQuantityOf | isSubQuantityOf | object | Quantity <http://purl.org/nemo/gufo#Quantity> | http://purl.org/nemo/gufo#Quantity | yes |
| http://purl.org/nemo/gufo#manifestedIn | manifestedIn | object | Aspect <http://purl.org/nemo/gufo#Aspect> | http://purl.org/nemo/gufo#Aspect | yes |
| http://purl.org/nemo/gufo#mediates | mediates | object | Relator <http://purl.org/nemo/gufo#Relator> | http://purl.org/nemo/gufo#Relator | yes |
| http://purl.org/nemo/gufo#standsInQualifiedAttribution | standsInQualifiedAttribution | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#standsInQualifiedConstitution | standsInQualifiedConstitution | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#standsInQualifiedInstantiation | standsInQualifiedInstantiation | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#standsInQualifiedParthood | standsInQualifiedParthood | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#standsInQualifiedRelationship | standsInQualifiedRelationship | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#wasCreatedIn | wasCreatedIn | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#wasTerminatedIn | wasTerminatedIn | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |

## Held-out ranges (altered: `data/domainrange/altered/gufo_range.ttl`) (30)

| property | label | kind | gold range | range assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://purl.org/nemo/gufo#categorizes | categorizes | object | Type <http://purl.org/nemo/gufo#Type> | http://purl.org/nemo/gufo#Type | yes |
| http://purl.org/nemo/gufo#concernsNonRigidType | concernsNonRigidType | object | NonRigidType <http://purl.org/nemo/gufo#NonRigidType> | http://purl.org/nemo/gufo#NonRigidType | yes |
| http://purl.org/nemo/gufo#concernsQualityType | concernsQualityType | object | EndurantType <http://purl.org/nemo/gufo#EndurantType> | http://purl.org/nemo/gufo#EndurantType | yes |
| http://purl.org/nemo/gufo#concernsReifiedQualityValue | concernsReifiedQualityValue | object | QualityValue <http://purl.org/nemo/gufo#QualityValue> | http://purl.org/nemo/gufo#QualityValue | yes |
| http://purl.org/nemo/gufo#concernsRelatedEndurant | concernsRelatedEndurant | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#concernsRelationshipType | concernsRelationshipType | object | RelationshipType <http://purl.org/nemo/gufo#RelationshipType> | http://purl.org/nemo/gufo#RelationshipType | yes |
| http://purl.org/nemo/gufo#constitutes | constitutes | object | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#contributedToTrigger | contributedToTrigger | object | Event <http://purl.org/nemo/gufo#Event> | http://purl.org/nemo/gufo#Event | yes |
| http://purl.org/nemo/gufo#externallyDependsOn | externallyDependsOn | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#hasAssociatedQualityValueType | hasAssociatedQualityValueType | object | AbstractIndividualType <http://purl.org/nemo/gufo#AbstractIndividualType> | http://purl.org/nemo/gufo#AbstractIndividualType | yes |
| http://purl.org/nemo/gufo#hasEndPoint | hasEndPoint | object | Instant <http://www.w3.org/2006/time#Instant> | http://www.w3.org/2006/time#Instant | yes |
| http://purl.org/nemo/gufo#hasEndPointInXSDDate | hasEndPointInXSDDate | datatype | date <http://www.w3.org/2001/XMLSchema#date> | http://www.w3.org/2001/XMLSchema#date | yes |
| http://purl.org/nemo/gufo#historicallyDependsOn | historicallyDependsOn | object | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#inheresIn | inheresIn | object | ConcreteIndividual <http://purl.org/nemo/gufo#ConcreteIndividual> | http://purl.org/nemo/gufo#ConcreteIndividual | yes |
| http://purl.org/nemo/gufo#isAspectProperPartOf | isAspectProperPartOf | object | Aspect <http://purl.org/nemo/gufo#Aspect> | http://purl.org/nemo/gufo#Aspect | yes |
| http://purl.org/nemo/gufo#isComponentOf | isComponentOf | object | FunctionalComplex <http://purl.org/nemo/gufo#FunctionalComplex> | http://purl.org/nemo/gufo#FunctionalComplex | yes |
| http://purl.org/nemo/gufo#isDerivedFrom | isDerivedFrom | object | EndurantType <http://purl.org/nemo/gufo#EndurantType> | http://purl.org/nemo/gufo#EndurantType | yes |
| http://purl.org/nemo/gufo#isEventProperPartOf | isEventProperPartOf | object | Event <http://purl.org/nemo/gufo#Event> | http://purl.org/nemo/gufo#Event | yes |
| http://purl.org/nemo/gufo#isSituationProperPartOf | isSituationProperPartOf | object | Situation <http://purl.org/nemo/gufo#Situation> | http://purl.org/nemo/gufo#Situation | yes |
| http://purl.org/nemo/gufo#isSubCollectionOf | isSubCollectionOf | object | Collection <http://purl.org/nemo/gufo#Collection> | http://purl.org/nemo/gufo#Collection | yes |
| http://purl.org/nemo/gufo#isSubQuantityOf | isSubQuantityOf | object | Quantity <http://purl.org/nemo/gufo#Quantity> | http://purl.org/nemo/gufo#Quantity | yes |
| http://purl.org/nemo/gufo#manifestedIn | manifestedIn | object | Event <http://purl.org/nemo/gufo#Event> | http://purl.org/nemo/gufo#Event | yes |
| http://purl.org/nemo/gufo#mediates | mediates | object | Endurant <http://purl.org/nemo/gufo#Endurant> | http://purl.org/nemo/gufo#Endurant | yes |
| http://purl.org/nemo/gufo#participatedIn | participatedIn | object | Event <http://purl.org/nemo/gufo#Event> | http://purl.org/nemo/gufo#Event | yes |
| http://purl.org/nemo/gufo#standsIn | standsIn | object | Situation <http://purl.org/nemo/gufo#Situation> | http://purl.org/nemo/gufo#Situation | yes |
| http://purl.org/nemo/gufo#standsInQualifiedAttribution | standsInQualifiedAttribution | object | QualityValueAttributionSituation <http://purl.org/nemo/gufo#QualityValueAttributionSituation> | http://purl.org/nemo/gufo#QualityValueAttributionSituation | yes |
| http://purl.org/nemo/gufo#standsInQualifiedParthood | standsInQualifiedParthood | object | TemporaryParthoodSituation <http://purl.org/nemo/gufo#TemporaryParthoodSituation> | http://purl.org/nemo/gufo#TemporaryParthoodSituation | yes |
| http://purl.org/nemo/gufo#standsInQualifiedRelationship | standsInQualifiedRelationship | object | TemporaryRelationshipSituation <http://purl.org/nemo/gufo#TemporaryRelationshipSituation> | http://purl.org/nemo/gufo#TemporaryRelationshipSituation | yes |
| http://purl.org/nemo/gufo#wasCreatedIn | wasCreatedIn | object | Event <http://purl.org/nemo/gufo#Event> | http://purl.org/nemo/gufo#Event | yes |
| http://purl.org/nemo/gufo#wasTerminatedIn | wasTerminatedIn | object | Event <http://purl.org/nemo/gufo#Event> | http://purl.org/nemo/gufo#Event | yes |
