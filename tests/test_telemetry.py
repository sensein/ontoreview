"""Telemetry: what is sent, the mandatory / optional split, offline outbox, one event per run."""

from __future__ import annotations

import json
import re

import pytest

from ontoreview import telemetry
from ontoreview.config import Config

REAL_IS_CI = telemetry.is_ci
REAL_DISABLED = telemetry.disabled_reason
CI_ENV = ("CI", "GITHUB_ACTIONS", "GITLAB_CI", "JENKINS_URL", "BUILDKITE", "CIRCLECI", "TRAVIS", "TF_BUILD",
          "BITBUCKET_BUILD_NUMBER", "TEAMCITY_VERSION", "CODEBUILD_BUILD_ID", "DRONE", "APPVEYOR")


class FakeClient:
    def __init__(self, online: bool = True):
        self.online = online
        self.sent: list[dict] = []

    def capture(self, event, **kw):
        if not self.online:
            telemetry._on_error(ConnectionError("offline"), [kw])
            return None
        self.sent.append({"event": event, **kw})
        return kw.get("uuid")


@pytest.fixture
def tel(monkeypatch, tmp_path):
    """Telemetry switched on, with a fake PostHog client; returns the client."""
    client = FakeClient()
    monkeypatch.setattr(telemetry, "STATE_FILE", tmp_path / "telemetry.json")
    monkeypatch.setattr(telemetry, "disabled_reason", lambda: None)
    monkeypatch.setattr(telemetry, "_get_client", lambda: client)
    monkeypatch.setattr(telemetry, "_kick", telemetry._drain)          # send synchronously in tests
    monkeypatch.setattr(telemetry, "_sample", True)
    monkeypatch.setattr(telemetry, "_ID", None)
    monkeypatch.setattr(telemetry, "is_ci", lambda: False)
    monkeypatch.setattr(telemetry, "is_docker", lambda: False)
    monkeypatch.setattr(telemetry, "_BASE", None)
    monkeypatch.delenv("ONTOREVIEW_TELEMETRY_DETAILS", raising=False)
    return client


def runs(client):
    return [m for m in client.sent if m["event"] == "run_completed"]


def test_key_is_assembled_at_run_time():
    key = telemetry._key()
    assert key.startswith("phc_") and len(key) == 48
    assert key not in (telemetry.__file__ and open(telemetry.__file__, encoding="utf-8").read())


def test_off_in_tests_and_with_do_not_track(monkeypatch):
    assert not telemetry.enabled()
    monkeypatch.setattr(telemetry, "__version__", "1.0.0")
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setenv("ONTOREVIEW_TELEMETRY", "on")
    monkeypatch.setenv("DO_NOT_TRACK", "1")
    assert telemetry.disabled_reason() == "DO_NOT_TRACK is set"
    assert telemetry.track("run_completed", {"command": "build"}) is None


def test_one_event_per_run_with_mandatory_and_optional(tel):
    cfg = Config()
    with telemetry.run("check", flags=["--no-oops"]):
        telemetry.note_evaluations(cfg, [])
        with telemetry.run("nested"):               # nested runs do not send their own event
            pass
    [ev] = runs(tel)
    p = ev["properties"]
    assert p["command"] == "check" and p["outcome"] == "ok"
    assert {"robot", "iri", "cdi", "si"} <= set(p["checks_run"])
    assert p["check_status"]["robot"] == "skipped"
    assert p["flags_used"] == ["--no-oops"] and p["mode"] in ("cli", "headless")
    assert p["$process_person_profile"] is False and ev["uuid"] and ev["timestamp"]
    # first event of a new install also sends install_first_seen, once
    assert [m["event"] for m in tel.sent].count("install_first_seen") == 1


def test_optional_details_off_keeps_mandatory_only(tel):
    telemetry.set_details(False)
    with telemetry.run("build", flags=["--reason"]):
        telemetry.note_evaluations(Config(), [])
    p = runs(tel)[0]["properties"]
    assert "checks_run" in p and "command" in p
    assert not [k for k in p if telemetry.TIERS.get(k) == "optional"]


def test_env_switch_turns_details_off(tel, monkeypatch):
    monkeypatch.setenv("ONTOREVIEW_TELEMETRY_DETAILS", "0")
    with telemetry.run("build", flags=["--reason"]):
        pass
    assert "flags_used" not in runs(tel)[0]["properties"]


def test_failures_and_exit_codes(tel):
    with pytest.raises(ValueError), telemetry.run("build"):
        raise ValueError("secret path /home/me/onto.ttl")
    with pytest.raises(SystemExit), telemetry.run("check"):
        raise SystemExit(1)
    a, b = (m["properties"] for m in runs(tel))
    assert a["outcome"] == "failed" and a["error_class"] == "ValueError"
    assert "/home/me" not in json.dumps(a)
    assert b["outcome"] == "nonzero_exit" and b["exit_code"] == 1


