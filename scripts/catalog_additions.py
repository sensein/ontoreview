"""One-off: add the default term-database vocabularies (default_term_database.md) to ontologies.json.

    uv run python scripts/catalog_additions.py

Idempotent: entries are merged by id; existing entries keep their fields unless given here.
"""

from __future__ import annotations

import json
from pathlib import Path

CATALOG = Path(__file__).resolve().parent.parent / "src" / "ontoreview" / "data" / "iri" / "ontologies.json"
OBO = "http://purl.obolibrary.org/obo/"
P = "https://purl.obolibrary.org/obo/"


def obo(id_, name, domain, prefix=None, fmt="obo", url=None, **kw):
    prefix = prefix or id_.upper()
    return dict(id=id_, name=name, domain=domain, ontology_iri=f"{OBO}{id_}.owl", term_namespace=f"{OBO}{prefix}_",
                download_url=url or f"{P}{id_}.{ 'obo' if fmt == 'obo' else 'owl'}", format=fmt,
                source_url=f"https://obofoundry.org/ontology/{id_}.html", iri_evidence="OBO registry PURL",
                identifier_kind="ontology_iri", **kw)


def rdf(id_, name, domain, onto, ns, url, source, **kw):
    return dict(id=id_, name=name, domain=domain, ontology_iri=onto, term_namespace=ns, download_url=url,
                format=kw.pop("format", "rdf"), source_url=source, iri_evidence=kw.pop("evidence", "Publisher"),
                identifier_kind="ontology_iri", **kw)


