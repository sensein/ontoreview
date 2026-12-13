# IRI evaluation details (online)

## adms

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | https://schema.org/affiliatiion | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/licene | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/iReplacedBy | unverified | yes | unverified |
| typo | http://www.w3.org/2004/02/skos/core#Cnocept | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/isssued | unverified | yes | unverified |
| property_as_class | http://xmlns.com/foaf/0.1/mbox | type_not_declared | yes | type_not_declared |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|
| http://www.w3.org/ns/adms#homepage | http://xmlns.com/foaf/0.1/homepage | yes | 1 | http://xmlns.com/foaf/0.1/homepage; https://openminds.om-i.org/props/homepage |
| http://www.w3.org/ns/adms#Person | http://xmlns.com/foaf/0.1/Person | yes | 1 | http://xmlns.com/foaf/0.1/Person; http://dbpedia.org/ontology/Person; http://id.loc.gov/ontologies/bibframe/Person |
| http://www.w3.org/ns/adms#firstName | http://xmlns.com/foaf/0.1/firstName | yes | 1 | http://xmlns.com/foaf/0.1/firstName; http://rdfs.org/sioc/ns#first_name; http://purl.obolibrary.org/obo/SLSO_0001079 |

Other OR029 findings (not injected, review manually):
- http://www.w3.org/ns/adms#Asset → http://www.w3.org/ns/odrl/2/Asset
- http://www.w3.org/ns/adms#Identifier → http://dbpedia.org/ontology/Identifier; http://edamontology.org/data_0842; http://id.loc.gov/ontologies/bibframe/Identifier
- http://www.w3.org/ns/adms#identifier → http://purl.org/dc/elements/1.1/identifier; http://purl.org/dc/terms/identifier; http://id.loc.gov/ontologies/bibframe/identifiedBy
- http://www.w3.org/ns/adms#last → http://www.w3.org/ns/dcat#last
- http://www.w3.org/ns/adms#prev → http://www.w3.org/ns/dcat#prev
- http://www.w3.org/ns/adms#sample → http://semanticscience.org/resource/SIO_001050; http://www.cidoc-crm.org/extensions/crmsci/S13_Sample; https://w3id.org/biolink/vocab/ResponseTargetEnum#sample
- http://www.w3.org/ns/adms#status → http://xmlns.com/foaf/0.1/status; http://dbpedia.org/ontology/status; http://id.loc.gov/ontologies/bibframe/status
- http://www.w3.org/ns/adms#translation → http://id.loc.gov/ontologies/bibframe/translation

## dcat

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | http://xmlns.com/foaf/0.1/Docuemnt | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/Loctaion | unverified | yes | unverified |
| typo | http://xmlns.com/foaf/0.1/workInfoHHomepage | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/MedaiType | unverified | yes | unverified |
| typo | http://purl.org/dc/dcmitype/Srevice | unverified | yes | unverified |
| class_as_property | http://www.w3.org/2004/02/skos/core#Concept | type_not_declared | yes | type_not_declared |
| property_as_class | http://purl.org/dc/terms/description | type_not_declared | yes | type_not_declared |
| deprecated | http://www.w3.org/2006/vcard/ns#extended-address | deprecated | yes | deprecated |
| deprecated | http://www.w3.org/2006/vcard/ns#Modem | deprecated | yes | deprecated |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|
| http://www.w3.org/ns/dcat#wasRevisionOf | http://www.w3.org/ns/prov#wasRevisionOf | yes | 1 | http://www.w3.org/ns/prov#wasRevisionOf |
| http://www.w3.org/ns/dcat#PeriodOfTime | http://purl.org/dc/terms/PeriodOfTime | yes | 1 | http://purl.org/dc/terms/PeriodOfTime |
| http://www.w3.org/ns/dcat#homepage | http://xmlns.com/foaf/0.1/homepage | yes | 1 | http://xmlns.com/foaf/0.1/homepage; https://openminds.om-i.org/props/homepage |

