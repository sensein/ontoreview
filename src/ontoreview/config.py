"""Configuration model.

Configuration is resolved from (lowest to highest priority):
defaults -> ``ontoreview.toml`` / ``[tool.ontoreview]`` in ``pyproject.toml`` -> explicit keyword/CLI overrides.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import rule_codes

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib


class AgentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    iri: str | None = None
    email: str | None = None
    affiliation: str | None = None


class MetadataOverrides(BaseModel):
    """Any field set here wins over what is extracted from the ontology."""

    model_config = ConfigDict(extra="forbid")
    title: str | None = None
    subtitle: str | None = None
    abstract: str | None = None
    description: str | None = None
    version_info: str | None = None
    version_iri: str | None = None
    prior_version: str | None = None
    issued: str | None = None
    modified: str | None = None
    created: str | None = None
    license: str | None = None
    license_label: str | None = None
    rights: str | None = None
    citation: str | None = None
    doi: str | None = None
    preferred_prefix: str | None = None
    preferred_namespace: str | None = None
    logo: str | None = None
    status: str | None = None
    homepage: str | None = None
    repository: str | None = None
    keywords: list[str] | None = None
    creators: list[AgentConfig] | None = None
    contributors: list[AgentConfig] | None = None
    publishers: list[AgentConfig] | None = None
    funders: list[AgentConfig] | None = None


class CustomSection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str
    file: str | None = None
    content: str | None = None
    position: Literal["before-terms", "after-terms"] = "before-terms"
    id: str | None = None


class SectionToggles(BaseModel):
    model_config = ConfigDict(extra="forbid")
    introduction: bool = True
    metadata: bool = True
    overview: bool = True
    graph: bool = True
    namespaces: bool = True
    terms: bool = True
    competency_questions: bool = True
    changelog: bool = True
    quality: bool = True
    provenance: bool = True
    citation: bool = True
    serializations: bool = True


class UIConfig(BaseModel):
    """Presentation options for the generated site."""

    model_config = ConfigDict(extra="forbid")
    term_index: Literal["sidebar", "section", "both", "none"] = Field(
        "sidebar", description="Where the list of terms appears: as a sub-hierarchy in the sidebar, "
                               "as an 'Index of terms' section, both, or nowhere")
    sidebar_expanded: bool = Field(False, description="Open the sidebar term lists by default")
    sidebar_term_limit: int = Field(600, description="Kinds with more terms get no sidebar sub-list")
    section_numbers: bool = True
    font: Literal["serif", "sans"] = "serif"
    accent: str | None = Field(None, description="Link colour, e.g. '#1d4f91'")
    width: Literal["normal", "wide"] = "wide"
    graph_notation: Literal["vowl", "uml"] = Field(
        "vowl", description="Figure notation: 'vowl' (WebVOWL-style circles) or 'uml' (class boxes)")
    graph_layout: Literal["auto", "hierarchy", "force", "concentric"] = Field(
        "auto", description="'auto' = force for VOWL, hierarchy for UML")
    graph_property_edges: bool | Literal["auto"] = Field(
        True, description="Show object-property edges: true (default), false, or auto (only while the "
                          "figure is small); the reader can toggle them in the figure")
    graph_individuals: bool = Field(
        True, description="Show named individuals (e.g. enum values) linked to their class by rdf:type")
    graph_top_levels: int = Field(2, description="Levels shown initially for large hierarchies")
    section_order: list[str] = Field(default_factory=list, description="Section ids in display order; "
                                     "'terms' (or 'reference') stands for all term sections")


class EvaluationConfig(BaseModel):
    """External evaluators shown in the quality report."""

    model_config = ConfigDict(extra="forbid")
    oops: Literal["auto", "on", "off"] = Field(
        "auto", description="OOPS! pitfall scanner web service (uploads the ontology to "
                            "https://oops.linkeddata.es): auto = run alongside ROBOT, leaving out the pitfalls ROBOT "
                            "covers (full catalogue when ROBOT cannot run); on = always the full catalogue; off = never")
    oops_timeout: int = Field(90, description="Seconds to wait for the OOPS! web service")
    oops_endpoint: str | None = Field(None, description="OOPS! REST endpoint (default https://oops.linkeddata.es/rest)")
    robot: Literal["auto", "on", "off"] = Field(
        "auto", description="Run `robot report` (local robot, else Docker). auto = run, falling back to OOPS! "
                            "when unavailable; on = same, and report an error if unavailable; off = never")
    robot_path: str | None = Field(None, description="A local `robot` executable (optional; Docker is used otherwise)")
    robot_image: str = Field("obolibrary/robot", description="Docker image used to run ROBOT")
    robot_profile: str | None = Field(None, description="Custom ROBOT report profile (TSV)")
    reasoner: Literal["hermit", "elk", "off"] = Field(
        "hermit", description="Logical consistency check with an OWL reasoner via `robot reason` (needs ROBOT): "
                              "hermit = full OWL 2 DL, elk = fast, OWL 2 EL only, off = skip")
    reasoner_timeout: int = Field(600, description="Seconds before the reasoner is stopped")
    ontocheck: Literal["on", "off"] = Field("on", description="OntoCheck quality metrics (labeling, structure, "
                                                              "accessibility, naming); runs locally")
    ontocheck_network: bool = Field(True, description="Let OntoCheck contact SPARQL endpoints / RDF dump URLs "
                                                      "declared in the ontology")
    ontocheck_search: str | None = Field(None, description="Search term for OntoCheck's searchClass metric")
    iri_checks: Literal["on", "off"] = Field("on", description="IRI checks: syntax, ontology header, ontology-IRI "
                                                               "resolution, external-term validation")
    iri_network: bool = Field(True, description="Allow network lookups (OLS, BioPortal, downloads, resolving the "
                                                "ontology IRI); off = bundled and cached SQLite only")
    iri_repositories: bool = Field(True, description="Ask OLS / BioPortal (BIOPORTAL_API_KEY) for terms not in SQLite")
    iri_resolve: bool = Field(True, description="Check that the ontology IRI returns RDF describing this ontology")
    iri_refresh: bool = Field(False, description="Ignore cached snapshots and look terms up again")
    iri_local_namespaces: list[str] = Field(default_factory=list, description="Extra namespaces owned by this "
                                                                              "ontology (not checked as external)")
    iri_catalog: str | None = Field(None, description="Custom ontology catalog JSON (default: the bundled one)")
    iri_db: str | None = Field(None, description="Writable SQLite database (default: the user cache folder)")
    iri_timeout: float = Field(20, description="Seconds per network connect/read")
    iri_max_mb: float = Field(50, description="Maximum download size per document, MiB")
    iri_budget: float = Field(120, description="Total seconds for network lookups per run")
    iri_cache_days: float = Field(30, description="Cached and bundled entries older than this are refreshed "
                                                  "when online (stale ones are flagged); 0 = never expire")
    reuse_online: bool = Field(True, description="Missed reuse (OR029): also search OLS / BioPortal by label when "
                                                 "the network is allowed; off = term database only (deterministic)")
    reuse_wikidata: bool = Field(True, description="Missed reuse (OR029): also look the label up in Wikidata and offer "
                                                   "a skos:exactMatch link (never a finding on its own)")
    reuse_budget: float = Field(60, description="Total seconds for OR029's online label searches per run "
                                                "(searches are cached for iri_cache_days)")
    term_db_auto_update: bool = Field(False, description="In the app, also refresh outdated vocabularies in the "
                                                         "background (otherwise: Term database › Check for updates)")
    term_db_large: bool = Field(False, description="Opt-in: the app downloads the large OBO vocabularies (NCBITaxon, "
                                                   "PR, ChEBI, NCIT; about 3 GB on disk) in the background when they "
                                                   "are missing. Off: only Term database > Updates > Download")

    cdi: Literal["on", "off"] = Field("on", description="Cross-domain interoperability score: alignment with "
                                                         "reference ontologies from other domains and generality "
                                                         "of class definitions")
    cdi_references: list[str] = Field(
        default_factory=lambda: ["ols"],
        description="Reference ontologies: files or URLs (RDF, or SSSOM .tsv mappings), 'ols' / 'bioportal' "
                    "(discover candidates), 'ols:envo,chebi' / 'bioportal:NCIT' (named ones), and other "
                    "OLS / OntoPortal services as 'ols@https://…/api' or 'ontoportal:AGROVOC@https://…'")
    cdi_term_db: bool = Field(True, description="Use the term database (bundled vocabularies and your cache) as "
                                                "the first reference source; user-provided references are saved "
                                                "to it, and every run is recorded there")
    cdi_domains: list[str] = Field(default_factory=list, description="The ontology's own domain(s); discovered "
                                                                     "ontologies from the same domain are left out")
    cdi_exclude: list[str] = Field(default_factory=list, description="Reference ontology ids to leave out, e.g. ols:ncit")
    cdi_namespace: list[str] = Field(default_factory=list, description="IRI prefix(es) of the ontology's own "
                                                                       "entities (default: the detected namespace)")
    cdi_classes_only: bool = Field(False, description="Score classes only (default: classes and object/datatype "
                                                      "properties)")
    cdi_top_n: int = Field(10, ge=0, description="Discovered reference ontologies kept (N)")
    cdi_tau: float = Field(0.5, ge=0, le=1, description="τ: minimum correspondence strength that counts")
    cdi_c_lex: float = Field(0.9, ge=0, le=1, description="c_lex: confidence of a lexical match")
    cdi_rho_sub: float = Field(0.8, gt=0, le=1, description="ρ_sub: weight of subsumption (⊑/⊒) correspondences")
    cdi_gamma: float = Field(0.8, gt=0, le=1, description="γ: discount per hierarchy step")
    cdi_k_max: int = Field(3, ge=0, description="k_max: hierarchy steps followed for inferred correspondences")
    cdi_beta: float = Field(1.0, gt=0, description="β: >1 favours alignment, <1 favours generality")
    cdi_theta: float = Field(0.5, ge=0, le=1, description="θ: CDI at or above this counts as interoperable")
    cdi_model: str = Field("facebook/bart-large-mnli", description="Zero-shot NLI model for definition generality "
                                                                    "(needs `pip install 'ontoreview[cdi]'`)")
    cdi_generality: bool = Field(True, description="Score definition generality with the language model; "
                                                   "off = alignment only")
    cdi_ontoaligner: Literal["off", "fuzzy", "sbert"] = Field(
        "sbert", description="Also match file and URL references with OntoAligner: sbert = sentence embeddings "
                             "(model downloaded automatically on first use), fuzzy = string similarity, off = "
                             "asserted and lexical matches only. Needs ontoreview[cdi]; skipped with a note otherwise")
    cdi_sbert_model: str = Field("all-MiniLM-L6-v2", description="Sentence-embedding model for the SBERT matcher "
                                                                 "(Hugging Face id)")
    cdi_hf_token: str | None = Field(None, repr=False, description="Optional Hugging Face token for downloading the "
                                                                   "language models (higher rate limits, gated models); "
                                                                   "default: HF_TOKEN")
    cdi_ontoaligner_threshold: float = Field(0.8, ge=0, le=1, description="Minimum OntoAligner score")
    cdi_api_keys: dict[str, str] = Field(
        default_factory=dict, repr=False,
        description="Optional API keys: 'bioportal' for BioPortal, 'ontoportal' for any other OntoPortal service, "
                    "or 'bioportal@host' for one service. A key avoids shared rate limits; OntoPortal services "
                    "need one. Default: BIOPORTAL_API_KEY / ONTOPORTAL_API_KEY. OLS needs no key")
    cdi_timeout: float = Field(30, description="Seconds per repository request")
    cdi_budget: float = Field(600, description="Total seconds for repository lookups per run")

    si: Literal["on", "off"] = Field("on", description="Scientific interoperability: in how many scientific domains "
                                                       "(OECD fields of science), other than the ontology's own, it is "
                                                       "interoperable. Reuses the cross-domain run and its reference "
                                                       "ontologies (cdi_references); upper-level ontologies are ignored")
    si_references: list[str] = Field(default_factory=list, description="Reference ontologies for scientific "
                                                                       "interoperability, in the same forms as "
                                                                       "cdi_references (files, SSSOM, 'ols', 'ols:envo', "
                                                                       "'bioportal:NCIT', …). Empty: the cross-domain "
                                                                       "references, from the same run")
    si_home_domain: str | None = Field(None, description="The ontology's own scientific domain D: an OECD field code "
                                                         "(e.g. '1.2') or name (e.g. 'Computer and information "
                                                         "sciences'). Default: classify the ontology's title and "
                                                         "description with the language model")
    si_theta_s: float = Field(0.3, ge=0, le=1, description="θ_s: CDI with one domain at or above this counts the "
                                                           "domain as covered")
    si_classifier: bool = Field(True, description="Assign scientific domains to reference ontologies without "
                                                  "repository metadata by classifying their title and description "
                                                  "(zero-shot, the generality model); off = metadata and si_domain_map "
                                                  "only")
    si_p_min: float = Field(0.15, ge=0, le=1, description="Minimum classifier probability to assign a domain")
    si_domain_map: dict[str, list[str]] = Field(
        default_factory=dict, description="Your domain for a reference ontology, overriding metadata and the "
                                          "classifier: ontology id -> OECD field codes or names, e.g. "
                                          "{'ols:emi' = ['1.5']}")
    si_upper_ontologies: list[str] = Field(default_factory=list, description="More upper-level ontology ids to "
                                                                             "ignore, besides BFO, COB, RO, DOLCE/DUL, "
                                                                             "GFO, SUMO and gUFO")
    si_upper_namespaces: list[str] = Field(default_factory=list, description="More upper-level IRI namespaces whose "
                                                                             "correspondences are ignored")

    @field_validator("si_home_domain")
    @classmethod
    def _fos_code(cls, v):
        if v in (None, ""):
            return None
        from .quality_checks.cdi.si import resolve_fos
        return resolve_fos(v)

    @field_validator("si_domain_map", mode="before")
    @classmethod
    def _fos_map(cls, v):
        from .quality_checks.cdi.si import resolve_fos
        if not isinstance(v, dict):
            return v
        return {str(k): [resolve_fos(x) for x in (vals if isinstance(vals, (list, tuple)) else str(vals).split(";"))
                         if str(x).strip()] for k, vals in v.items()}

    @field_validator("oops", "robot", "ontocheck", "iri_checks", "cdi", "si", mode="before")
    @classmethod
    def _bool_to_mode(cls, v):
        # older configs used oops = true / false
        return {True: "on", False: "off"}.get(v, v) if isinstance(v, bool) else v


AI_SOURCES = ("ollama", "hf", "api")


class AIConfig(BaseModel):
    """AI suggestions for fixes (definitions, descriptions, refinements). Off by default; nothing is
    applied without the user's acceptance."""

    model_config = ConfigDict(extra="forbid")
    enabled: bool = Field(True, description="Draft and refine text (definitions, descriptions) with a language model; "
                                            "drafts are applied only when the user accepts them")
    priority: list[Literal["hf", "ollama", "api"]] = Field(
        default_factory=lambda: ["ollama", "hf", "api"],
        description="Sources in the order they are tried; unavailable ones are skipped. ollama = a local Ollama "
                    "server (its installed models are used), hf = a local model from Hugging Face (downloaded on first "
                    "use), api = a provider with an API key")
    hf_model: str = Field("Qwen/Qwen3.5-4B", description="Hugging Face model (open source, runs on this computer; "
                                                         "Qwen/Qwen3.5-2B on small machines)")
    ollama_model: str = Field("qwen3.5:4b", description="Ollama model")
    ollama_url: str = Field("http://localhost:11434", description="Ollama server")
    api_provider: Literal["openai", "anthropic", "openrouter", "gemini", "mistral", "groq", "custom"] = "openai"
    api_base_url: str = Field("", description="OpenAI-compatible base URL (preset per provider; set for custom)")
    api_model: str = Field("", description="Model id at the provider, e.g. gpt-4o-mini or claude-sonnet-4-5")
    api_key: str | None = Field(None, repr=False, description="API key; default: the provider's environment "
                                                              "variable (OPENAI_API_KEY, ANTHROPIC_API_KEY, …)")
    timeout: float = Field(120, description="Seconds per request")


class ChecksConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    disable: list[str] = Field(default_factory=list)
    severity: dict[str, Literal["error", "warning", "info"]] = Field(default_factory=dict)

    @field_validator("disable", mode="before")
    @classmethod
    def _rule_codes(cls, v):
        """Built-in rules are ORnnn; the old OBnnn codes still work (DECISIONS.md D-055)."""
        if isinstance(v, (list, tuple)):
            _note_legacy(v)
            return [rule_codes.canonical(x) for x in v]
        return v

    @field_validator("severity", mode="before")
    @classmethod
    def _severity_codes(cls, v):
        if isinstance(v, dict):
            _note_legacy(v)
            return {rule_codes.canonical(k): x for k, x in v.items()}
        return v


_LEGACY_NOTED: set[str] = set()


def _note_legacy(codes) -> None:
    """Log once per code that an old OBnnn code was used (the config is validated more than once)."""
    old = sorted({c for c in codes if rule_codes.is_legacy(c)} - _LEGACY_NOTED)
    _LEGACY_NOTED.update(old)
    if old:
        logging.getLogger("ontoreview").warning(
            "Rule codes %s are now %s (OB → OR); the old codes still work.",
            ", ".join(old), ", ".join(rule_codes.canonical(c) for c in old))


class Config(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Input
    source: str | None = None
    format: str | None = None
    load_imports: bool = False
    direct_imports_only: bool = False
    imports: dict[str, str] = Field(default_factory=dict, description="IRI -> local file")
    catalog: str | None = None
    include_imported: bool = False

    # Content selection
    include_individuals: bool = True
    include_annotation_properties: bool = True
    include_used_annotation_properties: bool = Field(
        True, description="Also list annotation properties the ontology uses but does not declare "
                          "(e.g. skos:definition, dcterms:creator, rdfs:label)")
    include_external: bool = True
    reason: bool = False
    label_properties: list[str] = Field(default_factory=list, description="Extra label properties (CURIE/IRI), highest priority")
    definition_properties: list[str] = Field(default_factory=list, description="Extra definition properties (CURIE/IRI)")

    # Output
    output: str = "docs"
    layout: Literal["single", "multi"] = "single"
    deploy_files: bool = Field(True, description="Also write a deployment kit in the output folder: DEPLOY.md, "
                                                 "Dockerfile + docker-compose.yml, deploy/nginx.conf, a local preview "
                                                 "script and a GitHub Pages workflow (.github/workflows/pages.yml)")
    deploy_branch: str = Field("main", description="Branch the GitHub Pages workflow publishes from")
    standalone: bool = Field(True, description="Also write standalone.html in the output folder: the whole "
                                               "documentation in one file (CSS, JS, data and downloads inlined)")
    languages: list[str] = Field(default_factory=lambda: ["en"])
    base_url: str | None = None
    theme: str | None = None
    custom_css: str | None = None
    head_html: str | None = None
    sections: SectionToggles = Field(default_factory=SectionToggles)
    ui: UIConfig = Field(default_factory=UIConfig)
    introduction: str | None = Field(None, description="Markdown file or text for the introduction")
    custom_sections: list[CustomSection] = Field(default_factory=list)

    # Competency questions (YAML / JSON / CSV / TSV / XLSX)
    competency_questions: list[str] = Field(default_factory=list)
    cq_example_data: list[str] = Field(default_factory=list, description=(
        "Instance data (RDF files) loaded with the ontology for every competency question, in addition to the "
        "example_data named inside the competency-questions files"))

    # Changelog
    previous_version: str | None = Field(None, description="File/URL of the previous release")

    # Publishing
    serializations: list[str] = Field(default_factory=lambda: ["ttl", "owl", "jsonld", "nt"])
    serialization_basename: str = "ontology"
    conneg: bool = True
    rewrite_base: str = "/"

    # Machine-readable docs for LLMs and agents: llms.txt, llms-full.txt, *.md, ontology.json
    llm: bool = True

    # Extensibility
    plugins: list[str] = Field(default_factory=list)
    checks: ChecksConfig = Field(default_factory=ChecksConfig)
    ai: AIConfig = Field(default_factory=AIConfig)
    require_metadata: bool = Field(
        default_factory=lambda: os.environ.get("ONTOREVIEW_REQUIRE_METADATA", "1") != "0",
        description="Do not generate docs while the title, description, license or creators are missing (from the "
                    "ontology or [metadata]); fix them first (ontoreview fix, or the app's review step)")
    evaluation: EvaluationConfig = Field(default_factory=EvaluationConfig)
    metadata: MetadataOverrides = Field(default_factory=MetadataOverrides)

    # Internal: directory the config was loaded from (relative paths resolve against it)
    root: str = Field(".", exclude=True)

    def resolve(self, path: str | None) -> Path | None:
        if path is None:
            return None
        p = Path(path)
        return p if p.is_absolute() else Path(self.root) / p


def _deep_merge(base: dict[str, Any], extra: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for k, v in extra.items():
        if v is None:
            continue
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def find_config_file(start: Path) -> Path | None:
    for name in ("ontoreview.toml", ".ontoreview.toml"):
        p = start / name
        if p.is_file():
            return p
    pp = start / "pyproject.toml"
    if pp.is_file():
        data = tomllib.loads(pp.read_text("utf-8"))
        if "ontoreview" in data.get("tool", {}):
            return pp
    return None


def load_config(path: str | Path | None = None, **overrides: Any) -> Config:
    """Load configuration from ``path`` (or auto-discover in cwd) and apply overrides."""
    data: dict[str, Any] = {}
    root = Path.cwd()
    cfg_path = Path(path) if path else find_config_file(Path.cwd())
    if cfg_path is not None:
        raw = tomllib.loads(cfg_path.read_text("utf-8"))
        if cfg_path.name == "pyproject.toml":
            raw = raw.get("tool", {}).get("ontoreview", {})
        data = raw
        root = cfg_path.parent.resolve()
    data = _deep_merge(data, overrides)
    data["root"] = str(root)
    return Config.model_validate(data)


CONFIG_TEMPLATE = """# OntoReview project configuration — https://github.com/CAIRNepal/ontoreview
# Keep this file next to your ontology. `ontoreview build`, `ontoreview check`, CI and the app all read it,
# so everyone gets the same documentation. Paths are relative to this file.

source = "{source}"
output = "docs"
layout = "single"           # "single" (one page) or "multi" (one page per section)
languages = ["en"]          # first one is the default; others are built under /<lang>/
# base_url = "https://w3id.org/my-ontology"   # where the docs will be published
# previous_version = "releases/1.0.0.ttl"     # enables the changelog
# competency_questions = ["cq.yaml"]
# cq_example_data = ["examples/data.ttl"]   # instance data for every competency question
# introduction = "docs/intro.md"
# custom_css = "docs/custom.css"
# reason = true             # show inferred superclasses (pip install 'ontoreview[reason]')

serializations = ["ttl", "owl", "jsonld", "nt"]

[sections]
graph = true
quality = true
changelog = true

[checks]
disable = []                # e.g. ["OR019"]

[evaluation]
robot = "auto"              # ROBOT via a local robot or Docker: "auto" | "on" | "off"
oops = "auto"               # OOPS! web service (uploads the ontology): "auto" (complements ROBOT) | "on" (full) | "off"
reasoner = "hermit"         # logical consistency via ROBOT: "hermit" | "elk" (fast, OWL 2 EL only) | "off"
ontocheck = "on"            # OntoCheck metrics (labeling, structural, accessibility, naming): "on" | "off"
# ontocheck_network = false # don't contact SPARQL endpoints / dump URLs declared in the ontology
# ontocheck_search = "Pizza"  # term for OntoCheck's searchClass metric
iri_checks = "on"           # IRI syntax, header, resolution and external-term validation: "on" | "off"
# iri_network = false       # bundled + cached SQLite only (no OLS/BioPortal/downloads)
# iri_local_namespaces = ["https://example.org/my-ontology#"]
# iri_cache_days = 30       # refresh cached / bundled vocabulary entries older than this (0 = never)

# Metadata found in the ontology is used automatically; anything here overrides it.
[metadata]
# title = "My Ontology"
# license = "https://creativecommons.org/licenses/by/4.0/"

# [[custom_sections]]
# title = "Examples"
# file = "docs/examples.md"
# position = "after-terms"
"""


def validate_config_text(text: str, root: str | Path | None = None) -> list[str]:
    """Problems in an ontoreview.toml's text (empty list when it is valid)."""
    from pydantic import ValidationError

    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        return [f"TOML syntax: {e}"]
    try:
        Config.model_validate({**data, "root": str(root or Path.cwd())})
    except ValidationError as e:
        return [f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}" for err in e.errors()]
    return []