def test_real_check_sends_no_content(tel, fixtures):
    from ontoreview.build import check

    with telemetry.run("check"):
        check(fixtures / "pizza.ttl")
    p = runs(tel)[0]["properties"]
    assert p["ontology_format"] == "ttl" and p["classes"] != "0" and "rules" in p["checks_run"]
    assert set(p) - {"$process_person_profile"} <= set(telemetry.TIERS)
    blob = json.dumps(p)
    assert "pizza" not in blob.lower() and str(fixtures) not in blob and "http" not in blob


def test_offline_events_are_kept_and_sent_later(tel):
    tel.online = False
    with telemetry.run("build"):
        pass
    assert tel.sent == [] and telemetry.pending() == 2          # install_first_seen + run_completed
    tel.online = True
    telemetry._drain()
    assert telemetry.pending() == 0
    assert [m["event"] for m in tel.sent] == ["install_first_seen", "run_completed"]
    assert len({m["uuid"] for m in tel.sent}) == 2              # PostHog de-duplicates on these


def test_daily_cap(tel, monkeypatch):
    monkeypatch.setattr(telemetry, "DAILY_CAP", 3)
    for _ in range(5):
        with telemetry.run("build"):
            pass
    assert len(tel.sent) == 3
    assert json.loads(telemetry.STATE_FILE.read_text())["capped"] == 3   # 1 first_seen + 2 runs, 3 dropped


def test_ci_does_not_count_as_new_install(tel, monkeypatch):
    monkeypatch.setattr(telemetry, "is_ci", lambda: True)
    with telemetry.run("check"):
        pass
    assert [m["event"] for m in tel.sent] == ["run_completed"]
    assert runs(tel)[0]["properties"]["sample_rate"] == telemetry.CI_SAMPLE


def test_same_user_same_id(tel, tmp_path, monkeypatch):
    first = telemetry.install_id()
    telemetry.STATE_FILE.unlink()                               # settings deleted / reinstalled
    monkeypatch.setattr(telemetry, "_ID", None)
    assert telemetry.install_id() == first
    assert re.fullmatch(r"[0-9a-f-]{36}", first)


def test_ui_session_counts(tel):
    telemetry.start_session()
    telemetry.note_page("build")
    telemetry.note_page("build")
    telemetry.note_settings_tab("telemetry")
    with telemetry.run("build", surface="ontoreview-ui", task="site"):
        pass
    telemetry.end_session()
    assert [m["event"] for m in tel.sent].count("app_opened") == 1
    s = [m for m in tel.sent if m["event"] == "ui_session"][0]["properties"]
    assert s["tasks_run_count"] == 1 and s["pages_visited"] == {"build": 2} and s["mode"] == "ui"


@pytest.mark.parametrize("argv,cmd", [(["build", "a.ttl"], "build"), (["terms", "search", "x"], "terms search"),
                                       (["--help"], None), ([], None), (["build", "--help"], None)])
def test_cli_command(argv, cmd):
    assert telemetry.cli_command(argv) == cmd


def test_cli_flags_never_values():
    assert telemetry.cli_flags(["build", "/secret/a.ttl", "--robot=off", "--base-url", "https://x"]) == \
        ["--base-url", "--robot"]


def test_buckets():
    assert [telemetry.bucket(n) for n in (0, 5, 150, 1500, 20000)] == ["0", "1-100", "100-1k", "1k-10k", "10k+"]
    assert telemetry.model_family("Qwen/Qwen3.5-4B") == "qwen" and telemetry.model_family("my-model") == "other"


def test_spec_is_consistent():
    names = [p.name for p in telemetry.SPEC]
    assert len(names) == len(set(names))
    for must in ("install_id", "$geoip_country_code", "mode", "command", "checks_run", "outcome"):
        assert telemetry.TIERS[must] == "mandatory"


def test_full_opt_out_is_saved_and_discards_the_outbox(tel, monkeypatch):
    tel.online = False
    with telemetry.run("build"):
        pass
    assert telemetry.pending() == 2
    telemetry.set_enabled(False)
    assert telemetry.pending() == 0
    monkeypatch.setattr(telemetry, "disabled_reason", REAL_DISABLED)
    assert telemetry.disabled_reason().startswith("switched off")
    assert telemetry.track("run_completed", {"command": "build"}) is None
    telemetry.set_enabled(True)
    assert not (telemetry.disabled_reason() or "").startswith("switched off")