Other OR029 findings (not injected, review manually):
- http://www.w3.org/ns/dcat#Catalog → http://semanticscience.org/resource/SIO_001241; http://id.nlm.nih.gov/mesh/D019494; http://purl.obolibrary.org/obo/NCIT_C71899
- http://www.w3.org/ns/dcat#DataService → http://purl.obolibrary.org/obo/OBI_0001530
- http://www.w3.org/ns/dcat#Dataset → http://purl.org/dc/dcmitype/Dataset; http://id.loc.gov/ontologies/bibframe/Dataset; http://semanticscience.org/resource/SIO_000089
- http://www.w3.org/ns/dcat#DatasetSeries → http://purl.obolibrary.org/obo/T4FS_0000072
- http://www.w3.org/ns/dcat#Distribution → http://id.loc.gov/ontologies/bibframe/Distribution; http://purl.allotrope.org/ontologies/result#AFR_0000733; http://purl.obolibrary.org/obo/NCIT_C123937
- http://www.w3.org/ns/dcat#Relationship → http://dbpedia.org/ontology/Relationship; http://id.loc.gov/ontologies/bibframe/Relationship; https://w3id.org/dpv/pd/owl#Relationship
- http://www.w3.org/ns/dcat#Resource → http://uri.neuinfo.org/nif/nifstd/nlx_res_20090101; http://www.cognitiveatlas.org/ontology/cogat.owl#CAO_01581; http://opendata.inrae.fr/PO2/Ontology/TransformON/c_qDXTjU
- http://www.w3.org/ns/dcat#Role → http://id.loc.gov/ontologies/bibframe/Role; http://purl.obolibrary.org/obo/BFO_0000023; http://purl.org/nemo/gufo#Role
- http://www.w3.org/ns/dcat#accessService → http://purl.obolibrary.org/obo/OBI_0001551
- http://www.w3.org/ns/dcat#bbox → http://purl.obolibrary.org/obo/SO_0000620
- http://www.w3.org/ns/dcat#catalog → https://schema.org/catalog; http://schema.org/catalog
- http://www.w3.org/ns/dcat#contactPoint → https://schema.org/contactPoint
- http://www.w3.org/ns/dcat#dataset → http://purl.org/linked-data/cube#dataSet; https://schema.org/dataset; http://purl.obolibrary.org/obo/EUPATH_0001010
- http://www.w3.org/ns/dcat#distribution → https://schema.org/distribution; http://schema.org/distribution
- http://www.w3.org/ns/dcat#downloadURL → https://w3id.org/biolink/vocab/download_url; https://schema.org/downloadUrl
- http://www.w3.org/ns/dcat#endDate → http://dbpedia.org/ontology/endDate; http://www.loc.gov/premis/rdf/v3/endDate; https://openminds.om-i.org/props/endDate
- http://www.w3.org/ns/dcat#hadRole → http://www.w3.org/ns/prov#hadRole
- http://www.w3.org/ns/dcat#hasVersion → http://www.loc.gov/premis/rdf/v3/version; https://openminds.om-i.org/props/hasVersion; http://purl.obolibrary.org/obo/SLSO_0001174
- http://www.w3.org/ns/dcat#inSeries → http://id.loc.gov/ontologies/bibframe/hasSeries
- http://www.w3.org/ns/dcat#keyword → https://openminds.om-i.org/props/keyword; http://purl.obolibrary.org/obo/SLSO_0001060
- http://www.w3.org/ns/dcat#landingPage → http://www.europeana.eu/schemas/edm/landingPage
- http://www.w3.org/ns/dcat#last → http://www.w3.org/ns/adms#last
- http://www.w3.org/ns/dcat#mediaType → http://dbpedia.org/ontology/mediaType; http://edamontology.org/media_type; http://id.loc.gov/ontologies/bibframe/media
- http://www.w3.org/ns/dcat#prev → http://www.w3.org/ns/adms#prev
- http://www.w3.org/ns/dcat#previousVersion → http://rdfs.org/sioc/ns#previous_version
- http://www.w3.org/ns/dcat#record → http://semanticscience.org/resource/SIO_000088; https://w3id.org/dpv/owl#Record; https://www.ica.org/standards/RiC/ontology#Record
- http://www.w3.org/ns/dcat#resource → http://dbpedia.org/ontology/victim; https://w3id.org/evorao/resource
- http://www.w3.org/ns/dcat#service → http://dbpedia.org/ontology/service; https://openminds.om-i.org/props/service
- http://www.w3.org/ns/dcat#startDate → http://dbpedia.org/ontology/startDate; http://www.loc.gov/premis/rdf/v3/startDate; https://openminds.om-i.org/props/startDate
- http://www.w3.org/ns/dcat#theme → http://xmlns.com/foaf/0.1/theme
- http://www.w3.org/ns/dcat#version → http://dbpedia.org/ontology/version; http://id.loc.gov/ontologies/bibframe/version; http://www.loc.gov/premis/rdf/v3/version

## locn

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | http://purl.org/dc/terms/meiator | unverified | yes | unverified |
| typo | http://purl.org/vocab/vann/preferredNamespacceUri | unverified | yes | unverified |
| typo | http://purl.org/vocab/vann/preferredNamespacePrefxi | unverified | yes | unverified |
| typo | http://www.w3.org/ns/dcat#mediayTpe | unverified | yes | unverified |
| typo | http://purl.org/vocab/vann/exapmle | unverified | yes | unverified |
| property_as_class | http://purl.org/dc/terms/hasFormat | type_not_declared | yes | type_not_declared |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|
| http://www.w3.org/ns/locn#Location | http://purl.org/dc/terms/Location | yes | 1 | http://purl.org/dc/terms/Location; http://purl.org/goodrelations/v1#Location; http://www.w3.org/2006/vcard/ns#Location |
| http://www.w3.org/ns/locn#maker | http://xmlns.com/foaf/0.1/maker | yes | 1 | http://xmlns.com/foaf/0.1/maker; http://dbpedia.org/ontology/creator |
| http://www.w3.org/ns/locn#depiction | http://xmlns.com/foaf/0.1/depiction | yes | 1 | http://xmlns.com/foaf/0.1/depiction |

