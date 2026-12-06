"""The integration path for other sites, scripts and CI (README: "Integrate with other tools and sites"):
every command a service would call gives JSON it can rely on, and the Python API gives the same answers."""

from __future__ import annotations

import json
import shutil

import pytest
from typer.testing import CliRunner

import ontoreview
from ontoreview import ui_core
from ontoreview.cli import app

LOCAL = ["--only", "rules,iri", "--no-iri-network", "-f", "json", "--fail-on", "never"]


def run(*args):
    r = CliRunner().invoke(app, list(args))
    assert r.exit_code == 0, r.output
    return r.output


def as_json(*args):
    return json.loads(run(*args))


@pytest.fixture
def onto(tmp_path, fixtures):
    p = tmp_path / "pizza.ttl"
    shutil.copy(fixtures / "pizza.ttl", p)
    return p


@pytest.mark.real_iri
def test_evaluation_json_for_a_service(onto):
    d = as_json("evaluate", str(onto), *LOCAL)
    assert d["schema"] == "ontoreview.evaluation/1" and d["source"]["sha256"]
    assert {"tool", "source", "ontology", "evaluations", "summary", "issues", "settings", "report"} <= d.keys()
    assert d["evaluations"]["rules"]["status"] == "ran" and d["evaluations"]["oops"]["status"] == "off"
    assert all({"title", "severity", "found_by"} <= i.keys() for i in d["issues"])
    # the same through Python
    _, report = ontoreview.check(onto, evaluation={"robot": "off", "oops": "off", "ontocheck": "off",
                                                   "cdi": "off", "si": "off", "iri_network": False})
    assert {f.rule for f in report.findings} == {f["rule"] for f in d["report"]["findings"]}


def test_fix_workflow_json(onto, tmp_path):
    saved = tmp_path / "fixes.json"
    run("fix", "list", str(onto), "-o", str(saved))
    fixes = json.loads(saved.read_text())
    assert fixes["schema"] == "ontoreview.fixes/1" and fixes["suggestions"]
    res = as_json("fix", "apply", str(onto), "--from", str(saved), "--accept-safe", "--json")
    assert res["schema"] == "ontoreview.fix-result/1" and res["applied"] >= 1
    # Python: the same review
    review = ontoreview.review(onto)
    assert {s.id for s in review.suggestions} >= {s["id"] for s in fixes["suggestions"]}


def test_term_database_json(tmp_path, monkeypatch):
    from ontoreview.quality_checks.iri import maintenance
    groups = as_json("terms", "list", "--json")
    assert sum(g["where"] == "bundled" for g in groups) >= 90
    hits = as_json("terms", "search", "Person", "--json")
    assert hits and all({"iri", "labels", "types", "vocabulary"} <= h.keys() for h in hits)
    catalog = as_json("terms", "catalog", "--json")
    assert {e["placement"] for e in catalog} >= {"core", "large"}
    monkeypatch.setattr(maintenance, "check_updates", lambda db, **k: [
        {"id": "prov", "name": "PROV-O", "where": "bundled", "status": "unchanged", "version": None,
         "age_days": 1.0, "fetched_at": ""}])
    upd = as_json("terms", "update", "--check", "--json")
    assert upd == {"checked": [{"id": "prov", "name": "PROV-O", "where": "bundled", "status": "unchanged",
                                "version": None, "age_days": 1.0, "fetched_at": ""}], "updated": []}
    assert [h["iri"] for h in ontoreview.terms.search("Person", limit=50)] == [h["iri"] for h in hits[:50]]


def test_lookups_and_history_json(monkeypatch, tmp_path, onto):
    from ontoreview.fixes import orcid
    from ontoreview.quality_checks.cdi import repos
    monkeypatch.setattr(repos, "search_ontologies", lambda q, r, k, limit=15: [
        repos.RepoOntology("ols:envo", "envo", "Environment Ontology", "environments", "ols")])
    monkeypatch.setattr(orcid, "search_orcid", lambda name, limit=5: [{"name": name, "orcid": "0000-0001"}])
    assert as_json("references", "search", "environment", "--json")[0]["spec"] == "ols:envo"
    assert as_json("creators", "search", "Ada", "--json")[0]["orcid"] == "0000-0001"
    monkeypatch.setattr(ui_core, "HISTORY_FILE", tmp_path / "history.json")
    s = ui_core.Settings(source=str(onto), output=str(tmp_path / "q.json"), task="check", robot="off", oops="off",
                         ontocheck=False, iri_checks=False, cdi=False, si=False)
    entry = ui_core.record_run(s, ui_core.run_task(s))
    runs = as_json("history", "list", "--json")
    assert runs[0]["id"] == entry.id and runs == ontoreview.history.runs(limit=30)


def test_every_command_offers_help():
    for cmd in (["build"], ["check"], ["evaluate"], ["fix", "list"], ["fix", "apply"], ["diff"], ["export"],
                ["deploy"], ["history", "list"], ["history", "rerun"], ["terms", "search"], ["terms", "update"],
                ["terms", "download"], ["terms", "prune"], ["references", "search"], ["creators", "search"],
                ["cq-template"], ["init"], ["telemetry", "show"]):
        r = CliRunner().invoke(app, [*cmd, "--help"])
        assert r.exit_code == 0 and "Usage" in r.output, cmd
