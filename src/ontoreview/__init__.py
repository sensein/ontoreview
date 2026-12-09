"""ontoreview: beautiful, self-contained documentation for OWL, RDFS, SKOS and LinkML models.

Quick start::

    import ontoreview
    ontoreview.build("ontology.ttl", out="docs/")
    ontoreview.terms.check_updates()          # the term database (see ontoreview.terms)
"""

__version__ = "1.0.11"

from . import (
    history,  # noqa: E402  (the app's run history: ontoreview.history.runs / rerun / export)
    terms,  # noqa: E402  (the term database: ontoreview.terms.add / search / check_updates / update / download)
)
from .api import (  # noqa: E402  (the app's other pages)
    cq_template,
    deploy,
    find_creators,
    find_references,
    interoperability,
    review,
)
from .build import BuildResult, build, build_single_file, check, export_docs  # noqa: E402
from .config import Config, load_config  # noqa: E402
from .diff import compare_files  # noqa: E402

__all__ = ["BuildResult", "Config", "build", "build_single_file", "check", "compare_files", "cq_template", "deploy",
           "export_docs", "find_creators", "find_references", "history", "interoperability", "load_config", "review",
           "terms", "__version__"]