Other OR029 findings (not injected, review manually):
- http://www.w3.org/ns/locn#Address → http://semanticscience.org/resource/SIO_000172; http://www.w3.org/2006/vcard/ns#Address; http://id.nlm.nih.gov/mesh/D019484
- http://www.w3.org/ns/locn#Geometry → http://www.opengis.net/ont/geosparql#Geometry; http://snomed.info/id/246227003
- http://www.w3.org/ns/locn#address → http://dbpedia.org/ontology/address; http://www.w3.org/2006/vcard/ns#adr; https://openminds.om-i.org/props/address
- http://www.w3.org/ns/locn#geometry → http://www.opengis.net/ont/geosparql#Geometry
- http://www.w3.org/ns/locn#location → http://dbpedia.org/ontology/location; http://www.w3.org/2003/01/geo/wgs84_pos#location; https://openminds.om-i.org/props/location
- http://www.w3.org/ns/locn#postCode → http://dbpedia.org/ontology/postalCode; http://dbpedia.org/ontology/zipCode

## org

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | http://purl.org/dc/terms/licnese | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/creeated | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/titlle | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/contribuotr | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/mdified | unverified | yes | unverified |
| class_as_property | http://www.w3.org/ns/prov#Activity | type_not_declared | yes | type_not_declared |
| property_as_class | http://www.w3.org/2004/02/skos/core#notation | type_not_declared | yes | type_not_declared |
| deprecated | http://purl.org/goodrelations/v1#LocationOfSalesOrServiceProvisioning | deprecated | yes | deprecated |
| deprecated | http://purl.org/goodrelations/v1#N-Ary-Relations | deprecated | yes | deprecated |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|
| http://www.w3.org/ns/org#mbox | http://xmlns.com/foaf/0.1/mbox | yes | 1 | http://xmlns.com/foaf/0.1/mbox |
| http://www.w3.org/ns/org#homepage | http://xmlns.com/foaf/0.1/homepage | yes | 1 | http://xmlns.com/foaf/0.1/homepage; https://openminds.om-i.org/props/homepage |
| http://www.w3.org/ns/org#wasGeneratedBy | http://www.w3.org/ns/prov#wasGeneratedBy | yes | 2 | http://www.cidoc-crm.org/extensions/crmsci/O17i_was_generated_by; http://www.w3.org/ns/prov#wasGeneratedBy |