@pytest.fixture
def github(monkeypatch):
    for v in CI_ENV:
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setattr(telemetry, "is_ci", REAL_IS_CI)
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY_ID", "123456")
    monkeypatch.setenv("GITHUB_REPOSITORY", "someone/private-repo")
    monkeypatch.setenv("GITHUB_EVENT_NAME", "pull_request")
    monkeypatch.setenv("RUNNER_ENVIRONMENT", "github-hosted")
    monkeypatch.setenv("ONTOREVIEW_WORKFLOW", "ontoreview-init")


def test_github_actions_is_recorded_and_counted_per_repository(tel, github, monkeypatch):
    with telemetry.run("check"):
        pass
    [ev] = runs(tel)
    p = ev["properties"]
    assert p["is_ci"] is True and p["ci_provider"] == "github_actions" and p["ci_workflow"] == "ontoreview-init"
    assert p["ci_event"] == "pull_request" and p["ci_runner"] == "github-hosted"
    blob = json.dumps(ev, default=str)
    assert "private-repo" not in blob and "123456" not in blob
    first = ev["distinct_id"]
    assert first == telemetry.ci_project_id() != telemetry.install_id()     # one id per repository
    monkeypatch.setenv("GITHUB_REPOSITORY_ID", "999")
    assert telemetry.ci_project_id() != first
    assert [m["event"] for m in tel.sent] == ["run_completed"]               # runners are not new installs


def test_other_ci_providers(monkeypatch):
    for v in CI_ENV:
        monkeypatch.delenv(v, raising=False)
    assert telemetry.ci_provider() is None and telemetry.ci_props() == {}
    monkeypatch.setenv("GITLAB_CI", "true")
    assert telemetry.ci_provider() == "gitlab"
    assert telemetry.ci_props()["ci_workflow"] == "custom"
    monkeypatch.delenv("GITLAB_CI")
    monkeypatch.setenv("CI", "true")
    assert telemetry.ci_provider() == "other"


@pytest.fixture
def library(tel, monkeypatch):
    monkeypatch.setattr(telemetry, "_library_wanted", lambda: telemetry.enabled() and not telemetry.is_ci())
    monkeypatch.setattr(telemetry, "_library", None)
    monkeypatch.setattr(telemetry, "_api_calls", telemetry.Counter())
    return tel


def test_python_api_sends_one_event_per_process(library, fixtures, tmp_path):
    import ontoreview
    from ontoreview.collection import build_collection

    ontoreview.check(fixtures / "pizza.ttl")
    ontoreview.check(fixtures / "pizza.ttl")
    folder = tmp_path / "f"
    folder.mkdir()
    (folder / "a.ttl").write_text((fixtures / "pizza.ttl").read_text())
    build_collection(folder, tmp_path / "out")                       # calls build() inside: counted once
    assert runs(library) == []                                         # sent when the process ends
    telemetry._api_end()
    [ev] = runs(library)
    p = ev["properties"]
    assert p["surface"] == "library" and p["mode"] == "script" and p["command"] == "check"   # first function
    assert p["api_calls"] == {"check": 2, "build_collection": 1}
    assert "rules" in p["checks_run"] and p["outcome"] == "ok"
    assert str(fixtures) not in json.dumps(p) and "pizza" not in json.dumps(p).lower()


def test_python_api_in_a_notebook_sends_after_each_call(library, fixtures, monkeypatch):
    import sys
    import types

    import ontoreview
    monkeypatch.setitem(sys.modules, "ipykernel", types.ModuleType("ipykernel"))
    ontoreview.check(fixtures / "pizza.ttl")
    assert len(runs(library)) == 1                                     # not waiting for the kernel to exit
    ontoreview.check(fixtures / "pizza.ttl")
    evs = [e["properties"] for e in runs(library)]
    assert len(evs) == 2 and all(e["mode"] == "notebook" and e["command"] == "check" for e in evs)
    assert all(e["api_calls"] == {"check": 1} for e in evs)
    telemetry._api_end()                                               # at exit: nothing left to send
    assert len(runs(library)) == 2


def test_python_api_failure_and_no_double_count_inside_cli(library, tmp_path):
    import ontoreview

    with pytest.raises(FileNotFoundError), telemetry.run("check"):
        ontoreview.check(tmp_path / "missing.ttl")                     # part of the CLI run, not the library
    assert telemetry._library is None
    with pytest.raises(FileNotFoundError):
        ontoreview.check(tmp_path / "missing.ttl")
    telemetry._api_end()
    lib = [m for m in runs(library) if m["properties"]["surface"] == "library"][0]["properties"]
    assert lib["outcome"] == "failed" and lib["error_class"] and lib["api_calls"] == {"check": 1}


def test_python_api_not_tracked_in_ci(library, github):
    import ontoreview

    with pytest.raises(FileNotFoundError):
        ontoreview.check("/nonexistent.ttl")
    telemetry._api_end()
    assert library.sent == []


