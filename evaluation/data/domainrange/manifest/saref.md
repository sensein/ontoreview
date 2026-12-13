# Domain/range dataset: saref

Original: `data/domainrange/original/saref.ttl` · seed 42. Domains and ranges are held out in separate files, so the other one stays available as context. For a held-out property every `rdfs:{domain,range}` assertion is removed, anonymous class expressions included. The gold value is the named class (or one of the 8 XSD types for datatype ranges). OntoReview's prompt lists at most 80 of the 98 eligible classes, ranked by relevance to the property (the same in every run). Rows marked **no** have a gold class that is not shown; OntoReview still accepts it if the model names its IRI unprompted, so these items are reported separately.

## Held-out domains (altered: `data/domainrange/altered/saref_domain.ttl`) (30)

| property | label | kind | gold domain | domain assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| https://saref.etsi.org/core/hasCommandKind | has command kind | object | Command Of Interest <https://saref.etsi.org/core/CommandOfInterest> | https://saref.etsi.org/core/CommandOfInterest | yes |
| https://saref.etsi.org/core/hasCommandOfInterest | has command of interest | object | Function of Interest <https://saref.etsi.org/core/FunctionOfInterest> | https://saref.etsi.org/core/FunctionOfInterest | yes |
| https://saref.etsi.org/core/hasFeatureKind | has feature kind | object | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | https://saref.etsi.org/core/FeatureOfInterest | yes |
| https://saref.etsi.org/core/hasFunctionKind | has function kind | object | Function of Interest <https://saref.etsi.org/core/FunctionOfInterest> | https://saref.etsi.org/core/FunctionOfInterest | yes |
| https://saref.etsi.org/core/hasFunctionOfInterest | has function of interest | object | Device <https://saref.etsi.org/core/Device> | https://saref.etsi.org/core/Device | yes |
| https://saref.etsi.org/core/hasMandatoryCommand | has mandatory command | object | Function <https://saref.etsi.org/core/Function> | https://saref.etsi.org/core/Function | yes |
| https://saref.etsi.org/core/hasOperation | has operation | object | Service <https://saref.etsi.org/core/Service> | https://saref.etsi.org/core/Service | yes |
| https://saref.etsi.org/core/hasPropertyKind | has property kind | object | Property of Interest <https://saref.etsi.org/core/PropertyOfInterest> | https://saref.etsi.org/core/PropertyOfInterest | yes |
| https://saref.etsi.org/core/hasPropertyOfInterest | has property of interest | object | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | https://saref.etsi.org/core/FeatureOfInterest | yes |
| https://saref.etsi.org/core/hasResult | has result | object | Procedure Execution <https://saref.etsi.org/core/ProcedureExecution> | https://saref.etsi.org/core/ProcedureExecution | yes |
| https://saref.etsi.org/core/hasStateOfInterest | has state of interest | object | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | https://saref.etsi.org/core/FeatureOfInterest | yes |
| https://saref.etsi.org/core/isAccomplishedBy | is accomplished by | object | Task <https://saref.etsi.org/core/Task> | https://saref.etsi.org/core/Task | yes |
| https://saref.etsi.org/core/isCommandOf | is command of | object | Command <https://saref.etsi.org/core/Command> | https://saref.etsi.org/core/Command | yes |
| https://saref.etsi.org/core/isCommandOfInterestOf | is command of interest of | object | Command Of Interest <https://saref.etsi.org/core/CommandOfInterest> | https://saref.etsi.org/core/CommandOfInterest | yes |
| https://saref.etsi.org/core/isExecutionOf | is execution of | object | Procedure Execution <https://saref.etsi.org/core/ProcedureExecution> | https://saref.etsi.org/core/ProcedureExecution | yes |
| https://saref.etsi.org/core/isFunctionOf | is function of | object | Function <https://saref.etsi.org/core/Function> | https://saref.etsi.org/core/Function | yes |
| https://saref.etsi.org/core/isFunctionOfInterestOf | is function of interest of | object | Function of Interest <https://saref.etsi.org/core/FunctionOfInterest> | https://saref.etsi.org/core/FunctionOfInterest | yes |
| https://saref.etsi.org/core/isOfferedBy | is offered by | object | Service <https://saref.etsi.org/core/Service> | https://saref.etsi.org/core/Service | yes |
| https://saref.etsi.org/core/isProfileOf | is profile of | object | Profile <https://saref.etsi.org/core/Profile> | https://saref.etsi.org/core/Profile | yes |
| https://saref.etsi.org/core/isPropertyOf | is property of | object | Property <https://saref.etsi.org/core/Property> | https://saref.etsi.org/core/Property | yes |
| https://saref.etsi.org/core/isPropertyOfInterestOf | is property of interest of | object | Property of Interest <https://saref.etsi.org/core/PropertyOfInterest> | https://saref.etsi.org/core/PropertyOfInterest | yes |
| https://saref.etsi.org/core/isStateOf | is state of | object | State <https://saref.etsi.org/core/State> | https://saref.etsi.org/core/State | yes |
| https://saref.etsi.org/core/isStateOfInterestOf | is state of interest of | object | State of Interest <https://saref.etsi.org/core/StateOfInterest> | https://saref.etsi.org/core/StateOfInterest | yes |
| https://saref.etsi.org/core/isValueOfProperty | is value of property | object | Property Value <https://saref.etsi.org/core/PropertyValue> | https://saref.etsi.org/core/PropertyValue | yes |
| https://saref.etsi.org/core/madeBy | made by | object | Procedure Execution <https://saref.etsi.org/core/ProcedureExecution> | https://saref.etsi.org/core/ProcedureExecution | yes |
| https://saref.etsi.org/core/madeExecution | made execution | object | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | https://saref.etsi.org/core/FeatureOfInterest | yes |
| https://saref.etsi.org/core/offers | offers | object | Device <https://saref.etsi.org/core/Device> | https://saref.etsi.org/core/Device | yes |
| https://saref.etsi.org/core/profileHasPrice | has price | object | Profile <https://saref.etsi.org/core/Profile> | https://saref.etsi.org/core/Profile | yes |
| https://saref.etsi.org/core/whenPropertyValue | when property value | object | Profile <https://saref.etsi.org/core/Profile> | https://saref.etsi.org/core/Profile | yes |
| https://saref.etsi.org/core/whenState | when state | object | Profile <https://saref.etsi.org/core/Profile> | https://saref.etsi.org/core/Profile | yes |