Other OR029 findings (not injected, review manually):
- http://www.w3.org/ns/org#FormalOrganization → http://purl.allotrope.org/ontologies/material#AFM_0001086
- http://www.w3.org/ns/org#Membership → https://openminds.om-i.org/types/Membership; http://purl.allotrope.org/ontologies/quality#AFQ_0000231; http://purl.obolibrary.org/obo/NCIT_C165653
- http://www.w3.org/ns/org#Organization → http://id.loc.gov/ontologies/bibframe/Organization; http://purl.obolibrary.org/obo/OBI_0000245; http://qudt.org/schema/qudt/Organization
- http://www.w3.org/ns/org#OrganizationalUnit → http://purl.allotrope.org/ontologies/material#AFM_0001087; http://purl.obolibrary.org/obo/NCIT_C41167
- http://www.w3.org/ns/org#Post → http://rdfs.org/sioc/ns#Post; http://purl.allotrope.org/ontologies/role#AFRL_0000403; http://purl.obolibrary.org/obo/GAZ_22222636
- http://www.w3.org/ns/org#Role → http://www.w3.org/ns/dcat#Role; http://id.loc.gov/ontologies/bibframe/Role; http://purl.obolibrary.org/obo/BFO_0000023
- http://www.w3.org/ns/org#Site → http://purl.obolibrary.org/obo/BFO_0000029; http://rdfs.org/sioc/ns#Site; http://semanticscience.org/resource/SIO_000019
- http://www.w3.org/ns/org#classification → http://dbpedia.org/ontology/classification; http://id.loc.gov/ontologies/bibframe/classification; https://www.ica.org/standards/RiC/ontology#classification
- http://www.w3.org/ns/org#hasMember → http://iflastandards.info/ns/lrm/lrmoo/R10i_has_member; http://purl.obolibrary.org/obo/RO_0002351; http://purl.obolibrary.org/obo/STATO_0000115
- http://www.w3.org/ns/org#hasMembership → http://dbpedia.org/ontology/membership; https://openminds.om-i.org/props/membership
- http://www.w3.org/ns/org#hasPost → http://www.w3.org/ns/dcat#record
- http://www.w3.org/ns/org#hasUnit → http://qudt.org/schema/qudt/hasUnit; http://semanticscience.org/resource/SIO_000221; http://www.cidoc-crm.org/cidoc-crm/P91_has_unit
- http://www.w3.org/ns/org#heldBy → http://id.loc.gov/ontologies/bibframe/heldBy
- http://www.w3.org/ns/org#identifier → http://purl.org/dc/elements/1.1/identifier; http://purl.org/dc/terms/identifier; http://id.loc.gov/ontologies/bibframe/identifiedBy
- http://www.w3.org/ns/org#linkedTo → http://dbpedia.org/ontology/linkedTo
- http://www.w3.org/ns/org#location → http://dbpedia.org/ontology/location; http://www.w3.org/2003/01/geo/wgs84_pos#location; http://www.w3.org/ns/locn#location
- http://www.w3.org/ns/org#member → http://xmlns.com/foaf/0.1/member; http://dbpedia.org/ontology/member; https://openminds.om-i.org/props/member
- http://www.w3.org/ns/org#memberOf → http://purl.obolibrary.org/obo/RO_0002350; http://rdfs.org/sioc/ns#member_of; https://openminds.om-i.org/props/memberOf
- http://www.w3.org/ns/org#organization → http://www.w3.org/2006/vcard/ns#org; https://openminds.om-i.org/props/organization
- http://www.w3.org/ns/org#purpose → http://dbpedia.org/ontology/purpose; http://www.loc.gov/premis/rdf/v3/purpose
- http://www.w3.org/ns/org#resultedFrom → http://www.cidoc-crm.org/cidoc-crm/P123i_resulted_from
- http://www.w3.org/ns/org#resultingOrganization → http://www.cidoc-crm.org/cidoc-crm/P123_resulted_in
- http://www.w3.org/ns/org#role → http://dbpedia.org/ontology/role; http://id.loc.gov/ontologies/bibframe/role; http://www.w3.org/2006/vcard/ns#role

## saref

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | http://purl.org/dc/terms/descritpion | unverified | yes | unverified |
| typo | http://www.w3.org/2004/02/skos/core#exampel | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/modfiied | unverified | yes | unverified |
| typo | http://www.w3.org/2004/02/skos/core#ntoe | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/creatro | unverified | yes | unverified |
| property_as_class | http://purl.org/dc/terms/publisher | type_not_declared | yes | type_not_declared |
| deprecated | http://www.w3.org/2006/time#inXSDDateTime | deprecated | yes | deprecated |
| deprecated | http://www.w3.org/2006/time#Year | deprecated | yes | deprecated |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|
| https://saref.etsi.org/core/narrower | http://www.w3.org/2004/02/skos/core#narrower | yes | 1 | http://www.w3.org/2004/02/skos/core#narrower |
| https://saref.etsi.org/core/TemporalEntity | http://www.w3.org/2006/time#TemporalEntity | yes | 2 | http://www.cidoc-crm.org/cidoc-crm/E2_Temporal_Entity; http://www.w3.org/2006/time#TemporalEntity |
| https://saref.etsi.org/core/broader | http://www.w3.org/2004/02/skos/core#broader | yes | 1 | http://www.w3.org/2004/02/skos/core#broader |

