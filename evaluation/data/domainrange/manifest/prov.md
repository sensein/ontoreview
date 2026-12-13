# Domain/range dataset: prov

Original: `data/domainrange/original/prov.ttl` · seed 42. Domains and ranges are held out in separate files, so the other one stays available as context. For a held-out property every `rdfs:{domain,range}` assertion is removed, anonymous class expressions included. The gold value is the named class (or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists at most 80 of the 30 eligible classes, ranked by relevance to the property (the same in every run). Rows marked **no** have a gold class that is not shown; OntoReview still accepts it if the model names its IRI unprompted, so these items are reported separately.

## Held-out domains (altered: `data/domainrange/altered/prov_domain.ttl`) (30)

| property | label | kind | gold domain | domain assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://www.w3.org/ns/prov#activity | activity | object | ActivityInfluence <http://www.w3.org/ns/prov#ActivityInfluence> | http://www.w3.org/ns/prov#ActivityInfluence | yes |
| http://www.w3.org/ns/prov#agent | agent | object | AgentInfluence <http://www.w3.org/ns/prov#AgentInfluence> | http://www.w3.org/ns/prov#AgentInfluence | yes |
| http://www.w3.org/ns/prov#alternateOf | alternateOf | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#atTime | atTime | datatype | InstantaneousEvent <http://www.w3.org/ns/prov#InstantaneousEvent> | http://www.w3.org/ns/prov#InstantaneousEvent | yes |
| http://www.w3.org/ns/prov#entity | entity | object | EntityInfluence <http://www.w3.org/ns/prov#EntityInfluence> | http://www.w3.org/ns/prov#EntityInfluence | yes |
| http://www.w3.org/ns/prov#generated | generated | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#hadActivity | hadActivity | object | Influence <http://www.w3.org/ns/prov#Influence> | http://www.w3.org/ns/prov#Influence; (anonymous class expression) | yes |
| http://www.w3.org/ns/prov#hadMember | hadMember | object | Collection <http://www.w3.org/ns/prov#Collection> | http://www.w3.org/ns/prov#Collection | yes |
| http://www.w3.org/ns/prov#hadPlan | hadPlan | object | Association <http://www.w3.org/ns/prov#Association> | http://www.w3.org/ns/prov#Association | yes |
| http://www.w3.org/ns/prov#hadUsage | hadUsage | object | Derivation <http://www.w3.org/ns/prov#Derivation> | http://www.w3.org/ns/prov#Derivation | yes |
| http://www.w3.org/ns/prov#invalidated | invalidated | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#invalidatedAtTime | invalidatedAtTime | datatype | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#qualifiedCommunication | qualifiedCommunication | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#qualifiedDelegation | qualifiedDelegation | object | Agent <http://www.w3.org/ns/prov#Agent> | http://www.w3.org/ns/prov#Agent | yes |
| http://www.w3.org/ns/prov#qualifiedDerivation | qualifiedDerivation | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#qualifiedGeneration | qualifiedGeneration | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#qualifiedInvalidation | qualifiedInvalidation | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#qualifiedPrimarySource | qualifiedPrimarySource | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#qualifiedQuotation | qualifiedQuotation | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#qualifiedStart | qualifiedStart | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#qualifiedUsage | qualifiedUsage | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#specializationOf | specializationOf | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#startedAtTime | startedAtTime | datatype | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#used | used | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#value | value | datatype | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasAssociatedWith | wasAssociatedWith | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#wasAttributedTo | wasAttributedTo | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasInvalidatedBy | wasInvalidatedBy | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasQuotedFrom | wasQuotedFrom | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasStartedBy | wasStartedBy | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |

## Held-out ranges (altered: `data/domainrange/altered/prov_range.ttl`) (30)

| property | label | kind | gold range | range assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| http://www.w3.org/ns/prov#actedOnBehalfOf | actedOnBehalfOf | object | Agent <http://www.w3.org/ns/prov#Agent> | http://www.w3.org/ns/prov#Agent | yes |
| http://www.w3.org/ns/prov#activity | activity | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#agent | agent | object | Agent <http://www.w3.org/ns/prov#Agent> | http://www.w3.org/ns/prov#Agent | yes |
| http://www.w3.org/ns/prov#alternateOf | alternateOf | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#atLocation | atLocation | object | Location <http://www.w3.org/ns/prov#Location> | http://www.w3.org/ns/prov#Location | yes |
| http://www.w3.org/ns/prov#atTime | atTime | datatype | dateTime <http://www.w3.org/2001/XMLSchema#dateTime> | http://www.w3.org/2001/XMLSchema#dateTime | yes |
| http://www.w3.org/ns/prov#endedAtTime | endedAtTime | datatype | dateTime <http://www.w3.org/2001/XMLSchema#dateTime> | http://www.w3.org/2001/XMLSchema#dateTime | yes |
| http://www.w3.org/ns/prov#entity | entity | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#generated | generated | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#hadActivity | hadActivity | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#hadGeneration | hadGeneration | object | Generation <http://www.w3.org/ns/prov#Generation> | http://www.w3.org/ns/prov#Generation | yes |
| http://www.w3.org/ns/prov#hadMember | hadMember | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#hadPlan | hadPlan | object | Plan <http://www.w3.org/ns/prov#Plan> | http://www.w3.org/ns/prov#Plan | yes |
| http://www.w3.org/ns/prov#hadRole | hadRole | object | Role <http://www.w3.org/ns/prov#Role> | http://www.w3.org/ns/prov#Role | yes |
| http://www.w3.org/ns/prov#invalidated | invalidated | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#qualifiedCommunication | qualifiedCommunication | object | Communication <http://www.w3.org/ns/prov#Communication> | http://www.w3.org/ns/prov#Communication | yes |
| http://www.w3.org/ns/prov#qualifiedDelegation | qualifiedDelegation | object | Delegation <http://www.w3.org/ns/prov#Delegation> | http://www.w3.org/ns/prov#Delegation | yes |
| http://www.w3.org/ns/prov#qualifiedEnd | qualifiedEnd | object | End <http://www.w3.org/ns/prov#End> | http://www.w3.org/ns/prov#End | yes |
| http://www.w3.org/ns/prov#qualifiedStart | qualifiedStart | object | Start <http://www.w3.org/ns/prov#Start> | http://www.w3.org/ns/prov#Start | yes |
| http://www.w3.org/ns/prov#specializationOf | specializationOf | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#used | used | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasAssociatedWith | wasAssociatedWith | object | Agent <http://www.w3.org/ns/prov#Agent> | http://www.w3.org/ns/prov#Agent | yes |
| http://www.w3.org/ns/prov#wasDerivedFrom | wasDerivedFrom | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasEndedBy | wasEndedBy | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasGeneratedBy | wasGeneratedBy | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#wasInformedBy | wasInformedBy | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#wasInvalidatedBy | wasInvalidatedBy | object | Activity <http://www.w3.org/ns/prov#Activity> | http://www.w3.org/ns/prov#Activity | yes |
| http://www.w3.org/ns/prov#wasQuotedFrom | wasQuotedFrom | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasRevisionOf | wasRevisionOf | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
| http://www.w3.org/ns/prov#wasStartedBy | wasStartedBy | object | Entity <http://www.w3.org/ns/prov#Entity> | http://www.w3.org/ns/prov#Entity | yes |