## Held-out ranges (altered: `data/domainrange/altered/saref_range.ttl`) (30)

| property | label | kind | gold range | range assertions removed | gold shown in prompt |
|---|---|---|---|---|---|
| https://saref.etsi.org/core/accomplishes | accomplishes | object | Task <https://saref.etsi.org/core/Task> | https://saref.etsi.org/core/Task | yes |
| https://saref.etsi.org/core/hasCommand | has command | object | Command <https://saref.etsi.org/core/Command> | https://saref.etsi.org/core/Command | yes |
| https://saref.etsi.org/core/hasCommandKind | has command kind | object | Command <https://saref.etsi.org/core/Command> | https://saref.etsi.org/core/Command | yes |
| https://saref.etsi.org/core/hasCommandOfInterest | has command of interest | object | Command Of Interest <https://saref.etsi.org/core/CommandOfInterest> | https://saref.etsi.org/core/CommandOfInterest | yes |
| https://saref.etsi.org/core/hasDeviceKind | has device kind | object | Feature kinds <https://saref.etsi.org/core/FeatureKind> | https://saref.etsi.org/core/FeatureKind | yes |
| https://saref.etsi.org/core/hasFeatureKind | has feature kind | object | Feature kinds <https://saref.etsi.org/core/FeatureKind> | https://saref.etsi.org/core/FeatureKind | yes |
| https://saref.etsi.org/core/hasFunction | has function | object | Function <https://saref.etsi.org/core/Function> | https://saref.etsi.org/core/Function | yes |
| https://saref.etsi.org/core/hasFunctionKind | has function kind | object | Function <https://saref.etsi.org/core/Function> | https://saref.etsi.org/core/Function | yes |
| https://saref.etsi.org/core/hasFunctionOfInterest | has function of interest | object | Function of Interest <https://saref.etsi.org/core/FunctionOfInterest> | https://saref.etsi.org/core/FunctionOfInterest | yes |
| https://saref.etsi.org/core/hasOperation | has operation | object | Operation <https://saref.etsi.org/core/Operation> | https://saref.etsi.org/core/Operation | yes |
| https://saref.etsi.org/core/hasPhenomenonTime | has phenomenon time | object | TemporalEntity <http://www.w3.org/2006/time#TemporalEntity> | http://www.w3.org/2006/time#TemporalEntity | **no** |
| https://saref.etsi.org/core/hasProperty | has property | object | Property <https://saref.etsi.org/core/Property> | https://saref.etsi.org/core/Property | yes |
| https://saref.etsi.org/core/hasPropertyKind | has property kind | object | Property <https://saref.etsi.org/core/Property> | https://saref.etsi.org/core/Property | yes |
| https://saref.etsi.org/core/hasPropertyOfInterest | has property of interest | object | Property of Interest <https://saref.etsi.org/core/PropertyOfInterest> | https://saref.etsi.org/core/PropertyOfInterest | yes |
| https://saref.etsi.org/core/hasPropertyValue | has property value | object | Property Value <https://saref.etsi.org/core/PropertyValue> | https://saref.etsi.org/core/PropertyValue | yes |
| https://saref.etsi.org/core/hasResultTime | has result time | datatype | dateTime <http://www.w3.org/2001/XMLSchema#dateTime> | http://www.w3.org/2001/XMLSchema#dateTime | yes |
| https://saref.etsi.org/core/hasState | has state | object | State <https://saref.etsi.org/core/State> | https://saref.etsi.org/core/State | yes |
| https://saref.etsi.org/core/hasStateKind | has state kind | object | State <https://saref.etsi.org/core/State> | https://saref.etsi.org/core/State | yes |
| https://saref.etsi.org/core/hasStateOfInterest | has state of interest | object | State of Interest <https://saref.etsi.org/core/StateOfInterest> | https://saref.etsi.org/core/StateOfInterest | yes |
| https://saref.etsi.org/core/hasTimestamp | has timestamp | datatype | dateTime <http://www.w3.org/2001/XMLSchema#dateTime> | http://www.w3.org/2001/XMLSchema#dateTime | yes |
| https://saref.etsi.org/core/isCommandOfInterestOf | is command of interest of | object | Function of Interest <https://saref.etsi.org/core/FunctionOfInterest> | https://saref.etsi.org/core/FunctionOfInterest | yes |
| https://saref.etsi.org/core/isFunctionOfInterestOf | is function of interest of | object | Device <https://saref.etsi.org/core/Device> | https://saref.etsi.org/core/Device | yes |
| https://saref.etsi.org/core/isOfferedBy | is offered by | object | Device <https://saref.etsi.org/core/Device> | https://saref.etsi.org/core/Device | yes |
| https://saref.etsi.org/core/isPropertyOfInterestOf | is property of interest of | object | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | https://saref.etsi.org/core/FeatureOfInterest | yes |
| https://saref.etsi.org/core/isStateOfInterestOf | is state of interest of | object | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | https://saref.etsi.org/core/FeatureOfInterest | yes |
| https://saref.etsi.org/core/madeBy | made by | object | Feature of interest <https://saref.etsi.org/core/FeatureOfInterest> | https://saref.etsi.org/core/FeatureOfInterest | yes |
| https://saref.etsi.org/core/madeExecution | made execution | object | Procedure Execution <https://saref.etsi.org/core/ProcedureExecution> | https://saref.etsi.org/core/ProcedureExecution | yes |
| https://saref.etsi.org/core/offers | offers | object | Service <https://saref.etsi.org/core/Service> | https://saref.etsi.org/core/Service | yes |
| https://saref.etsi.org/core/profileHasPrice | has price | object | Property Value <https://saref.etsi.org/core/PropertyValue> | https://saref.etsi.org/core/PropertyValue | yes |
| https://saref.etsi.org/core/whenState | when state | object | State <https://saref.etsi.org/core/State> | https://saref.etsi.org/core/State | yes |
