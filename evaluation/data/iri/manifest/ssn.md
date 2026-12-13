# IRI dataset: ssn

Original: `data/iri/original/ssn.ttl` · altered: `data/iri/altered/ssn.ttl` · seed 42. 47 external references, 46 valid in the original (offline, bundled registry). 10 of the valid references were altered (misspelled, used in the wrong role, or re-created locally) and 0 deprecated references were added; each defect involves a different reference, so no reference carries more than one. The other 36 valid references were left unchanged and serve as negatives (expected: still `valid`).

## Misspelled external IRIs (typo) (5)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/ns/sosa/Platform | http://www.w3.org/ns/sosa/Paltform | 5 | unverified |
| http://purl.org/dc/terms/created | http://purl.org/dc/terms/creaetd | 2 | unverified |
| http://www.w3.org/ns/sosa/hosts | http://www.w3.org/ns/sosa/hoss | 3 | unverified |
| http://www.w3.org/ns/sosa/isHostedBy | http://www.w3.org/ns/sosa/isHosteddBy | 2 | unverified |
| http://purl.org/vocab/vann/preferredNamespaceUri | http://purl.org/vocab/vann/preferredNamespacUeri | 2 | unverified |

## External class used as a property (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/ns/sosa/Actuator | http://www.w3.org/ns/sosa/Actuator | <http://www.w3.org/ns/ssn/Deployment> <http://www.w3.org/ns/sosa/Actuator> "injected" | type_not_declared |

## External property used as a class (1)

| original IRI | altered IRI / injected | triples changed / added triple | expected |
|---|---|---|---|
| http://www.w3.org/ns/sosa/hasSample | http://www.w3.org/ns/sosa/hasSample | <http://www.w3.org/ns/ssn/Deployment> rdfs:subClassOf <http://www.w3.org/ns/sosa/hasSample> | type_not_declared |

## Deprecated terms referenced (0)

None.

## Missed reuse (external term re-created locally) (3)

| original IRI | local copy | triples changed | expected |
|---|---|---|---|
| http://www.w3.org/ns/sosa/usedProcedure | http://www.w3.org/ns/ssn/usedProcedure | 7 | OR029 → http://www.w3.org/ns/sosa/usedProcedure |
| http://www.w3.org/ns/sosa/FeatureOfInterest | http://www.w3.org/ns/ssn/FeatureOfInterest | 10 | OR029 → http://www.w3.org/ns/sosa/FeatureOfInterest |
| http://www.w3.org/ns/sosa/ObservableProperty | http://www.w3.org/ns/ssn/ObservableProperty | 8 | OR029 → http://www.w3.org/ns/sosa/ObservableProperty |

## Unchanged valid references (negatives) (36)

| IRI | roles |
|---|---|
| http://purl.org/dc/terms/creator | property |
| http://purl.org/dc/terms/description | property |
| http://purl.org/dc/terms/license | property |
| http://purl.org/dc/terms/rights | property |
| http://purl.org/dc/terms/title | property |
| http://purl.org/vocab/vann/preferredNamespacePrefix | property |
| http://www.w3.org/2004/02/skos/core#definition | property |
| http://www.w3.org/2004/02/skos/core#example | property |
| http://www.w3.org/ns/sosa/ActuatableProperty | class, class_or_datatype |
| http://www.w3.org/ns/sosa/Actuation | class, class_or_datatype |
| http://www.w3.org/ns/sosa/Observation | class, class_or_datatype |
| http://www.w3.org/ns/sosa/Procedure | class, class_or_datatype |
| http://www.w3.org/ns/sosa/Result | class, class_or_datatype |
| http://www.w3.org/ns/sosa/Sample | class, class_or_datatype |
| http://www.w3.org/ns/sosa/Sampler | class, class_or_datatype |
| http://www.w3.org/ns/sosa/Sampling | class, class_or_datatype |
| http://www.w3.org/ns/sosa/Sensor | class, class_or_datatype |
| http://www.w3.org/ns/sosa/actsOnProperty | property |
| http://www.w3.org/ns/sosa/hasFeatureOfInterest | property |
| http://www.w3.org/ns/sosa/hasResult | property |
| http://www.w3.org/ns/sosa/isActedOnBy | property |
| http://www.w3.org/ns/sosa/isObservedBy | property |
| http://www.w3.org/ns/sosa/isResultOf | property |
| http://www.w3.org/ns/sosa/isSampleOf | property |
| http://www.w3.org/ns/sosa/madeActuation | property |
| http://www.w3.org/ns/sosa/madeByActuator | property |
| http://www.w3.org/ns/sosa/madeBySampler | property |
| http://www.w3.org/ns/sosa/madeBySensor | property |
| http://www.w3.org/ns/sosa/madeObservation | property |
| http://www.w3.org/ns/sosa/madeSampling | property |
| http://www.w3.org/ns/sosa/observedProperty | property |
| http://www.w3.org/ns/sosa/observes | property |
| http://www.w3.org/ns/sosa/phenomenonTime | property |
| http://www.w3.org/ns/sosa/resultTime | property |
| http://xmlns.com/foaf/0.1/Agent | class |
| http://xmlns.com/foaf/0.1/name | property |
