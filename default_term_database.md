# Default term database

The term database holds the classes and properties of widely reused vocabularies. Missed-reuse
detection (rule OR029) compares each term an ontology defines with it: a local `:Person` next to
`prov:Person` suggests that the term was re-created instead of reused. When the network is
available, OR029 also searches OLS (and BioPortal, with an API key) by label, so ontologies that are
not stored here are found too, and Wikidata is offered as an extra `skos:exactMatch` link. The
cross-domain and scientific interoperability checks use the same database as their first source.

Status: **built** (290,616 terms from 98 vocabularies; 14 MB in the package, xz-compressed, unpacked once into
the cache folder). The catalog is `src/ontoreview/data/iri/ontologies.json`; `ontoreview terms catalog` lists it.

## Where each vocabulary lives

| Placement | Meaning |
|---|---|
| **Core** (bundled) | Ships with the package; available offline on every install |
| **Large** (download) | Not bundled (about 3 GB on disk; 3.7 million terms). Downloaded only when asked: **Download** on Term database › Updates (in the background, with progress and cancel), `ontoreview terms download --large`, or `ontoreview.terms.download(large=True)`. `term_db_large = true` makes the app fetch them automatically |
| **Online** | Not stored; found by OR029's online label search (OLS; BioPortal with a key) |

Only each vocabulary's own terms are stored (its namespace, plus listed extra namespaces): terms it
imports belong to their own vocabulary. For each term: IRI, types, labels and the deprecated flag.
OBO vocabularies are read from their `.obo` release, line by line, so even multi-GB files need little memory.

† marks the 21 vocabularies of the IRI_Debug repository (Lama et al., 2024), all of which are included.
Term counts are from the build (see the provenance table at the end).

## Updates and provenance

- **Check for updates** (Term database page › Updates, or `ontoreview terms update`) asks each source whether
  it changed since the stored snapshot (ETag / Last-Modified, one small request each). **Update** fetches the
  changed ones into the cache, where they replace the bundled copy. `term_db_auto_update = true` does this in
  the background as well (at most once every `iri_cache_days`).
- **Snapshots are never lost.** A source that fails (moved, down, 404) keeps the snapshot it had: at build
  time the previous snapshot is copied (the manifest says "kept previous snapshot"), at run time the stored
  copy is used and flagged as stale.
- **Provenance** is recorded for every snapshot, in the database (`documents.metadata`) and in
  `src/ontoreview/data/iri/top_terms.manifest.json`: catalog id, requested URL, final URL and redirects, HTTP
  status, content type, ETag, Last-Modified, size, format, SHA-256, retrieval time, the OntoReview version that
  retrieved it, the vocabulary's own version IRI / `owl:versionInfo` / OBO `data-version`, and its licences.
  API keys are never recorded. The table at the end is generated from it by `scripts/build_iri_bundle.py`.

## Core: Provenance, metadata, data and the web (28 vocabularies, 8,436 terms)

| id | Vocabulary | Domain | Terms | Format | Note |
|---|---|---|---|---|---|
| prov † | PROV-O | Provenance | 96 | RDF |  |
| sosa | Sensor, Observation, Sample, and Actuator | Sensors and IoT | 37 | RDF |  |
| ssn | Semantic Sensor Network | Sensors and IoT | 22 | RDF |  |
| time † | OWL-Time | Time | 95 | RDF |  |
| skos † | Simple Knowledge Organization System | Knowledge organization | 32 | RDF |  |
| org † | Organization Ontology | Organizations | 46 | RDF |  |
| dcat † | Data Catalog Vocabulary | Data catalogs | 46 | RDF |  |
| dqv | Data Quality Vocabulary | Data quality | 21 | RDF |  |
| odrl | Open Digital Rights Language | Permissions and policies | 232 | RDF |  |
| qb † | RDF Data Cube Vocabulary | Statistics | 36 | RDF |  |
| dcterms † | DCMI Metadata Terms | Metadata | 98 | RDF |  |
| dce † | Dublin Core Metadata Element Set 1.1 | Metadata | 15 | RDF |  |
| dctype † | DCMI Type Vocabulary | Metadata | 12 | RDF |  |
| foaf † | Friend of a Friend | People and agents | 76 | RDF |  |
| vann † | VANN: vocabulary for annotating vocabulary descriptions | Vocabulary annotation | 7 | RDF |  |
| schema † | Schema.org | General web | 3,023 | RDF |  |
| geo † | WGS84 Geo Positioning | Geospatial | 7 | RDF |  |
| gsp † | OGC GeoSPARQL | Geospatial | 39 | RDF |  |
| gr † | GoodRelations | E-commerce | 176 | RDF |  |
| event † | Event Ontology | Events | 21 | RDF |  |
| bibo † | Bibliographic Ontology | Bibliography | 141 | RDF |  |
| adms † | Asset Description Metadata Schema | Metadata | 18 | RDF |  |
| sioc † | SIOC Core | Online communities | 100 | RDF |  |
| dbo † | DBpedia Ontology | General | 3,815 | RDF |  |
| void | VoID: Vocabulary of Interlinked Datasets | Dataset description | 31 | RDF |  |
| pav | PAV: Provenance, Authoring and Versioning | Authoring and versioning | 31 | RDF |  |
| vcard | vCard Ontology | Contacts | 146 | RDF |  |
| locn | ISA Core Location Vocabulary | Location | 17 | RDF |  |

## Core: Upper-level ontologies and units (10 vocabularies, 4,792 terms)

| id | Vocabulary | Domain | Terms | Format | Note |
|---|---|---|---|---|---|
| bfo | Basic Formal Ontology | Foundations and relations | 37 | RDF |  |
| bfo2020 | Basic Formal Ontology 2020 | Upper level | 76 | RDF |  |
| ro | Relation Ontology | Foundations and relations | 764 | RDF |  |
| iao | Information Artifact Ontology | Investigations and biomedical data | 286 | RDF |  |
| cob | Core Ontology for Biology and Biomedicine | Upper level (biology) | 31 | RDF |  |
| dul | DOLCE+DnS Ultralite | Upper level | 196 | RDF |  |
| gufo | gUFO: a lightweight implementation of UFO | Upper level | 97 | RDF |  |
| om | Ontology of units of Measure 2.0 | Units | 2,508 | RDF |  |
| qudt | QUDT schema | Units | 223 | RDF |  |
| uo | Units of measurement ontology | Units and measurement | 574 | OBO |  |

## Core: Biomedical (20 vocabularies, 183,060 terms)

