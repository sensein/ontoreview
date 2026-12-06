"""Runs the external quality checks in order: ROBOT report, reasoner consistency check (both on
this machine, locally or in Docker), IRI checks, OntoCheck metrics (in-process), cross-domain
interoperability (when turned on), then the OOPS! web service. With ``evaluation.oops = "auto"``
(default) OOPS! complements ROBOT: pitfalls the ROBOT report covers are left out, and the full
catalogue runs when ROBOT did not. ``"on"`` always runs the full catalogue; ``"off"`` never uploads.

The checkers are independent, so they run at the same time (each mostly waits on Docker, a subprocess or
the network): ROBOT, the reasoner, IRI checks, OntoCheck and the interoperability run (one task: it runs a
language model) each in its own thread; OOPS! in "auto" mode waits for ROBOT's result, otherwise it starts
right away. The reports keep the order above.

The checkers are looked up through their modules so tests can replace them.
"""

from __future__ import annotations

import logging

from rdflib import Graph

from ..report.models import ExternalReport, unavailable
from . import cdi, iri, logical_consistency, ontocheck, oops, robot

log = logging.getLogger(__name__)


def run_evaluations(graph: Graph, config, source: str | None = None,
                    namespace: str | None = None) -> list[ExternalReport]:
    from concurrent.futures import ThreadPoolExecutor
    ev = config.evaluation

    def run_robot() -> tuple[list[ExternalReport], str]:
        if ev.robot == "off":
            return [], "off"
        r = robot.run_robot(graph, ev.robot_path, ev.robot_profile, image=ev.robot_image)
        if r is None:
            return ([unavailable("robot", ev.robot_image)] if ev.robot == "on" else []), "unavailable"
        return [r], ("ok" if r.error is None else "failed")

    def run_oops(robot_future) -> list[ExternalReport]:
        if ev.oops == "off":
            return []
        # auto: complement ROBOT (skip what its report covers); full catalogue when ROBOT did not run
        robot_state = robot_future.result()[1] if ev.oops == "auto" else "chosen"     # "on": full, no wait
        skip = oops.ROBOT_COVERED if ev.oops == "auto" and robot_state == "ok" else None
        log.info("OOPS! uploads the ontology to oops.linkeddata.es; set evaluation.oops = \"off\" to keep it local.")
        return [oops.run_oops(graph, ev.oops_timeout, ev.oops_endpoint or oops.OOPS_ENDPOINT,
                              skip=skip, robot_state=robot_state)]

    def one(fn, *args) -> list[ExternalReport]:
        r = fn(*args)
        return [r] if r is not None else []

    with ThreadPoolExecutor(max_workers=6, thread_name_prefix="ontoreview-check") as pool:
        f_robot = pool.submit(run_robot)
        f_lc = pool.submit(one, logical_consistency.check_consistency, graph, ev) if ev.robot != "off" else None
        f_iri = pool.submit(one, iri.check_iris, graph, ev, source, namespace)   # SQLite first; network per iri_*
        f_oc = pool.submit(one, ontocheck.check_ontocheck, graph, ev, source)   # in-process (declared endpoints)
        f_cdi = pool.submit(cdi.check_cdi, graph, ev, source, namespace)       # interoperability: one task
        f_oops = pool.submit(run_oops, f_robot)
        out: list[ExternalReport] = []
        out += f_robot.result()[0]
        out += f_lc.result() if f_lc is not None else []
        out += f_iri.result()
        out += f_oc.result()
        out += f_cdi.result()
        out += f_oops.result()
    from .. import netstate, telemetry

    for r in out:
        r.error = netstate.plain(r.tool, r.error)     # "X was not available, so this check did not run."
        if r.error:
            log.warning(r.error)

    telemetry.note_evaluations(config, out)
    return out
