"""The app's run history from Python: list, inspect, re-run and export runs (the Run history page).

    import ontoreview

    for run in ontoreview.history.runs(task="site"):
        print(run["id"], run["source"], run["output"])
    ontoreview.history.rerun("3f2a9c0d1e2b")          # the same task with the same settings, recorded again
    ontoreview.history.export("3f2a9c0d1e2b", "out/") # a folder output as one .zip

Runs are those started in the app (and re-runs made here). Each keeps its full settings.
"""

from __future__ import annotations

from dataclasses import asdict, fields
from pathlib import Path

from .telemetry import api as _api


def _entries():
    from .ui_core import load_history
    return load_history()


def _find(run_id: str):
    for e in _entries():
        if e.id == run_id or e.id.startswith(run_id):
            return e
    raise KeyError(f"No run {run_id} in the history")


@_api("history.runs")
def runs(task: str = "all", text: str = "", limit: int | None = None) -> list[dict]:
    """Recorded runs, newest first; ``task`` is site, single, markdown, myst, check, interop or diff."""
    out = [asdict(e) for e in _entries() if e.matches(text, task)]
    return out[:limit] if limit else out


def get(run_id: str) -> dict:
    """One run (an id or a unique prefix of it), with its settings."""
    return asdict(_find(run_id))


@_api("history.rerun")
def rerun(run_id: str, **changes) -> dict:
    """Run a recorded run again with the same settings (``changes`` override some, e.g. ``output=...``),
    and record it. Returns the new history entry."""
    from .ui_core import Settings, record_run, run_task
    old = _find(run_id)
    known = {f.name for f in fields(Settings)}
    settings = Settings(**{k: v for k, v in {**old.settings, **changes}.items() if k in known})
    try:
        result = run_task(settings)
    except Exception as e:
        record_run(settings, None, error=str(e))
        raise
    return asdict(record_run(settings, result))


@_api("history.export")
def export(run_id: str, dest: str | Path | None = None) -> Path:
    """A run's output as one file: a folder output becomes ``<name>.zip`` in ``dest`` (default: the app's
    exports folder), a single-file output is returned as it is."""
    from .ui_core import export_output
    return export_output(_find(run_id).output, Path(dest).expanduser() if dest else None)


__all__ = ["export", "get", "rerun", "runs"]