Other OR029 findings (not injected, review manually):
- https://saref.etsi.org/core/Actuation → http://www.w3.org/ns/sosa/Actuation; http://snomed.info/id/732981002
- https://saref.etsi.org/core/Actuator → http://www.w3.org/ns/sosa/Actuator; http://snomed.info/id/706505001
- https://saref.etsi.org/core/Appliance → http://snomed.info/id/334251007
- https://saref.etsi.org/core/Command → http://dbpedia.org/ontology/command
- https://saref.etsi.org/core/Commodity → http://addictovocab.org/ADDICTO_0001018
- https://saref.etsi.org/core/Device → http://dbpedia.org/ontology/Device; http://ontologies.atb-bremen.de/smashHitCore#Device; http://purl.obolibrary.org/obo/COB_0001300
- https://saref.etsi.org/core/FeatureOfInterest → http://www.w3.org/ns/sosa/FeatureOfInterest
- https://saref.etsi.org/core/Function → http://purl.obolibrary.org/obo/BFO_0000034; http://semanticscience.org/resource/SIO_000017; http://www.ontology-of-units-of-measure.org/resource/om-2/Function
- https://saref.etsi.org/core/Meter → http://purl.obolibrary.org/obo/UO_0000008; http://purl.obolibrary.org/obo/NCIT_C41139
- https://saref.etsi.org/core/Observation → http://www.cidoc-crm.org/extensions/crmsci/S27_Observation; https://w3id.org/biolink/vocab/KnowledgeLevelEnum#observation; http://purl.org/linked-data/cube#Observation
- https://saref.etsi.org/core/Operation → http://edamontology.org/operation_0004; http://purl.obolibrary.org/obo/NCIT_C88213; https://w3id.org/mixs/DrawingsEnum#operation
- https://saref.etsi.org/core/Profile → https://w3id.org/dpv/pd/owl#Profile; http://purl.allotrope.org/ontologies/result#AFR_0000576; http://purl.obolibrary.org/obo/NCIT_C84385
- https://saref.etsi.org/core/Property → https://schema.org/Property; http://www.w3.org/ns/ssn/Property; http://champ-project.org/images/ontology/cao.owl#CAO_000173
- https://saref.etsi.org/core/PropertyValue → https://schema.org/PropertyValue
- https://saref.etsi.org/core/Sensor → http://www.w3.org/ns/sosa/Sensor; http://opendata.inrae.fr/PO2/Ontology/TransformON/c_fi8HUd; http://purl.allotrope.org/ontologies/equipment#AFE_0002184
- https://saref.etsi.org/core/Service → http://purl.org/dc/dcmitype/Service; http://purl.obolibrary.org/obo/OBI_0001173; https://openminds.om-i.org/types/Service
- https://saref.etsi.org/core/State → http://dbpedia.org/ontology/State; http://semanticscience.org/resource/SIO_000662; http://www.w3.org/ns/oa#State
- https://saref.etsi.org/core/Task → http://purl.org/nidash/nidm#Task; http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#Task; http://purl.enanomapper.org/onto/ENM_8000079
- https://saref.etsi.org/core/UnitOfMeasure → http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#UnitOfMeasure; http://champ-project.org/images/ontology/cao.owl#CAO_000209; http://purl.obolibrary.org/obo/NCIT_C25709
- https://saref.etsi.org/core/consistsOf → http://www.cidoc-crm.org/cidoc-crm/P45_consists_of; http://www.cidoc-crm.org/cidoc-crm/P5_consists_of; http://www.cidoc-crm.org/cidoc-crm/P9_consists_of
- https://saref.etsi.org/core/consumes → https://w3id.org/biolink/vocab/consumes; http://purl.allotrope.org/ontologies/property#AFX_0002748
- https://saref.etsi.org/core/controls → http://purl.obolibrary.org/obo/INO_0000082
- https://saref.etsi.org/core/hasFunction → http://edamontology.org/has_function; http://purl.obolibrary.org/obo/RO_0000085; http://rdfs.org/sioc/ns#has_function
- https://saref.etsi.org/core/hasIdentifier → http://edamontology.org/has_identifier; http://semanticscience.org/resource/SIO_000671; http://www.loc.gov/premis/rdf/v3/identifier
- https://saref.etsi.org/core/hasInput → http://dbpedia.org/ontology/hasInput; http://edamontology.org/has_input; http://purl.obolibrary.org/obo/RO_0002233
- https://saref.etsi.org/core/hasManufacturer → http://purl.org/goodrelations/v1#hasManufacturer; https://w3id.org/dpv/tech/owl#hasManufacturer; http://www.bioassayontology.org/bao#BAO_0000737
- https://saref.etsi.org/core/hasModel → http://purl.obolibrary.org/obo/RO_0002615; https://w3id.org/dpv/tech/owl#hasModel
- https://saref.etsi.org/core/hasOutput → http://edamontology.org/has_output; http://purl.obolibrary.org/obo/MFOEM_000213; http://purl.obolibrary.org/obo/RO_0002234
- https://saref.etsi.org/core/hasProperty → http://semanticscience.org/resource/SIO_000223; http://www.w3.org/ns/ssn/hasProperty; http://purl.allotrope.org/ontologies/property#AFX_0001144
- https://saref.etsi.org/core/hasResult → http://www.w3.org/ns/sosa/hasResult; http://purl.obolibrary.org/obo/TXPO_0000069
- https://saref.etsi.org/core/hasState → http://www.w3.org/ns/oa#hasState; http://purl.allotrope.org/ontologies/property#AFX_0002875; http://purl.obolibrary.org/obo/TXPO_0001733
- https://saref.etsi.org/core/hasTimestamp → http://purl.obolibrary.org/obo/IAO_0000581
- https://saref.etsi.org/core/hasValue → http://purl.obolibrary.org/obo/STATO_0000129; http://purl.org/goodrelations/v1#hasValue; http://semanticscience.org/resource/SIO_000300
- https://saref.etsi.org/core/isFunctionOf → http://edamontology.org/is_function_of; http://semanticscience.org/resource/SIO_000226
- https://saref.etsi.org/core/isObservedBy → http://www.w3.org/ns/sosa/isObservedBy
- https://saref.etsi.org/core/isProducedBy → http://www.cidoc-crm.org/cidoc-crm/P186i_is_produced_by
- https://saref.etsi.org/core/isPropertyOf → http://semanticscience.org/resource/SIO_000224; http://www.w3.org/ns/ssn/isPropertyOf
- https://saref.etsi.org/core/observes → http://www.w3.org/ns/sosa/observes; http://purl.allotrope.org/ontologies/property#AFX_0002848; http://snomed.info/id/704347000
- https://saref.etsi.org/core/offers → http://purl.org/goodrelations/v1#offers; https://schema.org/offers; http://schema.org/offers
- https://saref.etsi.org/core/produces → http://dbpedia.org/ontology/produces; http://purl.obolibrary.org/obo/RO_0003000; https://w3id.org/biolink/vocab/produces
- https://saref.etsi.org/core/represents → http://semanticscience.org/resource/SIO_000210; http://www.cidoc-crm.org/cidoc-crm/P138_represents
- https://saref.etsi.org/core/stores → http://www.cidoc-crm.org/extensions/crmdig/L19_stores

