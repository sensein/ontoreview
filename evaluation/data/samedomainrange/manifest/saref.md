# Same-suggestion dataset: saref

A sample of at most 10 domains and 10 ranges from `data/domainrange/manifest/saref.md` (seed 42), on the same altered files. `scripts/04_consistency.py` asks each property 3 times (default), each run in a new process, and checks that the prompt and the suggested classes are the same every time.

## Properties asked for a domain (altered: `data/samedomainrange/altered/saref_domain.ttl`) (10)

| property | label | gold domain | gold shown in prompt |
|---|---|---|---|
| https://saref.etsi.org/core/hasFunctionOfInterest | has function of interest | Device <https://saref.etsi.org/core/Device> | yes |
| https://saref.etsi.org/core/hasResult | has result | Procedure Execution <https://saref.etsi.org/core/ProcedureExecution> | yes |
| https://saref.etsi.org/core/hasStateOfInterest | has state of interest | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | yes |
| https://saref.etsi.org/core/isAccomplishedBy | is accomplished by | Task <https://saref.etsi.org/core/Task> | yes |
| https://saref.etsi.org/core/isCommandOfInterestOf | is command of interest of | Command Of Interest <https://saref.etsi.org/core/CommandOfInterest> | yes |
| https://saref.etsi.org/core/isFunctionOf | is function of | Function <https://saref.etsi.org/core/Function> | yes |
| https://saref.etsi.org/core/isStateOfInterestOf | is state of interest of | State of Interest <https://saref.etsi.org/core/StateOfInterest> | yes |
| https://saref.etsi.org/core/offers | offers | Device <https://saref.etsi.org/core/Device> | yes |
| https://saref.etsi.org/core/profileHasPrice | has price | Profile <https://saref.etsi.org/core/Profile> | yes |
| https://saref.etsi.org/core/whenPropertyValue | when property value | Profile <https://saref.etsi.org/core/Profile> | yes |

## Properties asked for a range (altered: `data/samedomainrange/altered/saref_range.ttl`) (10)

| property | label | gold range | gold shown in prompt |
|---|---|---|---|
| https://saref.etsi.org/core/hasFunctionKind | has function kind | Function <https://saref.etsi.org/core/Function> | yes |
| https://saref.etsi.org/core/hasFunctionOfInterest | has function of interest | Function of Interest <https://saref.etsi.org/core/FunctionOfInterest> | yes |
| https://saref.etsi.org/core/hasProperty | has property | Property <https://saref.etsi.org/core/Property> | yes |
| https://saref.etsi.org/core/hasPropertyKind | has property kind | Property <https://saref.etsi.org/core/Property> | yes |
| https://saref.etsi.org/core/hasPropertyOfInterest | has property of interest | Property of Interest <https://saref.etsi.org/core/PropertyOfInterest> | yes |
| https://saref.etsi.org/core/hasStateKind | has state kind | State <https://saref.etsi.org/core/State> | yes |
| https://saref.etsi.org/core/isCommandOfInterestOf | is command of interest of | Function of Interest <https://saref.etsi.org/core/FunctionOfInterest> | yes |
| https://saref.etsi.org/core/isFunctionOfInterestOf | is function of interest of | Device <https://saref.etsi.org/core/Device> | yes |
| https://saref.etsi.org/core/isPropertyOfInterestOf | is property of interest of | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | yes |
| https://saref.etsi.org/core/madeExecution | made execution | Procedure Execution <https://saref.etsi.org/core/ProcedureExecution> | yes |