CORE = [
    # IRI_Debug repository
    rdf("dcterms", "DCMI Metadata Terms", "Metadata", "http://purl.org/dc/terms/", "http://purl.org/dc/terms/",
        "https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_terms.ttl",
        "https://www.dublincore.org/specifications/dublin-core/dcmi-terms/"),
    rdf("dce", "Dublin Core Metadata Element Set 1.1", "Metadata", "http://purl.org/dc/elements/1.1/",
        "http://purl.org/dc/elements/1.1/",
        "https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_elements.ttl",
        "https://www.dublincore.org/specifications/dublin-core/dcmi-terms/"),
    rdf("dctype", "DCMI Type Vocabulary", "Metadata", "http://purl.org/dc/dcmitype/", "http://purl.org/dc/dcmitype/",
        "https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_type.ttl",
        "https://www.dublincore.org/specifications/dublin-core/dcmi-terms/"),
    rdf("foaf", "Friend of a Friend", "People and agents", "http://xmlns.com/foaf/0.1/", "http://xmlns.com/foaf/0.1/",
        "http://xmlns.com/foaf/spec/index.rdf", "http://xmlns.com/foaf/spec/"),
    rdf("vann", "VANN: vocabulary for annotating vocabulary descriptions", "Vocabulary annotation",
        "http://purl.org/vocab/vann/", "http://purl.org/vocab/vann/",
        "https://vocab.org/vann/vann-vocab-20100607.rdf", "https://vocab.org/vann/"),
    rdf("schema", "Schema.org", "General web", "https://schema.org/", "https://schema.org/",
        "https://schema.org/version/latest/schemaorg-current-https.ttl", "https://schema.org/docs/developers.html"),
    rdf("geo", "WGS84 Geo Positioning", "Geospatial", "http://www.w3.org/2003/01/geo/wgs84_pos#",
        "http://www.w3.org/2003/01/geo/wgs84_pos#", "https://www.w3.org/2003/01/geo/wgs84_pos.rdf",
        "https://www.w3.org/2003/01/geo/"),
    rdf("gsp", "OGC GeoSPARQL", "Geospatial", "http://www.opengis.net/ont/geosparql",
        "http://www.opengis.net/ont/geosparql#", "https://schemas.opengis.net/geosparql/1.0/geosparql_vocab_all.rdf",
        "https://www.ogc.org/standard/geosparql/"),
    rdf("gr", "GoodRelations", "E-commerce", "http://purl.org/goodrelations/v1", "http://purl.org/goodrelations/v1#",
        "http://www.heppnetz.de/ontologies/goodrelations/v1.owl", "http://www.heppnetz.de/projects/goodrelations/"),
    rdf("event", "Event Ontology", "Events", "http://purl.org/NET/c4dm/event.owl", "http://purl.org/NET/c4dm/event.owl#",
        "https://motools.sourceforge.net/event/event.rdf", "https://motools.sourceforge.net/event/event.html"),
    rdf("bibo", "Bibliographic Ontology", "Bibliography", "http://purl.org/ontology/bibo/",
        "http://purl.org/ontology/bibo/", "https://www.dublincore.org/specifications/bibo/bibo/bibo.ttl",
        "https://www.dublincore.org/specifications/bibo/"),
    rdf("adms", "Asset Description Metadata Schema", "Metadata", "http://www.w3.org/ns/adms",
        "http://www.w3.org/ns/adms#", "https://www.w3.org/ns/adms.ttl", "https://www.w3.org/TR/vocab-adms/"),
    rdf("sioc", "SIOC Core", "Online communities", "http://rdfs.org/sioc/ns#", "http://rdfs.org/sioc/ns#",
        "http://rdfs.org/sioc/ns", "http://rdfs.org/sioc/spec/"),
    rdf("dbo", "DBpedia Ontology", "General", "http://dbpedia.org/ontology/", "http://dbpedia.org/ontology/",
        "https://raw.githubusercontent.com/dbpedia/extraction-framework/master/ontology.owl",
        "https://www.dbpedia.org/resources/ontology/"),
    obo("obi", "Ontology for Biomedical Investigations", "Biomedical investigations", fmt="obo"),
    # upper level, FAIR metadata, units
    rdf("bfo2020", "Basic Formal Ontology 2020", "Upper level", "http://purl.obolibrary.org/obo/bfo/2020/bfo-core.ttl",
        f"{OBO}BFO_", "https://purl.obolibrary.org/obo/bfo/2020/bfo-core.ttl", "https://basic-formal-ontology.org/"),
    obo("cob", "Core Ontology for Biology and Biomedicine", "Upper level (biology)", fmt="rdf"),
    rdf("dul", "DOLCE+DnS Ultralite", "Upper level", "http://www.ontologydesignpatterns.org/ont/dul/DUL.owl",
        "http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#", "http://www.ontologydesignpatterns.org/ont/dul/DUL.owl",
        "http://www.ontologydesignpatterns.org/ont/dul/DUL.owl"),
    rdf("gufo", "gUFO: a lightweight implementation of UFO", "Upper level", "http://purl.org/nemo/gufo#",
        "http://purl.org/nemo/gufo#", "https://nemo-ufes.github.io/gufo/gufo.ttl", "https://nemo-ufes.github.io/gufo/"),
    rdf("void", "VoID: Vocabulary of Interlinked Datasets", "Dataset description", "http://rdfs.org/ns/void",
        "http://rdfs.org/ns/void#", "https://raw.githubusercontent.com/cygri/void/master/rdfs/void.ttl",
        "https://www.w3.org/TR/void/"),
    rdf("pav", "PAV: Provenance, Authoring and Versioning", "Authoring and versioning", "http://purl.org/pav/",
        "http://purl.org/pav/", "http://pav-ontology.github.io/pav/pav.rdf", "https://pav-ontology.github.io/pav/"),
    rdf("vcard", "vCard Ontology", "Contacts", "http://www.w3.org/2006/vcard/ns", "http://www.w3.org/2006/vcard/ns#",
        "https://www.w3.org/2006/vcard/ns.ttl", "https://www.w3.org/TR/vcard-rdf/"),
    rdf("locn", "ISA Core Location Vocabulary", "Location", "http://www.w3.org/ns/locn", "http://www.w3.org/ns/locn#",
        "https://www.w3.org/ns/locn.ttl", "https://semiceu.github.io/Core-Location-Vocabulary/"),
    rdf("om", "Ontology of units of Measure 2.0", "Units", "http://www.ontology-of-units-of-measure.org/resource/om-2",
        "http://www.ontology-of-units-of-measure.org/resource/om-2/",
        "https://raw.githubusercontent.com/HajoRijgersberg/OM/master/om-2.0.rdf",
        "https://github.com/HajoRijgersberg/OM"),
    rdf("qudt", "QUDT schema", "Units", "http://qudt.org/schema/qudt/", "http://qudt.org/schema/qudt/",
        "https://qudt.org/schema/qudt/", "https://qudt.org/"),
    # small biomedical
    obo("stato", "Statistics Ontology", "Statistics", fmt="rdf"),
    obo("sio_", "", ""),  # placeholder removed below
    rdf("sio", "Semanticscience Integrated Ontology", "General biomedical",
        "http://semanticscience.org/ontology/sio.owl", "http://semanticscience.org/resource/SIO_",
        "http://semanticscience.org/ontology/sio.owl", "https://github.com/MaastrichtU-IDS/semanticscience"),
    rdf("edam", "EDAM", "Bioinformatics data, formats and operations", "http://edamontology.org",
        "http://edamontology.org/", "https://edamontology.org/EDAM.owl", "https://edamontology.org/"),
    rdf("biolink", "Biolink Model", "Knowledge graphs", "https://w3id.org/biolink/biolink-model",
        "https://w3id.org/biolink/vocab/", "https://w3id.org/biolink/biolink-model.owl.ttl",
        "https://biolink.github.io/biolink-model/"),
    obo("ogms", "Ontology for General Medical Science", "Clinical core", fmt="rdf"),
    obo("duo", "Data Use Ontology", "Consent and data sharing", fmt="rdf"),
    obo("geno", "Genotype Ontology", "Genetics", fmt="rdf"),
    # neuroscience
    rdf("mba", "Allen Mouse Brain Atlas ontology", "Brain structures", "https://purl.brain-bican.org/ontology/mbao/mbao.owl",
        "https://purl.brain-bican.org/ontology/mbao/MBA_",
        "https://raw.githubusercontent.com/brain-bican/mouse_brain_atlas_ontology/main/mbao.owl",
        "https://github.com/brain-bican/mouse_brain_atlas_ontology"),
    rdf("hba", "Allen Human Brain Atlas ontology", "Brain structures", "https://purl.brain-bican.org/ontology/hbao/hbao.owl",
        "https://purl.brain-bican.org/ontology/hbao/HBA_",
        "https://raw.githubusercontent.com/brain-bican/human_brain_atlas_ontology/main/hbao.owl",
        "https://github.com/brain-bican/human_brain_atlas_ontology"),
    rdf("dhba", "Allen Developing Human Brain Atlas ontology", "Brain structures",
        "https://purl.brain-bican.org/ontology/dhbao/dhbao.owl", "https://purl.brain-bican.org/ontology/dhbao/DHBA_",
        "https://raw.githubusercontent.com/brain-bican/developing_human_brain_atlas_ontology/main/dhbao.owl",
        "https://github.com/brain-bican/developing_human_brain_atlas_ontology"),
    rdf("dmba", "Allen Developing Mouse Brain Atlas ontology", "Brain structures",
        "https://purl.brain-bican.org/ontology/dmbao/dmbao.owl", "https://purl.brain-bican.org/ontology/dmbao/DMBA_",
        "https://raw.githubusercontent.com/brain-bican/developing_mouse_brain_atlas_ontology/main/dmbao.owl",
        "https://github.com/brain-bican/developing_mouse_brain_atlas_ontology"),
    obo("nbo", "Neuro Behavior Ontology", "Behaviour"),
    rdf("nifstd", "NIF Standard ontology", "Neuroscience", "http://ontology.neuinfo.org/NIF/ttl/nif.ttl",
        "http://uri.neuinfo.org/nif/nifstd/", "http://ontology.neuinfo.org/NIF/ttl/nif.ttl",
        "https://github.com/SciCrunch/NIF-Ontology"),
    rdf("nidm", "NIDM-Experiment terms", "Neuroimaging provenance", "http://purl.org/nidash/nidm#",
        "http://purl.org/nidash/nidm#",
        "https://raw.githubusercontent.com/incf-nidash/nidm-specs/master/nidm/nidm-experiment/terms/nidm-experiment.owl",
        "https://github.com/incf-nidash/nidm-specs",
        mirror_urls=["https://raw.githubusercontent.com/incf-nidash/nidm-specs/master/nidm/nidm-results/terms/nidm-results.owl"]),
    obo("mf", "Mental Functioning Ontology", "Mental function", fmt="rdf"),
    obo("mfoem", "Emotion Ontology", "Emotion", fmt="rdf"),
    obo("mfomd", "Mental Disease Ontology", "Mental disease", fmt="rdf"),
    obo("ado", "Alzheimer's Disease Ontology", "Neurodegeneration", fmt="rdf"),
    dict(id="nemo", name="Neural ElectroMagnetic Ontologies", domain="EEG / MEG", ontology_iri="http://purl.bioontology.org/NEMO/ontology/NEMO.owl",
         term_namespace="http://purl.bioontology.org/NEMO/ontology/NEMO.owl#", format="bioportal", bioportal="NEMO",
         source_url="https://bioportal.bioontology.org/ontologies/NEMO", iri_evidence="BioPortal", identifier_kind="ontology_iri"),
    obo("zfa", "Zebrafish Anatomy Ontology", "Model organism anatomy"),
    rdf("cogat", "Cognitive Atlas", "Cognitive tasks and concepts", "http://www.cognitiveatlas.org/ontology/cogat.owl",
        "http://www.cognitiveatlas.org/ontology/cogat.owl#",
        "https://raw.githubusercontent.com/CognitiveAtlas/cogat-ontology/master/ontology/cogat.v2.owl",
        "https://www.cognitiveatlas.org/"),
    obo("fbbt", "Drosophila Anatomy Ontology", "Model organism anatomy"),
    obo("wbbt", "C. elegans Gross Anatomy Ontology", "Model organism anatomy"),
    obo("emapa", "Mouse Developmental Anatomy Ontology", "Model organism anatomy"),
    dict(id="dcm", name="DICOM Controlled Terminology", domain="Imaging", ontology_iri="http://dicom.nema.org/resources/ontology/DCM",
         term_namespace="http://dicom.nema.org/resources/ontology/DCM/", format="bioportal", bioportal="DCM",
         source_url="https://bioportal.bioontology.org/ontologies/DCM", iri_evidence="BioPortal", identifier_kind="ontology_iri"),
    dict(id="radlex", name="RadLex", domain="Radiology", ontology_iri="http://www.radlex.org/RID/",
         term_namespace="http://www.radlex.org/RID/", format="bioportal", bioportal="RADLEX",
         source_url="https://bioportal.bioontology.org/ontologies/RADLEX", iri_evidence="BioPortal", identifier_kind="ontology_iri"),
    dict(id="openminds", name="openMINDS (types and properties)", domain="EBRAINS metadata",
         ontology_iri="https://openminds.om-i.org/", term_namespace="https://openminds.om-i.org/", format="openminds",
         openminds_vocab="https://raw.githubusercontent.com/openMetadataInitiative/openMINDS/main/vocab",
         download_url="https://raw.githubusercontent.com/openMetadataInitiative/openMINDS/main/vocab/types.json",
         licenses=["https://opensource.org/licenses/MIT"],
         source_url="https://openminds-documentation.readthedocs.io/", iri_evidence="openMINDS vocab", identifier_kind="namespace"),
    # biomedical
    obo("maxo", "Medical Action Ontology", "Clinical actions"),
    obo("obcs", "Ontology of Biological and Clinical Statistics", "Clinical statistics", fmt="rdf"),
    obo("mp", "Mammalian Phenotype Ontology", "Phenotype"),
    obo("efo", "Experimental Factor Ontology", "Experimental variables", url="https://www.ebi.ac.uk/efo/efo.obo",
        obo_idspaces={"EFO": "http://www.ebi.ac.uk/efo/EFO_"}),
    obo("bto", "BRENDA Tissue Ontology", "Tissues"),
    obo("ico", "Informed Consent Ontology", "Biomedical consent", fmt="rdf"),
    # privacy
    rdf("dpv", "Data Privacy Vocabulary (OWL)", "Privacy and data protection", "https://w3id.org/dpv/owl",
        "https://w3id.org/dpv/owl#", "https://w3id.org/dpv/owl", "https://w3id.org/dpv"),
    rdf("dpv-gdpr", "DPV EU-GDPR extension (OWL)", "GDPR", "https://w3id.org/dpv/legal/eu/gdpr/owl",
        "https://w3id.org/dpv/legal/eu/gdpr/owl#", "https://w3id.org/dpv/legal/eu/gdpr/owl", "https://w3id.org/dpv/legal/eu/gdpr"),
    rdf("dpv-pd", "DPV Personal Data extension (OWL)", "Personal data", "https://w3id.org/dpv/pd/owl",
        "https://w3id.org/dpv/pd/owl#", "https://w3id.org/dpv/pd/owl", "https://w3id.org/dpv/pd"),
    rdf("dpv-tech", "DPV Technology extension (OWL)", "Technology and security", "https://w3id.org/dpv/tech/owl",
        "https://w3id.org/dpv/tech/owl#", "https://w3id.org/dpv/tech/owl", "https://w3id.org/dpv/tech"),
    rdf("gconsent", "GConsent", "GDPR consent", "https://w3id.org/GConsent", "https://w3id.org/GConsent#",
        "https://raw.githubusercontent.com/coolharsh55/GConsent/master/gconsent.ttl", "https://github.com/coolharsh55/GConsent"),
    rdf("smashhitcore", "smashHitCore", "Consent and contracts", "http://ontologies.atb-bremen.de/smashHitCore",
        "http://ontologies.atb-bremen.de/smashHitCore#",
        "https://raw.githubusercontent.com/smashhiteu/smashHitCoreV1/main/ontologysmashHitCore.owl",
        "https://github.com/smashhiteu/smashHitCoreV1"),
    rdf("gdprov", "GDPRov", "GDPR provenance", "https://w3id.org/GDPRov", "https://w3id.org/GDPRov#",
        "https://raw.githubusercontent.com/coolharsh55/GDPRov/master/gdprov.ttl", "https://github.com/coolharsh55/GDPRov"),
    rdf("gdprtext", "GDPRtEXT", "GDPR text", "http://purl.org/adaptcentre/ontologies/GDPRtEXT",
        "http://purl.org/adaptcentre/ontologies/GDPRtEXT#",
        "https://raw.githubusercontent.com/coolharsh55/GDPRtEXT/master/gdpr.ttl", "https://github.com/coolharsh55/GDPRtEXT"),
    # cultural heritage
    rdf("crm", "CIDOC Conceptual Reference Model (CIDOC CRM) 7.1.3", "Cultural heritage", "http://www.cidoc-crm.org/cidoc-crm/",
        "http://www.cidoc-crm.org/cidoc-crm/", "https://cidoc-crm.org/rdfs/7.1.3/CIDOC_CRM_v7.1.3.rdf",
        "https://cidoc-crm.org/"),
    rdf("crmdig", "CRMdig 5.0", "Digitisation provenance", "http://www.ics.forth.gr/isl/CRMdig/",
        "http://www.ics.forth.gr/isl/CRMdig/", "https://www.cidoc-crm.org/extensions/crmdig/rdfs/5.0/CRMdig_v5.0.rdf",
        "https://cidoc-crm.org/crmdig"),
    rdf("crmsci", "CRMsci 3.2", "Scientific observation", "http://www.cidoc-crm.org/extensions/crmsci/",
        "http://www.cidoc-crm.org/extensions/crmsci/", "https://cidoc-crm.org/extensions/crmsci/rdfs/3.2/CRMsci_v3.2.rdf",
        "https://cidoc-crm.org/crmsci"),
    rdf("crmarchaeo", "CRMarchaeo 2.1.1", "Archaeology", "http://www.cidoc-crm.org/extensions/crmarchaeo/",
        "http://www.cidoc-crm.org/extensions/crmarchaeo/",
        "https://cidoc-crm.org/extensions/crmarchaeo/owl/2.1.1/CRMarchaeo_v2.1.1.owl", "https://cidoc-crm.org/crmarchaeo"),
    rdf("lrmoo", "LRMoo 1.0", "Bibliographic works", "http://iflastandards.info/ns/lrm/lrmoo/",
        "http://iflastandards.info/ns/lrm/lrmoo/", "https://cidoc-crm.org/extensions/lrmoo/owl/1.0/LRMoo_v1.0.owl",
        "https://cidoc-crm.org/lrmoo"),
    rdf("edm", "Europeana Data Model", "Aggregated heritage metadata", "http://www.europeana.eu/schemas/edm/",
        "http://www.europeana.eu/schemas/edm/",
        "https://raw.githubusercontent.com/europeana/metis-schema/develop/src/main/resources/rdf_examples/edm.owl",
        "https://pro.europeana.eu/page/edm-documentation"),
    rdf("rico", "Records in Contexts Ontology (RiC-O)", "Archives", "https://www.ica.org/standards/RiC/ontology",
        "https://www.ica.org/standards/RiC/ontology#",
        "https://raw.githubusercontent.com/ICA-EGAD/RiC-O/master/ontology/current-version/RiC-O_1-1.rdf",
        "https://www.ica.org/standards/RiC/ontology"),
    rdf("bibframe", "BIBFRAME 2", "Library cataloguing", "http://id.loc.gov/ontologies/bibframe/",
        "http://id.loc.gov/ontologies/bibframe/", "https://id.loc.gov/ontologies/bibframe.rdf",
        "https://www.loc.gov/bibframe/"),
    rdf("premis", "PREMIS 3", "Digital preservation", "http://www.loc.gov/premis/rdf/v3/", "http://www.loc.gov/premis/rdf/v3/",
        "https://id.loc.gov/ontologies/premis-3-0-0.rdf", "https://id.loc.gov/ontologies/premis-3-0-0.html"),
    rdf("oa", "Web Annotation Vocabulary", "Annotation", "http://www.w3.org/ns/oa#", "http://www.w3.org/ns/oa#",
        "https://www.w3.org/ns/oa", "https://www.w3.org/TR/annotation-vocab/"),
    rdf("ore", "OAI-ORE Terms", "Aggregations", "http://www.openarchives.org/ore/terms/",
        "http://www.openarchives.org/ore/terms/", "https://www.openarchives.org/ore/1.0/terms",
        "https://www.openarchives.org/ore/1.0/vocabulary"),
    rdf("arco", "ArCo (Italian cultural heritage)", "Cultural property", "https://w3id.org/arco/ontology/arco",
        "https://w3id.org/arco/ontology/arco/",
        "https://raw.githubusercontent.com/ICCD-MiBACT/ArCo/master/ArCo-release/ontologie/arco/arco.owl",
        "https://github.com/ICCD-MiBACT/ArCo"),
]
CORE = [e for e in CORE if e["id"] != "sio_"]