## sosa

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | http://purl.org/dc/terms/desciption | unverified | yes | unverified |
| typo | http://www.w3.org/2004/02/skos/core#dfeinition | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/titlle | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/creaated | unverified | yes | unverified |
| typo | http://www.w3.org/2004/02/skos/core#nte | unverified | yes | unverified |
| property_as_class | http://purl.org/dc/terms/rights | type_not_declared | yes | type_not_declared |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|
| http://www.w3.org/ns/sosa/Agent | http://xmlns.com/foaf/0.1/Agent | yes | 2 | http://purl.org/dc/terms/Agent; http://xmlns.com/foaf/0.1/Agent; http://dbpedia.org/ontology/Agent |
| http://www.w3.org/ns/sosa/name | http://xmlns.com/foaf/0.1/name | yes | 1 | http://xmlns.com/foaf/0.1/name; http://dbpedia.org/ontology/book; http://dbpedia.org/ontology/name |

Other OR029 findings (not injected, review manually):
- http://www.w3.org/ns/sosa/Actuation → http://snomed.info/id/732981002
- http://www.w3.org/ns/sosa/Actuator → http://snomed.info/id/706505001
- http://www.w3.org/ns/sosa/Observation → http://www.cidoc-crm.org/extensions/crmsci/S27_Observation; https://w3id.org/biolink/vocab/KnowledgeLevelEnum#observation; http://purl.org/linked-data/cube#Observation
- http://www.w3.org/ns/sosa/Platform → https://w3id.org/dpv/tech/owl#Platform
- http://www.w3.org/ns/sosa/Procedure → http://semanticscience.org/resource/SIO_000999; https://w3id.org/biolink/vocab/Procedure; http://purl.allotrope.org/ontologies/realizable#AFRE_0000002
- http://www.w3.org/ns/sosa/Result → http://purl.obolibrary.org/obo/FBcv_0003026; http://purl.obolibrary.org/obo/TXPO_0000551; https://w3id.org/reproduceme#Result
- http://www.w3.org/ns/sosa/Sample → http://semanticscience.org/resource/SIO_001050; http://www.cidoc-crm.org/extensions/crmsci/S13_Sample; https://w3id.org/biolink/vocab/ResponseTargetEnum#sample
- http://www.w3.org/ns/sosa/Sampler → http://purl.allotrope.org/ontologies/equipment#AFE_0001711
- http://www.w3.org/ns/sosa/Sampling → http://semanticscience.org/resource/SIO_001049; http://purl.allotrope.org/ontologies/process#AFP_0003634; http://purl.obolibrary.org/obo/NCIT_C25662
- http://www.w3.org/ns/sosa/Sensor → http://opendata.inrae.fr/PO2/Ontology/TransformON/c_fi8HUd; http://purl.allotrope.org/ontologies/equipment#AFE_0002184; http://purl.obolibrary.org/obo/CHMO_0002793
- http://www.w3.org/ns/sosa/hasResult → http://purl.obolibrary.org/obo/TXPO_0000069
- http://www.w3.org/ns/sosa/isResultOf → http://semanticscience.org/resource/SIO_001157
- http://www.w3.org/ns/sosa/observes → http://purl.allotrope.org/ontologies/property#AFX_0002848; http://snomed.info/id/704347000