| id | Vocabulary | Domain | Terms | Format | Note |
|---|---|---|---|---|---|
| obi † | Ontology for Biomedical Investigations | Investigations and biomedical data | 4,654 | RDF |  |
| pato | Phenotype And Trait Ontology | Disease and phenotype | 2,847 | OBO |  |
| stato | Statistics Ontology | Statistics | 733 | RDF |  |
| eco | Evidence and Conclusion Ontology | Scientific evidence | 2,254 | OBO |  |
| sio | Semanticscience Integrated Ontology | General biomedical | 1,797 | RDF |  |
| edam | EDAM | Bioinformatics data, formats and operations | 3,581 | RDF |  |
| biolink | Biolink Model | Knowledge graphs | 1,283 | RDF |  |
| ogms | Ontology for General Medical Science | Clinical core | 118 | RDF |  |
| duo | Data Use Ontology | Consent and data sharing | 41 | RDF |  |
| geno | Genotype Ontology | Genetics | 356 | RDF |  |
| doid | Human Disease Ontology | Disease and phenotype | 14,988 | OBO |  |
| so | Sequence types and features ontology | Molecular biology | 2,620 | OBO |  |
| maxo | Medical Action Ontology | Clinical actions | 2,009 | OBO |  |
| obcs | Ontology of Biological and Clinical Statistics | Clinical statistics | 375 | RDF |  |
| hp | Human Phenotype Ontology (HPO) | Disease and phenotype | 20,482 | OBO |  |
| mp | Mammalian Phenotype Ontology | Phenotype | 15,430 | OBO |  |
| mondo | Mondo Disease Ontology | Disease and phenotype | 36,104 | OBO |  |
| go | Gene Ontology | Molecular biology | 48,340 | OBO |  |
| efo | Experimental Factor Ontology | Experimental variables | 18,482 | OBO |  |
| bto | BRENDA Tissue Ontology | Tissues | 6,566 | OBO |  |

## Core: Neuroscience and model organisms (22 vocabularies, 88,317 terms)

| id | Vocabulary | Domain | Terms | Format | Note |
|---|---|---|---|---|---|
| uberon | Uberon multi-species anatomy ontology | Anatomy and cells | 16,143 | OBO |  |
| cl | Cell Ontology | Anatomy and cells | 3,893 | OBO |  |
| mba | Allen Mouse Brain Atlas ontology | Brain structures | 1,328 | RDF |  |
| hba | Allen Human Brain Atlas ontology | Brain structures | 1,839 | RDF |  |
| dhba | Allen Developing Human Brain Atlas ontology | Brain structures | 3,317 | RDF |  |
| dmba | Allen Developing Mouse Brain Atlas ontology | Brain structures | 2,693 | RDF |  |
| nbo | Neuro Behavior Ontology | Behaviour | 934 | OBO |  |
| nifstd | NIF Standard ontology | Neuroscience | 8,041 | RDF |  |
| nidm | NIDM-Experiment terms | Neuroimaging provenance | 225 | RDF |  |
| mf | Mental Functioning Ontology | Mental function | 95 | RDF |  |
| mfoem | Emotion Ontology | Emotion | 223 | RDF |  |
| mfomd | Mental Disease Ontology | Mental disease | 7 | RDF |  |
| ado | Alzheimer's Disease Ontology | Neurodegeneration | 62 | RDF |  |
| nemo | Neural ElectroMagnetic Ontologies | EEG / MEG | 0 | BioPortal | needs `BIOPORTAL_API_KEY` at build time |
| cogat | Cognitive Atlas | Cognitive tasks and concepts | 1,699 | RDF |  |
| zfa | Zebrafish Anatomy Ontology | Model organism anatomy | 3,168 | OBO |  |
| fbbt | Drosophila Anatomy Ontology | Model organism anatomy | 28,577 | OBO |  |
| wbbt | C. elegans Gross Anatomy Ontology | Model organism anatomy | 7,192 | OBO |  |
| emapa | Mouse Developmental Anatomy Ontology | Model organism anatomy | 8,131 | OBO |  |
| dcm | DICOM Controlled Terminology | Imaging | 0 | BioPortal | needs `BIOPORTAL_API_KEY` at build time |
| radlex | RadLex | Radiology | 0 | BioPortal | needs `BIOPORTAL_API_KEY` at build time |
| openminds | openMINDS (types and properties) | EBRAINS metadata | 750 | openMINDS JSON |  |

## Core: Privacy and consent (9 vocabularies, 3,711 terms)

| id | Vocabulary | Domain | Terms | Format | Note |
|---|---|---|---|---|---|
| dpv | Data Privacy Vocabulary (OWL) | Privacy and data protection | 1,122 | RDF |  |
| dpv-gdpr | DPV EU-GDPR extension (OWL) | GDPR | 240 | RDF |  |
| dpv-pd | DPV Personal Data extension (OWL) | Personal data | 237 | RDF |  |
| dpv-tech | DPV Technology extension (OWL) | Technology and security | 188 | RDF |  |
| gconsent | GConsent | GDPR consent | 92 | RDF |  |
| smashhitcore | smashHitCore | Consent and contracts | 171 | RDF |  |
| gdprov | GDPRov | GDPR provenance | 143 | RDF |  |
| gdprtext | GDPRtEXT | GDPR text | 1,099 | RDF |  |
| ico | Informed Consent Ontology | Biomedical consent | 419 | RDF |  |

## Core: Cultural heritage (12 vocabularies, 2,300 terms)

| id | Vocabulary | Domain | Terms | Format | Note |
|---|---|---|---|---|---|
| crm | CIDOC CRM 7.1.3 | Cultural heritage | 386 | RDF |  |
| crmdig | CRMdig 5.0 | Digitisation provenance | 58 | RDF |  |
| crmsci | CRMsci 3.2 | Scientific observation | 106 | RDF |  |
| crmarchaeo | CRMarchaeo 2.1.1 | Archaeology | 70 | RDF |  |
| lrmoo | LRMoo 1.0 | Bibliographic works | 89 | RDF |  |
| edm | Europeana Data Model | Aggregated heritage metadata | 49 | RDF |  |
| rico | Records in Contexts Ontology (RiC-O) | Archives | 664 | RDF |  |
| bibframe | BIBFRAME 2 | Library cataloguing | 456 | RDF |  |
| premis | PREMIS 3 | Digital preservation | 69 | RDF |  |
| oa | Web Annotation Vocabulary | Annotation | 68 | RDF |  |
| ore | OAI-ORE Terms | Aggregations | 12 | RDF |  |
| arco | ArCo (Italian cultural heritage) | Cultural property | 273 | RDF |  |

## Large: downloaded into the cache (4; about 3 GB on disk, measured 2026-12-05: 13.5 minutes, 121 MB peak memory)

| id | Vocabulary | Terms (2026-12-05) | Source |
|---|---|---|---|
| chebi | ChEBI (lite: id, name, obsolete) | 219,229 | `https://ftp.ebi.ac.uk/pub/databases/chebi/ontology/chebi_lite.obo` (55 MB; full `chebi.obo` as fallback) |
| ncbitaxon | NCBI Taxonomy | 3,024,980 | `https://purl.obolibrary.org/obo/ncbitaxon.obo` |
| ncit | NCI Thesaurus OBO Edition | 210,007 | `https://purl.obolibrary.org/obo/ncit.obo` |
| pr | Protein Ontology | 242,092 | `https://purl.obolibrary.org/obo/pr.obo` |