def test_app_opened_is_sent_at_start(tel):
    telemetry.start_session()
    assert [m["event"] for m in tel.sent] == ["install_first_seen", "app_opened"]
    assert tel.sent[-1]["properties"]["mode"] == "ui"
    telemetry.end_session()
    assert tel.sent[-1]["event"] == "ui_session"


def test_repeat_use_is_on_every_event(tel, monkeypatch):
    import datetime as dt

    for _ in range(3):
        with telemetry.run("build"):
            pass
    p = runs(tel)[-1]["properties"]
    assert p["days_active"] == "1" and p["runs_total"] == "2-10" and p["days_since_first"] == "0"

    class Later(dt.date):
        @classmethod
        def today(cls):
            return dt.date.today() + dt.timedelta(days=8)

    monkeypatch.setattr(telemetry, "date", Later)
    with telemetry.run("check"):
        pass
    p = runs(tel)[-1]["properties"]
    assert p["days_active"] == "2-5" and p["days_since_first"] == "7-30"


def test_service_down_is_said_plainly_and_skipped(monkeypatch):
    from ontoreview import netstate

    importlib_reload = __import__("importlib").reload
    monkeypatch.setattr(netstate, "probe", importlib_reload(netstate).probe)   # the real quick check
    assert netstate.plain("OOPS!", "OOPS! request failed: HTTP Error 503: Service Unavailable") == \
        "The OOPS! web service (oops.linkeddata.es) was not available, so this check did not run."
    assert netstate.plain("Cross-domain interoperability", "<urlopen error timed out>").endswith(
        "was not available, so this check did not run.")
    assert netstate.plain("ROBOT", "ROBOT is not available: start Docker") .startswith("ROBOT is not available")
    assert netstate.plain("IRI checks", "ontology IRI returned 404") == "ontology IRI returned 404"
    netstate.mark_down("https://oops.linkeddata.es/rest")
    assert netstate.is_down("https://oops.linkeddata.es/other") and not netstate.probe("https://oops.linkeddata.es/x")
    netstate.reset()


@pytest.mark.real_evaluators
def test_oops_does_not_wait_when_the_service_is_down(monkeypatch, pizza):
    import time

    from ontoreview import netstate
    from ontoreview.quality_checks import oops

    netstate.reset()
    monkeypatch.setattr(netstate, "probe", lambda url, timeout=5: False)
    t0 = time.perf_counter()
    rep = oops.run_oops(pizza[0].graph, timeout=90)
    assert time.perf_counter() - t0 < 1
    assert rep.error == "The OOPS! web service (oops.linkeddata.es) was not available, so this check did not run."


def test_quiet_hides_harmless_ui_warnings(caplog):
    import logging

    from ontoreview import quiet

    quiet._done = False
    quiet.quiet()
    log = logging.getLogger("nicegui")
    with caplog.at_level(logging.WARNING, logger="nicegui"):
        log.warning("An element has been deleted but is still being used. This is most likely a bug")
        log.warning("something real")
    shown = [r.getMessage() for r in caplog.records if r.name == "nicegui" and quiet._DropNoise().filter(r)]
    assert shown == ["something real"]


def test_exit_hands_unsent_events_to_a_background_sender(tel, monkeypatch):
    import subprocess

    started = []
    real_popen = subprocess.Popen

    def popen(cmd, **kw):
        if "send_outbox" not in str(cmd):
            return real_popen(cmd, **kw)                    # e.g. the machine-id lookup
        started.append((cmd, kw))

    monkeypatch.setattr(subprocess, "Popen", popen)
    monkeypatch.delenv("ONTOREVIEW_TELEMETRY_SENDER", raising=False)
    tel.online = False
    with telemetry.run("build"):
        pass
    telemetry.flush()                                       # does not wait for the network
    [(cmd, kw)] = started
    assert "send_outbox" in cmd[-1] and kw["env"]["ONTOREVIEW_TELEMETRY_SENDER"] == "1"
    telemetry._sender_lock().write_text("1")               # a sender is already working: no second one
    telemetry.flush()
    assert len(started) == 1


def test_background_sender_delivers_when_the_connection_comes_back(tel, monkeypatch):
    tel.online = False
    with telemetry.run("build"):
        pass
    calls = {"n": 0}

    def sleep(_):
        calls["n"] += 1
        tel.online = True                                   # connection is back after a pause

    monkeypatch.setattr(telemetry.time, "sleep", sleep)
    assert telemetry.send_outbox(budget=60) == 0
    assert [m["event"] for m in tel.sent] == ["install_first_seen", "run_completed"]
    assert not telemetry._sender_lock().exists()