## ssn

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | http://www.w3.org/ns/sosa/Paltform | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/creaetd | unverified | yes | unverified |
| typo | http://www.w3.org/ns/sosa/hoss | unverified | yes | unverified |
| typo | http://www.w3.org/ns/sosa/isHosteddBy | unverified | yes | unverified |
| typo | http://purl.org/vocab/vann/preferredNamespacUeri | unverified | yes | unverified |
| class_as_property | http://www.w3.org/ns/sosa/Actuator | type_not_declared | yes | type_not_declared |
| property_as_class | http://www.w3.org/ns/sosa/hasSample | type_not_declared | yes | type_not_declared |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|
| http://www.w3.org/ns/ssn/usedProcedure | http://www.w3.org/ns/sosa/usedProcedure | yes | 1 | http://www.w3.org/ns/sosa/usedProcedure |
| http://www.w3.org/ns/ssn/FeatureOfInterest | http://www.w3.org/ns/sosa/FeatureOfInterest | yes | 1 | http://www.w3.org/ns/sosa/FeatureOfInterest |
| http://www.w3.org/ns/ssn/ObservableProperty | http://www.w3.org/ns/sosa/ObservableProperty | yes | 1 | http://www.w3.org/ns/sosa/ObservableProperty |

Other OR029 findings (not injected, review manually):
- http://www.w3.org/ns/ssn/Input → https://w3id.org/dpv/tech/owl#Input; http://purl.obolibrary.org/obo/NCIT_C47905
- http://www.w3.org/ns/ssn/Output → https://w3id.org/dpv/tech/owl#Output; http://purl.obolibrary.org/obo/NCIT_C47906; https://w3id.org/reproduceme#Output
- http://www.w3.org/ns/ssn/Property → https://schema.org/Property; http://champ-project.org/images/ontology/cao.owl#CAO_000173; http://purl.obolibrary.org/obo/NCIT_C42605
- http://www.w3.org/ns/ssn/Stimulus → http://humanbehaviourchange.org/ontology/BCIO_050783; http://purl.obolibrary.org/obo/MI_2260; http://purl.obolibrary.org/obo/NCIT_C41210
- http://www.w3.org/ns/ssn/System → http://purl.obolibrary.org/obo/RO_0002577; https://w3id.org/dpv/tech/owl#System; http://purl.obolibrary.org/obo/NCIT_C25700
- http://www.w3.org/ns/ssn/detects → http://www.bioassayontology.org/bao#BAO_0002002
- http://www.w3.org/ns/ssn/hasInput → http://dbpedia.org/ontology/hasInput; http://edamontology.org/has_input; http://purl.obolibrary.org/obo/RO_0002233
- http://www.w3.org/ns/ssn/hasOutput → http://edamontology.org/has_output; http://purl.obolibrary.org/obo/MFOEM_000213; http://purl.obolibrary.org/obo/RO_0002234
- http://www.w3.org/ns/ssn/hasProperty → http://semanticscience.org/resource/SIO_000223; http://purl.allotrope.org/ontologies/property#AFX_0001144
- http://www.w3.org/ns/ssn/implements → https://openminds.om-i.org/props/implements; http://purl.obolibrary.org/obo/SLSO_0000013
- http://www.w3.org/ns/ssn/isPropertyOf → http://semanticscience.org/resource/SIO_000224
- http://www.w3.org/ns/ssn/isProxyFor → http://purl.obolibrary.org/obo/OBI_0000314

## time

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | http://www.w3.org/2004/02/skos/core#cangeNote | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/rigts | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/contribuor | unverified | yes | unverified |
| typo | http://www.w3.org/2004/02/skos/core#noet | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/moified | unverified | yes | unverified |
| property_as_class | http://www.w3.org/2004/02/skos/core#prefLabel | type_not_declared | yes | type_not_declared |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|

