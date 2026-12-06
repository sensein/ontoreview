"""The Python API and the CLI cover what the app does (interoperability, fix review, references, ORCID,
deploy, run history, competency-question template, term database)."""

from __future__ import annotations

import json

import pytest
from typer.testing import CliRunner

import ontoreview
from ontoreview import ui_core
from ontoreview.cli import app


@pytest.fixture
def hist(tmp_path, monkeypatch):
    monkeypatch.setattr(ui_core, "HISTORY_FILE", tmp_path / "cfg" / "history.json")
    monkeypatch.setattr(ui_core, "EXPORT_DIR", tmp_path / "exports")
    return tmp_path


def test_api_lists_everything_the_app_does():
    for name in ("build", "build_single_file", "export_docs", "check", "compare_files", "interoperability",
                 "review", "find_references", "find_creators", "deploy", "cq_template", "history", "terms"):
        assert name in ontoreview.__all__ and hasattr(ontoreview, name), name
    for name in ("add", "remove", "search", "vocabularies", "catalog", "check_updates", "update", "download"):
        assert callable(getattr(ontoreview.terms, name)), name
    for name in ("runs", "get", "rerun", "export"):
        assert callable(getattr(ontoreview.history, name)), name


def test_interoperability_runs_only_cdi_and_si(monkeypatch, fixtures):
    import sys
    build_mod = sys.modules["ontoreview.build"]           # (ontoreview.build is also the function)
    seen = {}
    real = build_mod.check

    def spy(source, config=None, **kw):
        seen.update(kw)
        return real(source, config=config, **{**kw, "evaluation": {**kw["evaluation"], "cdi": "off", "si": "off"}})
    monkeypatch.setattr(build_mod, "check", spy)
    onto, report = ontoreview.interoperability(fixtures / "pizza.ttl", references=["ols:envo"], cdi_tau=0.6)
    ev = seen["evaluation"]
    assert ev["cdi_references"] == ["ols:envo"] and ev["cdi_tau"] == 0.6
    assert all(ev[k] == "off" for k in ("robot", "oops", "ontocheck", "iri_checks", "reasoner"))
    assert not report.findings                                      # built-in rules are not part of it


def test_review_is_a_fix_session(fixtures, tmp_path):
    src = tmp_path / "pizza.ttl"
    src.write_text((fixtures / "pizza.ttl").read_text())
    s = ontoreview.review(src)
    assert s.suggestions and hasattr(s, "accept") and hasattr(s, "write")


def test_lookups_and_template(monkeypatch, tmp_path):
    from ontoreview.fixes import orcid
    from ontoreview.quality_checks.cdi import repos
    monkeypatch.setattr(repos, "search_ontologies", lambda q, r, k, limit=15: [
        repos.RepoOntology("ols:envo", "envo", "Environment Ontology", "environments", "ols")])
    assert ontoreview.find_references("environment")[0]["spec"] == "ols:envo"
    monkeypatch.setattr(orcid, "search_orcid", lambda name, limit=5: [{"name": name, "orcid": "0000-0001"}])
    assert ontoreview.find_creators("Ada Lovelace")[0]["orcid"] == "0000-0001"
    assert ontoreview.cq_template(tmp_path / "cqs.yaml").is_file()
    r = CliRunner().invoke(app, ["references", "search", "environment"])
    assert r.exit_code == 0 and "ols:envo" in r.output
    r = CliRunner().invoke(app, ["creators", "search", "Ada Lovelace"])
    assert r.exit_code == 0 and "0000-0001" in r.output


def test_deploy_api_and_cli(monkeypatch, tmp_path):
    from ontoreview.publish import github
    calls = []

    def fake(site, remote, branch="main", **kw):
        calls.append((str(site), remote, branch, kw))
        return github.DeployResult(remote, branch, "https://me.github.io/onto/", "https://github.com/me/onto",
                                   commit="abcdef123456")
    monkeypatch.setattr(github, "deploy_site", fake)
    monkeypatch.setenv("GITHUB_TOKEN", "tok")
    res = ontoreview.deploy(tmp_path, "me/onto")
    assert res["pages_url"] == "https://me.github.io/onto/" and calls[0][3]["token"] == "tok"
    r = CliRunner().invoke(app, ["deploy", str(tmp_path), "me/onto", "--branch", "gh-pages"])
    assert r.exit_code == 0 and "me.github.io/onto" in r.output and calls[-1][2] == "gh-pages"


def test_history_api_and_cli(hist, fixtures):
    s = ui_core.Settings(source=str(fixtures / "pizza.ttl"), output=str(hist / "out" / "quality.json"), task="check",
                         robot="off", oops="off", ontocheck=False, iri_checks=False, cdi=False, si=False)
    first = ui_core.record_run(s, ui_core.run_task(s))
    runs = ontoreview.history.runs(task="check")
    assert [r["id"] for r in runs] == [first.id]
    assert ontoreview.history.get(first.id[:6])["source"].endswith("pizza.ttl")
    again = ontoreview.history.rerun(first.id)
    assert again["id"] != first.id and len(ontoreview.history.runs()) == 2
    out = ontoreview.history.export(first.id)
    assert out.is_file() and out.suffix in (".zip", ".json")     # a run folder becomes one .zip
    r = CliRunner().invoke(app, ["history", "list"])
    assert r.exit_code == 0 and first.id in r.output
    r = CliRunner().invoke(app, ["history", "show", first.id])
    assert r.exit_code == 0 and json.loads(r.output)["task"] == "check"
    r = CliRunner().invoke(app, ["history", "show", "nope"])
    assert r.exit_code == 2


def test_terms_cli_remove_and_cdi_runs(tmp_path):
    f = tmp_path / "v.ttl"
    f.write_text("""@prefix owl: <http://www.w3.org/2002/07/owl#> . <http://v.test/> a owl:Ontology .
                    <http://v.test/A> a owl:Class .""")
    ontoreview.terms.add(f)
    r = CliRunner().invoke(app, ["terms", "remove", "http://v.test/"])
    assert r.exit_code == 0 and "removed" in r.output
    assert CliRunner().invoke(app, ["terms", "remove", "http://v.test/"]).exit_code == 1
    assert CliRunner().invoke(app, ["terms", "runs", "--cdi"]).exit_code == 0