# existing catalog entries that become part of the core bundle, with the format/URL to use
EXISTING_CORE = {
    "bfo": {}, "ro": {}, "iao": {}, "obi": {}, "pato": {"format": "obo", "download_url": f"{P}pato.obo"},
    "eco": {"format": "obo", "download_url": f"{P}eco.obo"}, "uo": {"format": "obo", "download_url": f"{P}uo.obo"},
    "uberon": {"format": "obo", "download_url": f"{P}uberon/uberon-base.obo"},
    "cl": {"format": "obo", "download_url": f"{P}cl/cl-base.obo"},
    "doid": {"format": "obo", "download_url": f"{P}doid.obo"}, "so": {"format": "obo", "download_url": f"{P}so.obo"},
    "hp": {"format": "obo", "download_url": f"{P}hp.obo"}, "mondo": {"format": "obo", "download_url": f"{P}mondo.obo"},
    "go": {"format": "obo", "download_url": f"{P}go/go-basic.obo"},
}
LARGE = {
    # chebi_lite: id, name and obsolete flag only (what the term database stores), 55 MB instead of 274 MB;
    # EBI serves both at about 80 KB/s
    "chebi": {"format": "obo", "download_url": "https://ftp.ebi.ac.uk/pub/databases/chebi/ontology/chebi_lite.obo",
              "mirror_urls": [f"{P}chebi.obo"]},
    "ncbitaxon": {"format": "obo", "download_url": f"{P}ncbitaxon.obo"},
    "ncit": dict(obo("ncit", "NCI Thesaurus OBO Edition", "Clinical and cancer research")),
    "pr": dict(obo("pr", "Protein Ontology", "Proteins")),
}
NIF = "https://raw.githubusercontent.com/SciCrunch/NIF-Ontology/master/ttl/"
# namespace corrections and multi-namespace / multi-file vocabularies (found by checking the built bundle)
PATCHES = {
    "efo": {"term_namespace": "http://www.ebi.ac.uk/efo/EFO_"},
    "fbbt": {"term_namespace": f"{OBO}FBbt_"}, "wbbt": {"term_namespace": f"{OBO}WBbt_"},
    "gdprtext": {"term_namespace": "http://purl.org/adaptcentre/resources/GDPRtEXT#",
                 "namespaces": ["http://purl.org/adaptcentre/ontologies/GDPRtEXT#"]},
    "crmdig": {"term_namespace": "http://www.cidoc-crm.org/extensions/crmdig/",
               "namespaces": ["http://www.ics.forth.gr/isl/CRMdig/"]},
    "arco": {"namespaces": ["https://w3id.org/arco/ontology/"]},
    "nifstd": {"download_url": f"{NIF}NIF-GrossAnatomy.ttl",
               "parts": [f"{NIF}{m}.ttl" for m in ("NIF-Cell", "NIF-Subcellular", "NIF-Function", "NIF-Dysfunction",
                                                     "NIF-Investigation", "NIF-Quality", "NIF-Molecule",
                                                     "NIF-Chemical", "NIF-Resource", "NIF-Scientific-Discipline")],
               "namespaces": ["http://uri.neuinfo.org/nif/nifstd/", "http://uri.interlex.org/"]},
}
# corrected download URLs of entries that were already bundled
URL_FIXES = {"qb": "https://raw.githubusercontent.com/UKGovLD/publishing-statistical-data/master/specs/src/main/vocab/cube.ttl"}
ALREADY_BUNDLED = ["prov", "sosa", "ssn", "time", "skos", "org", "dcat", "dqv", "odrl", "qb"]