Other OR029 findings (not injected, review manually):
- http://www.w3.org/2006/time#DayOfWeek → http://purl.org/goodrelations/v1#DayOfWeek; https://schema.org/DayOfWeek; http://purl.obolibrary.org/obo/OPMI_0000083
- http://www.w3.org/2006/time#Duration → http://purl.obolibrary.org/obo/PATO_0001309; http://uri.neuinfo.org/nif/nifstd/birnlex_2052; http://www.ebi.ac.uk/efo/EFO_0000433
- http://www.w3.org/2006/time#Instant → http://semanticscience.org/resource/SIO_000418; http://opendata.inrae.fr/PO2/Ontology/TransformON/c_oEK6FL
- http://www.w3.org/2006/time#Interval → http://semanticscience.org/resource/SIO_000417; http://semanticscience.org/resource/SIO_000944; http://semanticscience.org/resource/SIO_001246
- http://www.w3.org/2006/time#MonthOfYear → http://purl.obolibrary.org/obo/OPMI_0000070
- http://www.w3.org/2006/time#TemporalDuration → https://w3id.org/dpv/owl#TemporalDuration
- http://www.w3.org/2006/time#TemporalEntity → http://www.cidoc-crm.org/cidoc-crm/E2_Temporal_Entity
- http://www.w3.org/2006/time#TimeZone → http://purl.obolibrary.org/obo/NCIT_C80453
- http://www.w3.org/2006/time#after → http://purl.obolibrary.org/obo/GENEPIO_0001739; http://snomed.info/id/255234002
- http://www.w3.org/2006/time#before → http://purl.obolibrary.org/obo/RO_0002083; http://snomed.info/id/288556008
- http://www.w3.org/2006/time#dayOfWeek → https://schema.org/dayOfWeek
- http://www.w3.org/2006/time#hasDuration → http://purl.obolibrary.org/obo/ICO_0000183; https://w3id.org/dpv/owl#hasDuration; http://purl.allotrope.org/ontologies/property#AFX_0000072
- http://www.w3.org/2006/time#hour → http://purl.obolibrary.org/obo/UO_0000032; http://semanticscience.org/resource/SIO_000433
- http://www.w3.org/2006/time#inside → http://www.opengis.net/ont/geosparql#ehInside
- http://www.w3.org/2006/time#minute → http://purl.obolibrary.org/obo/UO_0000031; http://semanticscience.org/resource/SIO_000434
- http://www.w3.org/2006/time#month → http://dbpedia.org/ontology/month
- http://www.w3.org/2006/time#second → http://dbpedia.org/ontology/second
- http://www.w3.org/2006/time#timeZone → http://dbpedia.org/ontology/timeZone; http://www.w3.org/2006/vcard/ns#tz
- http://www.w3.org/2006/time#week → http://purl.obolibrary.org/obo/UO_0000034; http://semanticscience.org/resource/SIO_001354
- http://www.w3.org/2006/time#year → http://dbpedia.org/ontology/year; http://www.europeana.eu/schemas/edm/year; https://openminds.om-i.org/props/year
- http://www.w3.org/2006/time#years → http://dbpedia.org/ontology/years

## void

| defect | IRI | expected | detected | got |
|---|---|---|---|---|
| typo | http://purl.org/dc/terms/tyype | unverified | yes | unverified |
| typo | http://purl.org/dc/elements/1.1/creeator | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/pbulisher | unverified | yes | unverified |
| typo | http://purl.org/dc/terms/desciption | unverified | yes | unverified |
| typo | http://xmlns.com/foaf/0.1/hommepage | unverified | yes | unverified |
| class_as_property | http://xmlns.com/foaf/0.1/Person | type_not_declared | yes | type_not_declared |
| property_as_class | http://www.w3.org/ns/adms#status | type_not_declared | yes | type_not_declared |
| deprecated | http://www.w3.org/ns/adms#schemeAgency | deprecated | yes | deprecated |

False alarms on negatives: 0

| re-created local term | original IRI | detected | rank | candidates shown |
|---|---|---|---|---|
| http://rdfs.org/ns/void#Document | http://xmlns.com/foaf/0.1/Document | yes | 1 | http://xmlns.com/foaf/0.1/Document; http://dbpedia.org/ontology/Document; http://purl.obolibrary.org/obo/IAO_0000310 |
| http://rdfs.org/ns/void#name | http://xmlns.com/foaf/0.1/name | yes | 1 | http://xmlns.com/foaf/0.1/name; http://dbpedia.org/ontology/book; http://dbpedia.org/ontology/name |
| http://rdfs.org/ns/void#member | http://xmlns.com/foaf/0.1/member | yes | 1 | http://xmlns.com/foaf/0.1/member; http://dbpedia.org/ontology/member; https://openminds.om-i.org/props/member |

Other OR029 findings (not injected, review manually):
- http://rdfs.org/ns/void#Dataset → http://www.w3.org/ns/dcat#Dataset; http://purl.org/dc/dcmitype/Dataset; http://id.loc.gov/ontologies/bibframe/Dataset
- http://rdfs.org/ns/void#class → http://dbpedia.org/ontology/class
- http://rdfs.org/ns/void#classes → http://dbpedia.org/ontology/classes
- http://rdfs.org/ns/void#documents → http://www.cidoc-crm.org/cidoc-crm/P70_documents; https://www.ica.org/standards/RiC/ontology#documents
- http://rdfs.org/ns/void#feature → http://dbpedia.org/ontology/feature; https://openminds.om-i.org/props/feature
- http://rdfs.org/ns/void#inDataset → http://purl.org/net/orth#inDataset
- http://rdfs.org/ns/void#properties → http://dbpedia.org/ontology/numberOfProperties
- http://rdfs.org/ns/void#property → http://snomed.info/id/370130000
- http://rdfs.org/ns/void#target → http://www.w3.org/ns/odrl/2/target; https://schema.org/target; http://schema.org/target
- http://rdfs.org/ns/void#triples → http://dbpedia.org/ontology/numberOfTriples
- http://rdfs.org/ns/void#vocabulary → http://semanticscience.org/resource/SIO_001080