## Not included

- **PrOnto** and **DPKO**: no public download was found; they can be added by URL or file on the Term
  database page if you have them.
- **Getty AAT, TGN, ULAN**: SKOS concept schemes (not OWL classes), and not in OLS or BioPortal. Covering
  them needs a lookup against the Getty SPARQL endpoint (follow-up).
- **Catalog-only entries** (FOODON, PO, TO, ENVO): known to the IRI checks, fetched on demand, not bundled.
- Every ontology in OLS (and BioPortal, with a key) is still searched online by OR029.

## Provenance of the bundled snapshots

<!-- provenance:begin -->
_Generated by `scripts/build_iri_bundle.py` on 2026-12-05 22:59 UTC: 290,616 terms from 101 vocabularies, 184.7 MB. Full provenance (requested URL, redirects, HTTP status, ETag, Last-Modified, format, full SHA-256) is in `src/ontoreview/data/iri/top_terms.manifest.json` and in each document's `metadata` in the database._

| id | Vocabulary | Terms | Version | Retrieved (UTC) | Source (final URL) | SHA-256 | Licence |
|---|---|---|---|---|---|---|---|
| adms | Asset Description Metadata Schema | 18 | `not stated` | 2026-12-05 22:55:43 | https://uri.semic.eu/w3c/ns/adms.ttl | `c79e72752851` | https://creativecommons.org/licenses/by/4.0/ |
| ado | Alzheimer's Disease Ontology | 62 | `http://purl.obolibrary.org/obo/ado/releases/2023-09-20/ado.owl` | 2026-12-05 22:55:46 | https://raw.githubusercontent.com/Fraunhofer-SCAI-Applied-Semantics/ADO/main/ado.owl | `30d2c292255e` | https://creativecommons.org/licenses/by/4.0/ |
| arco | ArCo (Italian cultural heritage) | 273 | `https://w3id.org/arco/ontology/arco/2.0` | 2026-12-05 22:55:47 | https://raw.githubusercontent.com/ICCD-MiBACT/ArCo/master/ArCo-release/ontologie/arco/arco.owl | `53b838baa714` | https://creativecommons.org/licenses/by/4.0/, https://w3id.org/italia/controlled-vocabulary/licences/A21_CCBY40 |
| bfo | Basic Formal Ontology | 37 | `http://purl.obolibrary.org/obo/bfo/2019-08-26/bfo.owl` | 2026-12-05 22:55:47 | https://raw.githubusercontent.com/BFO-ontology/BFO/v2019-08-26/bfo_classes_only.owl | `ca399c2b8b79` | http://creativecommons.org/licenses/by/4.0/ |
| bfo2020 | Basic Formal Ontology 2020 | 76 | `http://purl.obolibrary.org/obo/bfo/2020/bfo-core.ttl` | 2026-12-05 22:55:47 | https://raw.githubusercontent.com/BFO-ontology/BFO-2020/release-2024-01-29/src/owl/bfo-core.ttl | `6944e2c96a0d` | https://creativecommons.org/licenses/by/4.0/ |
| bibframe | BIBFRAME 2 | 456 | `http://id.loc.gov/ontologies/bibframe-3-0-1/` | 2026-12-05 22:55:48 | https://id.loc.gov/ontologies/bibframe.rdf | `bac76ca81707` | https://creativecommons.org/publicdomain/zero/1.0/ |
| bibo | Bibliographic Ontology | 141 | `http://purl.org/ontology/bibo/1.3/` | 2026-12-05 22:55:48 | https://www.dublincore.org/specifications/bibo/bibo/bibo.ttl | `2cf16dfa7421` | not stated |
| biolink | Biolink Model | 1,283 | `not stated` | 2026-12-05 22:55:50 | https://biolink.github.io/biolink-model/biolink-model.owl.ttl | `599e64cbdc37` | https://creativecommons.org/publicdomain/zero/1.0/ |
| bto | BRENDA Tissue Ontology | 6,566 | `releases/2021-10-26` | 2026-12-05 22:55:51 | https://raw.githubusercontent.com/BRENDA-Enzymes/BTO/master/bto.obo | `500afcf71227` | https://creativecommons.org/licenses/by/4.0/ |
| cl | Cell Ontology | 3,893 | `http://purl.obolibrary.org/obo/cl/releases/2026-11-13/cl-base.owl` | 2026-12-05 22:55:53 | https://release-assets.githubusercontent.com/github-production-release-asset/36889083/d2861f36-4f8d-4eb6-b080-458697ea1538?sp=r&sv=2018-11-09&sr=b&spr=https&se=2026-12-05T23%3A43%3A01Z&rscd=attachment%3B+filename%3Dcl-base.obo&rsct=application%2Foctet-stream&skoid=96c2d410-5711-43a1-aedd-ab1947aa7ab0&sktid=398a6654-997b-47e9-b12b-9515b896b4de&skt=2026-12-05T22%3A42%3A04Z&ske=2026-12-05T23%3A43%3A01Z&sks=b&skv=2018-11-09&sig=4Amd%2FjfrLkhaYIJUFlcwHBl%2B6xt5VmT3BcuEzG%2Fqel4%3D&jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmVsZWFzZS1hc3NldHMuZ2l0aHVidXNlcmNvbnRlbnQuY29tIiwia2V5Ijoia2V5MSIsImV4cCI6MTc5NjUxMTY1MiwibmJmIjoxNzk2NTExMzUyLCJwYXRoIjoicmVsZWFzZWFzc2V0cHJvZHVjdGlvbi5ibG9iLmNvcmUud2luZG93cy5uZXQifQ.2n-Adz4P43YqMDaMk_n5mtSIstHcBqNmDzw1GG65QuU&response-content-disposition=attachment%3B%20filename%3Dcl-base.obo&response-content-type=application%2Foctet-stream | `4e95710fd0b9` | http://creativecommons.org/licenses/by/4.0/ |
| cob | Core Ontology for Biology and Biomedicine | 31 | `http://purl.obolibrary.org/obo/cob/releases/2025-12-15/cob.owl` | 2026-12-05 22:55:53 | https://raw.githubusercontent.com/OBOFoundry/COB/master/cob.owl | `bd4603fefcbf` | https://creativecommons.org/publicdomain/zero/1.0/ |
| cogat | Cognitive Atlas | 1,699 | `0.3` | 2026-12-05 22:55:55 | https://raw.githubusercontent.com/CognitiveAtlas/cogat-ontology/master/ontology/cogat.v2.owl | `701aa9e8351f` | not stated |
| crm | CIDOC CRM 7.1.3 | 386 | `http://www.cidoc-crm.org/cidoc-crm/7.1.3/` | 2026-12-05 22:55:57 | https://cidoc-crm.org/rdfs/7.1.3/CIDOC_CRM_v7.1.3.rdf | `3f9c634092e3` | not stated |
| crmarchaeo | CRMarchaeo 2.1.1 | 70 | `http://www.cidoc-crm.org/extensions/crmarchaeo/owl/2.1.1/` | 2026-12-05 22:55:58 | https://cidoc-crm.org/extensions/crmarchaeo/owl/2.1.1/CRMarchaeo_v2.1.1.owl | `ecc0e17f3493` | not stated |
| crmdig | CRMdig 5.0 | 58 | `http://www.cidoc-crm.org/extensions/crmdig/5.0/` | 2026-12-05 22:55:59 | https://cidoc-crm.org//extensions/crmdig/rdfs/5.0/CRMdig_v5.0.rdf | `bcb8f1acb0f6` | not stated |
| crmsci | CRMsci 3.2 | 106 | `http://www.cidoc-crm.org/extensions/crmsci/3.2/` | 2026-12-05 22:56:00 | https://cidoc-crm.org/extensions/crmsci/rdfs/3.2/CRMsci_v3.2.rdf | `0b00e2c08b2d` | not stated |
| dbo | DBpedia Ontology | 3,815 | `4.2-SNAPSHOT` | 2026-12-05 22:56:02 | https://raw.githubusercontent.com/dbpedia/extraction-framework/master/ontology.owl | `5c74adf1d2cb` | http://creativecommons.org/licenses/by-sa/3.0/ |
| dcat | Data Catalog Vocabulary | 46 | `http://www.w3.org/ns/dcat3` | 2026-12-05 22:56:03 | https://www.w3.org/ns/dcat3.ttl | `d1624d3bbf36` | https://creativecommons.org/licenses/by/4.0/ |
| dce | Dublin Core Metadata Element Set 1.1 | 15 | `not stated` | 2026-12-05 22:56:03 | https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_elements.ttl | `ffb46b7a21e4` | not stated |
| dcm | DICOM Controlled Terminology (missing) | 0 | `not stated` |  | https://bioportal.bioontology.org/ontologies/DCM | `` | not stated |
| dcterms | DCMI Metadata Terms | 98 | `not stated` | 2026-12-05 22:56:03 | https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_terms.ttl | `13df401072dd` | not stated |
| dctype | DCMI Type Vocabulary | 12 | `not stated` | 2026-12-05 22:56:03 | https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_type.ttl | `f987b11d556e` | not stated |
| dhba | Allen Developing Human Brain Atlas ontology | 3,317 | `https://purl.brain-bican.org/ontology/dhbao/releases/2026-11-06/dhbao.owl` | 2026-12-05 22:56:15 | https://raw.githubusercontent.com/brain-bican/developing_human_brain_atlas_ontology/main/dhbao.owl | `d8260f626a2f` | https://creativecommons.org/licenses/unspecified |
| dmba | Allen Developing Mouse Brain Atlas ontology | 2,693 | `https://purl.brain-bican.org/ontology/dmbao/releases/2025-02-10/dmbao.owl` | 2026-12-05 22:56:24 | https://raw.githubusercontent.com/brain-bican/developing_mouse_brain_atlas_ontology/main/dmbao.owl | `a7c73efc6bda` | https://creativecommons.org/licenses/by/4.0/ |
| doid | Human Disease Ontology | 14,988 | `http://purl.obolibrary.org/obo/doid/releases/2026-11-30/doid.obo` | 2026-12-05 22:56:25 | https://raw.githubusercontent.com/DiseaseOntology/HumanDiseaseOntology/main/src/ontology/doid.obo | `39b07bc3d3ea` | https://creativecommons.org/publicdomain/zero/1.0/ |
| dpv | Data Privacy Vocabulary (OWL) | 1,122 | `https://w3id.org/dpv/2.3/owl#` | 2026-12-05 22:56:27 | https://w3c-cg.github.io/dpv/2.3/dpv/dpv-owl.rdf | `207b9c36a6d3` | https://www.w3.org/copyright/document-license-2023/ |
| dpv-gdpr | DPV EU-GDPR extension (OWL) | 240 | `https://w3id.org/dpv/2.3/legal/eu/gdpr/owl#` | 2026-12-05 22:56:27 | https://w3c-cg.github.io/dpv/2.3/legal/eu/gdpr/eu-gdpr-owl.rdf | `b2cc7cac8d1d` | https://www.w3.org/copyright/document-license-2023/ |
| dpv-pd | DPV Personal Data extension (OWL) | 237 | `https://w3id.org/dpv/2.3/pd/owl#` | 2026-12-05 22:56:28 | https://w3c-cg.github.io/dpv/2.3/pd/pd-owl.rdf | `66d90d06def1` | https://www.w3.org/copyright/document-license-2023/ |
| dpv-tech | DPV Technology extension (OWL) | 188 | `https://w3id.org/dpv/2.3/tech/owl#` | 2026-12-05 22:56:28 | https://w3c-cg.github.io/dpv/2.3/tech/tech-owl.rdf | `3aa7d7cc93ee` | https://www.w3.org/copyright/document-license-2023/ |
| dqv | Data Quality Vocabulary | 21 | `not stated` | 2026-12-05 22:56:28 | https://www.w3.org/ns/dqv.ttl | `cc333223d13c` | not stated |
| dul | DOLCE+DnS Ultralite | 196 | `4.3` | 2026-12-05 22:56:29 | http://www.ontologydesignpatterns.org/ont/dul/DUL.owl | `0c4f7811e868` | not stated |
| duo | Data Use Ontology | 41 | `http://purl.obolibrary.org/obo/duo/releases/2021-02-23/duo.owl` | 2026-12-05 22:56:29 | https://raw.githubusercontent.com/EBISPOT/DUO/master/duo.owl | `6a34ce09ae07` | http://creativecommons.org/licenses/by/4.0/ |
| eco | Evidence and Conclusion Ontology | 2,254 | `releases/2026-07-10` | 2026-12-05 22:56:30 | https://raw.githubusercontent.com/evidenceontology/evidenceontology/master/eco.obo | `c8b52a2da2b0` | https://creativecommons.org/publicdomain/zero/1.0/ |
| edam | EDAM | 3,581 | `http://edamontology.org/EDAM_1.25-20260626T1230Z` | 2026-12-05 22:56:33 | https://edamontology.org/EDAM.owl | `a3ebbd7df78f` | https://creativecommons.org/licenses/by-sa/4.0 |
| edm | Europeana Data Model | 49 | `5.2.4` | 2026-12-05 22:56:33 | https://raw.githubusercontent.com/europeana/metis-schema/develop/src/main/resources/rdf_examples/edm.owl | `33e7946b07d8` | not stated |
| efo | Experimental Factor Ontology | 18,482 | `http://www.ebi.ac.uk/efo/releases/v3.96.0/efo.owl` | 2026-12-05 22:56:36 | https://release-assets.githubusercontent.com/github-production-release-asset/93400523/681c5c2c-6252-47a1-8ba4-d8e7a8bd470e?sp=r&sv=2018-11-09&sr=b&spr=https&se=2026-12-05T23%3A55%3A20Z&rscd=attachment%3B+filename%3Defo.obo&rsct=application%2Foctet-stream&skoid=96c2d410-5711-43a1-aedd-ab1947aa7ab0&sktid=398a6654-997b-47e9-b12b-9515b896b4de&skt=2026-12-05T22%3A55%3A17Z&ske=2026-12-05T23%3A55%3A20Z&sks=b&skv=2018-11-09&sig=%2BNOLOxTEZGRFqe2kXRMsNqDKRJPuox0HW%2FqUSY10EhU%3D&jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmVsZWFzZS1hc3NldHMuZ2l0aHVidXNlcmNvbnRlbnQuY29tIiwia2V5Ijoia2V5MSIsImV4cCI6MTc5NjUxMzE5NCwibmJmIjoxNzk2NTExMzk0LCJwYXRoIjoicmVsZWFzZWFzc2V0cHJvZHVjdGlvbi5ibG9iLmNvcmUud2luZG93cy5uZXQifQ.cF36JVJGVMYFongOs5fOQztnWaFcJDR0demxqn8jkJM&response-content-disposition=attachment%3B%20filename%3Defo.obo&response-content-type=application%2Foctet-stream | `54d18da62781` | www.apache.org/licenses/LICENSE-2.0 |
| emapa | Mouse Developmental Anatomy Ontology | 8,131 | `releases/2026-10-02` | 2026-12-05 22:56:37 | https://raw.githubusercontent.com/obophenotype/developmental-mouse-anatomy-ontology/master/emapa.obo | `3c156af20faf` | not stated |
| event | Event Ontology | 21 | `Revision: 1.01` | 2026-12-05 22:56:37 | https://motools.sourceforge.net/event/event.rdf | `d03ff6cc50e3` | not stated |
| fbbt | Drosophila Anatomy Ontology | 28,577 | `fbbt/releases/2026-11-02` | 2026-12-05 22:56:39 | https://release-assets.githubusercontent.com/github-production-release-asset/37205250/2876e74d-75d0-4c4e-b170-42d5b9e29e37?sp=r&sv=2018-11-09&sr=b&spr=https&se=2026-12-05T23%3A49%3A05Z&rscd=attachment%3B+filename%3Dfbbt.obo&rsct=application%2Foctet-stream&skoid=96c2d410-5711-43a1-aedd-ab1947aa7ab0&sktid=398a6654-997b-47e9-b12b-9515b896b4de&skt=2026-12-05T22%3A48%3A09Z&ske=2026-12-05T23%3A49%3A05Z&sks=b&skv=2018-11-09&sig=5oLHa3lGs8hV%2FtgkAL%2F6W9cVLXQXsa6%2Fp16tJr7JdaQ%3D&jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmVsZWFzZS1hc3NldHMuZ2l0aHVidXNlcmNvbnRlbnQuY29tIiwia2V5Ijoia2V5MSIsImV4cCI6MTc5NjUxMzE5OCwibmJmIjoxNzk2NTExMzk4LCJwYXRoIjoicmVsZWFzZWFzc2V0cHJvZHVjdGlvbi5ibG9iLmNvcmUud2luZG93cy5uZXQifQ.8t1Cgm_O0QYVwDr_Kj8IlH93M0vRJJgDfXtU8zHV7ng&response-content-disposition=attachment%3B%20filename%3Dfbbt.obo&response-content-type=application%2Foctet-stream | `b463a49d35c2` | https://creativecommons.org/licenses/by/4.0/ |
| foaf | Friend of a Friend | 76 | `not stated` | 2026-12-05 22:56:40 | https://xmlns.com/foaf/spec/index.rdf | `3d859b5d92a2` | not stated |
| gconsent | GConsent | 92 | `https://w3id.org/GConsent/versions/v0.5` | 2026-12-05 22:56:40 | https://raw.githubusercontent.com/coolharsh55/GConsent/master/gconsent.ttl | `5d864cecfbc6` | https://creativecommons.org/licenses/by/4.0/ |
| gdprov | GDPRov | 143 | `https://openscience.adaptcentre.ie/ontologies/gdprov/v/gdprov.0.7.owl` | 2026-12-05 22:56:41 | https://raw.githubusercontent.com/coolharsh55/GDPRov/master/gdprov.ttl | `c78ffcfffce4` | https://creativecommons.org/licenses/by/4.0/ |
| gdprtext | GDPRtEXT | 1,099 | `not stated` | 2026-12-05 22:56:41 | https://raw.githubusercontent.com/coolharsh55/GDPRtEXT/master/gdpr.ttl | `7fae7c1b24c8` | not stated |
| geno | Genotype Ontology | 356 | `http://purl.obolibrary.org/obo/geno/releases/2026-02-02/geno.owl` | 2026-12-05 22:56:42 | https://raw.githubusercontent.com/monarch-initiative/GENO-ontology/develop/geno.owl | `12e4ab6201d8` | https://creativecommons.org/licenses/by/4.0/ |
| geo | WGS84 Geo Positioning | 7 | `not stated` | 2026-12-05 22:56:42 | https://www.w3.org/2003/01/geo/wgs84_pos.rdf | `ee6e55bba8b9` | not stated |
| go | Gene Ontology | 48,340 | `releases/2026-07-26` | 2026-12-05 22:56:44 | https://current.geneontology.org/ontology/go-basic.obo | `b08d45b268b8` | http://creativecommons.org/licenses/by/4.0/ |
| gr | GoodRelations | 176 | `V 1.0, Release 2011-10-01` | 2026-12-05 22:56:46 | http://www.heppnetz.de/ontologies/goodrelations/v1.owl | `4eeecc843408` | http://creativecommons.org/licenses/by/3.0/ |
| gsp | OGC GeoSPARQL | 39 | `OGC GeoSPARQL 1.0` | 2026-12-05 22:56:46 | https://schemas.opengis.net/geosparql/1.0/geosparql_vocab_all.rdf | `4b835ce5469f` | not stated |
| gufo | gUFO: a lightweight implementation of UFO | 97 | `http://purl.org/nemo/gufo#/1.0.0` | 2026-12-05 22:56:47 | https://nemo-ufes.github.io/gufo/gufo.ttl | `7a9ad201b9be` | https://creativecommons.org/licenses/by/4.0/legalcode |
| hba | Allen Human Brain Atlas ontology | 1,839 | `https://purl.brain-bican.org/ontology/hbao/releases/2025-02-10/hbao.owl` | 2026-12-05 22:56:56 | https://raw.githubusercontent.com/brain-bican/human_brain_atlas_ontology/main/hbao.owl | `3b131a0eb57d` | https://creativecommons.org/licenses/by/4.0/ |
| hp | Human Phenotype Ontology (HPO) | 20,482 | `hp/releases/2026-09-01` | 2026-12-05 22:56:58 | https://release-assets.githubusercontent.com/github-production-release-asset/41063438/7100cdc5-8b17-4986-98b7-4b4d90427c09?sp=r&sv=2018-11-09&sr=b&spr=https&se=2026-12-05T23%3A34%3A26Z&rscd=attachment%3B+filename%3Dhp.obo&rsct=application%2Foctet-stream&skoid=96c2d410-5711-43a1-aedd-ab1947aa7ab0&sktid=398a6654-997b-47e9-b12b-9515b896b4de&skt=2026-12-05T22%3A33%3A37Z&ske=2026-12-05T23%3A34%3A26Z&sks=b&skv=2018-11-09&sig=YPiH%2F0UjJRfdUThTP6eAFVeSyCL%2Filpqxy2hi26toEQ%3D&jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmVsZWFzZS1hc3NldHMuZ2l0aHVidXNlcmNvbnRlbnQuY29tIiwia2V5Ijoia2V5MSIsImV4cCI6MTc5NjUxMzIxNywibmJmIjoxNzk2NTExNDE3LCJwYXRoIjoicmVsZWFzZWFzc2V0cHJvZHVjdGlvbi5ibG9iLmNvcmUud2luZG93cy5uZXQifQ.W-hy6_cLMCUJhlsi-Elf6LyWddmkmZ_Gk7pzMmSdOsA&response-content-disposition=attachment%3B%20filename%3Dhp.obo&response-content-type=application%2Foctet-stream | `93dace952fcb` | https://hpo.jax.org/app/license |
| iao | Information Artifact Ontology | 286 | `http://purl.obolibrary.org/obo/iao/2026-03-30/iao.owl` | 2026-12-05 22:56:59 | https://raw.githubusercontent.com/information-artifact-ontology/IAO/v2026-03-30/iao.owl | `c27ff2964a2a` | http://creativecommons.org/licenses/by/4.0/ |
| ico | Informed Consent Ontology | 419 | `http://purl.obolibrary.org/obo/ico/releases/2026-02-28/ico.owl` | 2026-12-05 22:57:00 | https://raw.githubusercontent.com/ICO-ontology/ICO/master/ico.owl | `a13ad5b7e7ad` | http://creativecommons.org/licenses/by/4.0/ |
| locn | ISA Core Location Vocabulary | 17 | `First version in w3.org/ns space` | 2026-12-05 22:57:01 | https://uri.semic.eu/w3c/ns/locn.ttl | `b6661139db54` | https://joinup.ec.europa.eu/category/licence/isa-open-metadata-licence-v11 |
| lrmoo | LRMoo 1.0 | 89 | `http://cidoc-crm.org/extensions/lrmoo/owl/1.0/` | 2026-12-05 22:57:02 | https://cidoc-crm.org/extensions/lrmoo/owl/1.0/LRMoo_v1.0.owl | `55ba39fd8d2b` | not stated |
| maxo | Medical Action Ontology | 2,009 | `releases/2026-01-15` | 2026-12-05 22:57:03 | https://release-assets.githubusercontent.com/github-production-release-asset/105297316/c7effbe1-7773-4751-8d93-4088cbd434f5?sp=r&sv=2018-11-09&sr=b&spr=https&se=2026-12-05T23%3A44%3A39Z&rscd=attachment%3B+filename%3Dmaxo.obo&rsct=application%2Foctet-stream&skoid=96c2d410-5711-43a1-aedd-ab1947aa7ab0&sktid=398a6654-997b-47e9-b12b-9515b896b4de&skt=2026-12-05T22%3A44%3A00Z&ske=2026-12-05T23%3A44%3A39Z&sks=b&skv=2018-11-09&sig=eaMpcY5YxCW%2FT0%2BMpHRaATbuJIvWMRkPvSd0FHCxnYA%3D&jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmVsZWFzZS1hc3NldHMuZ2l0aHVidXNlcmNvbnRlbnQuY29tIiwia2V5Ijoia2V5MSIsImV4cCI6MTc5NjUxMTcyMywibmJmIjoxNzk2NTExNDIzLCJwYXRoIjoicmVsZWFzZWFzc2V0cHJvZHVjdGlvbi5ibG9iLmNvcmUud2luZG93cy5uZXQifQ.JBjxJW4O_obR8XsF9m5pS9p9Oh0eXoxaCRFNXfJ32MA&response-content-disposition=attachment%3B%20filename%3Dmaxo.obo&response-content-type=application%2Foctet-stream | `005178e62f2b` | https://creativecommons.org/licenses/by/4.0/ |
| mba | Allen Mouse Brain Atlas ontology | 1,328 | `https://purl.brain-bican.org/ontology/mbao/releases/2026-11-05/mbao.owl` | 2026-12-05 22:57:08 | https://raw.githubusercontent.com/brain-bican/mouse_brain_atlas_ontology/main/mbao.owl | `9b5d22b467d3` | http://creativecommons.org/licenses/by/4.0/ |
| mf | Mental Functioning Ontology | 95 | `http://purl.obolibrary.org/obo/MF/2025-07-08/MF.owl` | 2026-12-05 22:57:09 | https://raw.githubusercontent.com/jannahastings/mental-functioning-ontology/master/ontology/MF.owl | `1c0166102ddf` | not stated |
| mfoem | Emotion Ontology | 223 | `http://purl.obolibrary.org/obo/MFOEM/2025-07-31/MFOEM.owl` | 2026-12-05 22:57:09 | https://raw.githubusercontent.com/jannahastings/emotion-ontology/master/ontology/MFOEM.owl | `b3b5f3a74be3` | not stated |
| mfomd | Mental Disease Ontology | 7 | `http://purl.obolibrary.org/obo/MFOMD/2020-04-26/MFOMD.owl` | 2026-12-05 22:57:09 | https://raw.githubusercontent.com/jannahastings/mental-functioning-ontology/master/ontology/MFOMD.owl | `378d88f74223` | not stated |
| mondo | Mondo Disease Ontology | 36,104 | `releases/2026-12-01` | 2026-12-05 22:57:12 | https://release-assets.githubusercontent.com/github-production-release-asset/104242311/d108738d-0fc6-444c-9778-a8c13bbf825c?sp=r&sv=2018-11-09&sr=b&spr=https&se=2026-12-05T23%3A42%3A25Z&rscd=attachment%3B+filename%3Dmondo.obo&rsct=application%2Foctet-stream&skoid=96c2d410-5711-43a1-aedd-ab1947aa7ab0&sktid=398a6654-997b-47e9-b12b-9515b896b4de&skt=2026-12-05T22%3A42%3A24Z&ske=2026-12-05T23%3A42%3A25Z&sks=b&skv=2018-11-09&sig=lSKVmw2NkcPFoNSASoI%2FwwhvDrOjRICCJRWaVFKb7mM%3D&jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmVsZWFzZS1hc3NldHMuZ2l0aHVidXNlcmNvbnRlbnQuY29tIiwia2V5Ijoia2V5MSIsImV4cCI6MTc5NjUxMzIzMCwibmJmIjoxNzk2NTExNDMwLCJwYXRoIjoicmVsZWFzZWFzc2V0cHJvZHVjdGlvbi5ibG9iLmNvcmUud2luZG93cy5uZXQifQ.bEifaRN0JnBI8aKDrSguRO61Bn8-mQHkZVTNE3BHkqM&response-content-disposition=attachment%3B%20filename%3Dmondo.obo&response-content-type=application%2Foctet-stream | `925a531c4633` | http://creativecommons.org/licenses/by/4.0/ |
| mp | Mammalian Phenotype Ontology | 15,430 | `http://purl.obolibrary.org/obo/mp/releases/2026-11-18/mp.obo` | 2026-12-05 22:57:13 | https://www.informatics.jax.org:443/downloads/reports/MPheno_OBO.ontology | `0ddebb807d9a` | https://creativecommons.org/licenses/by/4.0/ |
| nbo | Neuro Behavior Ontology | 934 | `releases/2023-07-04` | 2026-12-05 22:57:15 | https://raw.githubusercontent.com/obo-behavior/behavior-ontology/master/nbo.obo | `9714f4de9f7d` | https://creativecommons.org/licenses/by/3.0/ |
| nemo | Neural ElectroMagnetic Ontologies (missing) | 0 | `not stated` |  | https://bioportal.bioontology.org/ontologies/NEMO | `` | not stated |
| nidm | NIDM-Experiment terms | 225 | `not stated` | 2026-12-05 22:57:15 | https://raw.githubusercontent.com/incf-nidash/nidm-specs/master/nidm/nidm-experiment/terms/nidm-experiment.owl | `8090ddf0f022` | not stated |
| nifstd | NIF Standard ontology | 8,041 | `1.0` | 2026-12-05 22:57:32 | https://raw.githubusercontent.com/SciCrunch/NIF-Ontology/master/ttl/NIF-GrossAnatomy.ttl | `f3cff14e2db4` | not stated |
| oa | Web Annotation Vocabulary | 68 | `2016-11-12T21:28:11Z` | 2026-12-05 22:57:32 | https://www.w3.org/ns/oa | `f661e37d33bf` | not stated |
| obcs | Ontology of Biological and Clinical Statistics | 375 | `http://purl.obolibrary.org/obo/obcs/2023-12-08/obcs.owl` | 2026-12-05 22:57:33 | https://raw.githubusercontent.com/obcs/obcs/master/obcs.owl | `15c9fc46a03e` | http://creativecommons.org/licenses/by/4.0/ |
| obi | Ontology for Biomedical Investigations | 4,654 | `http://purl.obolibrary.org/obo/obi/2026-11-03/obi.owl` | 2026-12-05 22:57:37 | https://raw.githubusercontent.com/obi-ontology/obi/v2026-11-03/obi.owl | `467e12b47f5f` | http://creativecommons.org/licenses/by/4.0/ |
| odrl | Open Digital Rights Language | 232 | `2.2` | 2026-12-05 22:57:38 | https://www.w3.org/ns/odrl/2/ODRL22.ttl | `7895765e80d8` | https://www.w3.org/Consortium/Legal/2002/ipr-notice-20021231#Copyright/ |
| ogms | Ontology for General Medical Science | 118 | `http://purl.obolibrary.org/obo/ogms/2021-08-19/ogms.owl` | 2026-12-05 22:57:38 | https://raw.githubusercontent.com/OGMS/ogms/2021-08-19/ogms.owl | `e602524ec895` | http://creativecommons.org/licenses/by/4.0/ |
| om | Ontology of units of Measure 2.0 | 2,508 | `2.0.60` | 2026-12-05 22:57:40 | https://raw.githubusercontent.com/HajoRijgersberg/OM/master/om-2.0.rdf | `3b42141a2211` | https://creativecommons.org/licenses/by/4.0/ |
| openminds | openMINDS (types and properties) | 750 | `latest` | 2026-12-05 22:57:40 | https://raw.githubusercontent.com/openMetadataInitiative/openMINDS/main/vocab/types.json | `0de6a015b12a` | https://opensource.org/licenses/MIT |
| ore | OAI-ORE Terms | 12 | `not stated` | 2026-12-05 22:57:40 | https://www.openarchives.org/ore/1.0/terms | `b79aab5ebbb1` | http://creativecommons.org/licenses/by-sa/3.0/ |
| org | Organization Ontology | 46 | `0.8` | 2026-12-05 22:57:41 | https://www.w3.org/ns/org.ttl | `3e01f89a1747` | http://www.opendatacommons.org/licenses/pddl/1.0/ |
| pato | Phenotype And Trait Ontology | 2,847 | `http://purl.obolibrary.org/obo/pato/releases/2026-10-01/pato.obo` | 2026-12-05 22:57:41 | https://raw.githubusercontent.com/pato-ontology/pato/master/pato.obo | `951ca3dc2f08` | https://creativecommons.org/licenses/by/3.0/ |
| pav | PAV: Provenance, Authoring and Versioning | 31 | `http://purl.org/pav/2.3` | 2026-12-05 22:57:41 | http://pav-ontology.github.io/pav/pav.rdf | `b0a814e74b91` | http://www.apache.org/licenses/LICENSE-2.0 |
| premis | PREMIS 3 | 69 | `https://id.loc.gov/ontologies/premis-3-0-0` | 2026-12-05 22:57:41 | https://id.loc.gov/ontologies/premis-3-0-0.rdf | `5765230ca8d1` | not stated |
| prov | PROV-O | 96 | `http://www.w3.org/ns/prov-o-20130430` | 2026-12-05 22:57:41 | https://www.w3.org/ns/prov-o.ttl | `7d203989f67b` | not stated |
| qb | RDF Data Cube Vocabulary | 36 | `0.2` | 2026-12-05 22:57:41 | https://raw.githubusercontent.com/UKGovLD/publishing-statistical-data/master/specs/src/main/vocab/cube.ttl | `f2d67d381176` | http://www.opendatacommons.org/licenses/pddl/1.0/ |
| qudt | QUDT schema | 223 | `http://qudt.org/schema/qudt` | 2026-12-05 22:57:42 | https://qudt.org/schema/qudt/ | `805acda0ba42` | not stated |
| radlex | RadLex (missing) | 0 | `not stated` |  | https://bioportal.bioontology.org/ontologies/RADLEX | `` | not stated |
| rico | Records in Contexts Ontology (RiC-O) | 664 | `https://www.ica.org/standards/RiC/ontology/1.1` | 2026-12-05 22:57:43 | https://raw.githubusercontent.com/ICA-EGAD/RiC-O/master/ontology/current-version/RiC-O_1-1.rdf | `cf9afc4c0114` | https://creativecommons.org/licenses/by/4.0/ |
| ro | Relation Ontology | 764 | `http://purl.obolibrary.org/obo/ro/releases/2026-09-04/ro.owl` | 2026-12-05 22:57:44 | https://raw.githubusercontent.com/oborel/obo-relations/master/ro.owl | `9a3190d49564` | https://creativecommons.org/publicdomain/zero/1.0/ |
| schema | Schema.org | 3,023 | `not stated` | 2026-12-05 22:57:44 | https://schema.org/version/latest/schemaorg-current-https.ttl | `7f15ca89398c` | not stated |
| sio | Semanticscience Integrated Ontology | 1,797 | `http://semanticscience.org/ontology/sio/v1.62/sio-release.owl` | 2026-12-05 22:57:46 | https://raw.githubusercontent.com/micheldumontier/semanticscience/master/ontology/sio/release/sio-release.owl | `a7025c9bc510` | http://creativecommons.org/licenses/by/4.0/ |
| sioc | SIOC Core | 100 | `Revision: 1.36` | 2026-12-05 22:57:46 | http://rdfs.org/sioc/ns | `8935462c4a8a` | not stated |
| skos | Simple Knowledge Organization System | 32 | `not stated` | 2026-12-05 22:57:46 | https://www.w3.org/2009/08/skos-reference/skos.rdf | `e79633b8d056` | not stated |
| smashhitcore | smashHitCore | 171 | `http://ontologies.atb-bremen.de/202210/smashHitCore/` | 2026-12-05 22:57:47 | https://raw.githubusercontent.com/smashhiteu/smashHitCoreV1/main/ontologysmashHitCore.owl | `6baf7030d528` | https://creativecommons.org/licenses/by/4.0/ |
| so | Sequence types and features ontology | 2,620 | `2026-08-07` | 2026-12-05 22:57:47 | https://raw.githubusercontent.com/The-Sequence-Ontology/SO-Ontologies/master/Ontology_Files/so.obo | `22a8f3ec2b49` | not stated |
| sosa | Sensor, Observation, Sample, and Actuator | 37 | `not stated` | 2026-12-05 22:57:47 | https://www.w3.org/ns/sosa/sosa.ttl | `c70b0d1c843c` | http://www.opengeospatial.org/ogc/Software, http://www.w3.org/Consortium/Legal/2015/copyright-software-and-document |
| ssn | Semantic Sensor Network | 22 | `New modular version of the SSN ontology. 

This ontology was originally developed in 2009-2011 by the W3C Semantic Sensor Networks Incubator Group (SSN-XG). For more information on the group's activities see: http://www.w3.org/2005/Incubator/ssn/. The ontology was revised and modularized in 2015-2017 by the W3C/OGC Spatial Data on the Web Working Group, see: https://www.w3.org/2015/spatial/wiki/Semantic_Sensor_Network_Ontology. 

In particular, (a) the scope is extended to include actuation and sampling; (b) the core concepts and properties are factored out into the SOSA ontology. The SSN ontology imports SOSA and adds formal axiomatization consistent with the text definitions in SOSA, and adds classes and properties to accommodate the scope of the original SSN ontology. ` | 2026-12-05 22:57:47 | https://www.w3.org/ns/ssn/ssn.ttl | `184d86189191` | http://www.opengeospatial.org/ogc/Software, http://www.w3.org/Consortium/Legal/2015/copyright-software-and-document |
| stato | Statistics Ontology | 733 | `http://purl.obolibrary.org/obo/stato/releases/2026-04-20/stato.owl` | 2026-12-05 22:57:48 | https://raw.githubusercontent.com/ISA-tools/stato/dev/releases/latest_release/stato.owl | `7e8f945ee30c` | http://creativecommons.org/licenses/by/3.0/, http://creativecommons.org/licenses/by/4.0/ |
| time | OWL-Time | 95 | `http://www.w3.org/2006/time#2016` | 2026-12-05 22:57:48 | https://www.w3.org/2006/time.ttl | `251bd6970b0d` | https://creativecommons.org/licenses/by/4.0/ |
| uberon | Uberon multi-species anatomy ontology | 16,143 | `http://purl.obolibrary.org/obo/uberon/releases/2026-11-05/uberon-base.owl` | 2026-12-05 22:57:49 | https://release-assets.githubusercontent.com/github-production-release-asset/564599/91a6ddf2-2adb-4e09-84f6-f97e6b59e4e8?sp=r&sv=2018-11-09&sr=b&spr=https&se=2026-12-05T23%3A54%3A35Z&rscd=attachment%3B+filename%3Duberon-base.obo&rsct=application%2Foctet-stream&skoid=96c2d410-5711-43a1-aedd-ab1947aa7ab0&sktid=398a6654-997b-47e9-b12b-9515b896b4de&skt=2026-12-05T22%3A54%3A09Z&ske=2026-12-05T23%3A54%3A35Z&sks=b&skv=2018-11-09&sig=uCglqWTm%2BhV6Jf8m0zKhyaTqukxluzkSnIgsKJryX8c%3D&jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmVsZWFzZS1hc3NldHMuZ2l0aHVidXNlcmNvbnRlbnQuY29tIiwia2V5Ijoia2V5MSIsImV4cCI6MTc5NjUxMzI2OSwibmJmIjoxNzk2NTExNDY5LCJwYXRoIjoicmVsZWFzZWFzc2V0cHJvZHVjdGlvbi5ibG9iLmNvcmUud2luZG93cy5uZXQifQ.V33RBahqMMG62eVnV1o5gS4z3YV9AL_OOjv0qyq0XVE&response-content-disposition=attachment%3B%20filename%3Duberon-base.obo&response-content-type=application%2Foctet-stream | `0468b060be5b` | http://creativecommons.org/licenses/by/3.0/ |
| uo | Units of measurement ontology | 574 | `releases/2026-10-12` | 2026-12-05 22:57:50 | https://raw.githubusercontent.com/bio-ontology-research-group/unit-ontology/master/uo.obo | `ade7be5a5155` | https://creativecommons.org/licenses/by/4.0/ |
| vann | VANN: vocabulary for annotating vocabulary descriptions | 7 | `not stated` | 2026-12-05 22:57:51 | https://vocab.org/vann/vann-vocab-20100607.rdf | `cd314dbeebfd` | not stated |
| vcard | vCard Ontology | 146 | `Final` | 2026-12-05 22:57:51 | https://www.w3.org/2006/vcard/ns.ttl | `2442baf3d07d` | not stated |
| void | VoID: Vocabulary of Interlinked Datasets | 31 | `not stated` | 2026-12-05 22:57:51 | https://raw.githubusercontent.com/cygri/void/master/rdfs/void.ttl | `52f249226d82` | not stated |
| wbbt | C. elegans Gross Anatomy Ontology | 7,192 | `releases/2025-08-19` | 2026-12-05 22:57:52 | https://raw.githubusercontent.com/obophenotype/c-elegans-gross-anatomy-ontology/master/wbbt.obo | `4037264444d2` | http://creativecommons.org/licenses/by/4.0/ |
| zfa | Zebrafish Anatomy Ontology | 3,168 | `releases/2026-07-16` | 2026-12-05 22:57:52 | https://raw.githubusercontent.com/ZFIN/zebrafish-anatomical-ontology/master/zfa.obo | `ee378cb00699` | https://creativecommons.org/licenses/by/3.0/ |
<!-- provenance:end -->