def main() -> None:
    data = json.loads(CATALOG.read_text())
    by_id = {e["id"]: e for e in data["ontologies"]}
    for e in CORE:
        if e["id"] in by_id and e["id"] in EXISTING_CORE:
            continue
        by_id[e["id"]] = {**by_id.get(e["id"], {}), **e}
    for id_, upd in EXISTING_CORE.items():
        by_id[id_].update(upd)
    for id_, upd in LARGE.items():
        by_id[id_] = {**by_id.get(id_, {}), **upd}
    for id_, patch in PATCHES.items():
        by_id[id_].update(patch)
    for id_, url in URL_FIXES.items():
        by_id[id_]["download_url"] = url
    for id_, e in by_id.items():
        e["placement"] = ("large" if id_ in LARGE else
                          "core" if id_ in ALREADY_BUNDLED or id_ in EXISTING_CORE or any(c["id"] == id_ for c in CORE)
                          else "catalog")
        e.setdefault("format", "rdf")
    data["ontologies"] = sorted(by_id.values(), key=lambda e: e["id"])
    data["description"] = ("Catalogued vocabularies. placement: core = bundled term database; large = optional "
                           "download into the user's cache (`ontoreview terms download --large`); catalog = known, "
                           "fetched on demand. Identifiers are not a certification of ontology quality.")
    CATALOG.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    counts: dict[str, int] = {}
    for e in data["ontologies"]:
        counts[e["placement"]] = counts.get(e["placement"], 0) + 1
    print(counts)


if __name__ == "__main__":
    main()
