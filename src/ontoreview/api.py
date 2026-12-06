"""What the app does, from Python: the functions behind its pages that are not documentation builds.

    import ontoreview

    onto, report = ontoreview.interoperability("onto.ttl", references=["ols:envo", "ref.ttl"])
    review = ontoreview.review("onto.ttl")            # suggested fixes: accept / reject / write a new version
    ontoreview.find_references("soil")                 # reference ontologies in OLS (or BioPortal)
    ontoreview.find_creators("Ada Lovelace")           # ORCID iDs for a creator name
    ontoreview.deploy("docs/", "https://github.com/me/onto")   # publish a website with GitHub Pages
    ontoreview.cq_template("cqs.yaml")                 # a starter competency-questions file
    ontoreview.history.runs()                          # the app's run history (see ontoreview.history)

Builds, checks and comparisons are :func:`ontoreview.build`, :func:`~ontoreview.build_single_file`,
:func:`~ontoreview.export_docs`, :func:`~ontoreview.check` and :func:`~ontoreview.compare_files`; the term
database is :mod:`ontoreview.terms`.
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from .telemetry import api as _api

INTEROP_ONLY = {"robot": "off", "oops": "off", "ontocheck": "off", "iri_checks": "off", "reasoner": "off"}


@_api("interoperability")
def interoperability(source: str | Path, *, references: list[str] | None = None,
                     si_references: list[str] | None = None, config=None, **evaluation):
    """Cross-domain (CDI) and scientific (SI) interoperability only, as on the app's Interoperability page.

    ``references`` are CDI references (``ols``, ``ols:envo``, ``bioportal:NCIT``, a file or URL);
    ``si_references`` the SI ones; other keyword arguments are ``[evaluation]`` settings (e.g.
    ``cdi_tau=0.6``). Returns ``(ontology, report)``; ``report.external`` holds the CDI and SI results.
    """
    from .build import check
    from .ui_core import interop_only

    ev = {**INTEROP_ONLY, "cdi": "on", **evaluation}
    if references is not None:
        ev["cdi_references"] = list(references)
    if si_references is not None:
        ev["si_references"] = list(si_references)
    onto, report = check(source, config=config, evaluation=ev)
    interop_only(report)
    return onto, report


@_api("review")
def review(source: str | Path, config=None, **overrides):
    """The fix review: a :class:`~ontoreview.fixes.FixSession` with every suggestion for ``source``.

    ``session.suggestions`` lists them; ``session.accept(id, option=…, values=…, text=…)``,
    ``session.reject(id)`` and ``session.accept_safe()`` choose; ``session.write()`` writes the revised
    version (``a-v1.ttl``), its patch and its record. The original file is never changed.
    """
    from .fixes import FixSession
    return FixSession(source, config, **overrides)


@_api("find_references")
def find_references(query: str, repository: str = "ols", *, api_key: str = "", limit: int = 15) -> list[dict]:
    """Reference ontologies in OLS (``repository="ols"``) or BioPortal (``"bioportal"``, needs ``api_key`` or
    ``BIOPORTAL_API_KEY``) whose id, title or description match ``query``. Each ``spec`` (e.g. ``ols:envo``)
    can be passed to :func:`interoperability` as a reference."""
    import os

    from .quality_checks.cdi.repos import search_ontologies
    key = api_key or os.environ.get("BIOPORTAL_API_KEY", "")
    return [asdict(r) for r in search_ontologies(query, repository, key, limit=limit)]


@_api("find_creators")
def find_creators(name: str, limit: int = 5) -> list[dict]:
    """ORCID records for a person's name (name, ORCID iD, institution), as the creator form suggests them."""
    from .fixes.orcid import search_orcid
    return search_orcid(name, limit=limit)


@_api("deploy")
def deploy(site: str | Path, remote: str, branch: str = "main", *, message: str | None = None,
           token: str | None = None, create: bool = False, private: bool = False,
           enable_pages: bool = True) -> dict:
    """Publish a website build with GitHub Pages: push ``site`` to the GitHub repository ``remote``.

    Uses your git login, or ``token`` (else ``GITHUB_TOKEN``); ``create`` makes the repository if it does
    not exist (needs a token). Returns the Pages URL, the commit and notes."""
    import os

    from .publish.github import deploy_site
    res = deploy_site(site, remote, branch, message=message, enable_pages=enable_pages,
                      token=token or os.environ.get("GITHUB_TOKEN"), create=create, private=private)
    return asdict(res)


@_api("cq_template")
def cq_template(path: str | Path) -> Path:
    """Write a starter competency-questions file (format from the extension: .yaml, .csv, .tsv or .xlsx)."""
    from .cq import write_template
    return write_template(path)


__all__ = ["cq_template", "deploy", "find_creators", "find_references", "interoperability", "review"]
