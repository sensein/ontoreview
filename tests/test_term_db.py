"""Term database: OBO streaming, provenance, cache-over-bundle lookups, online label search (OLS /
Wikidata) for OR029, background maintenance and the compressed bundle (DECISIONS.md D-058)."""

from __future__ import annotations

import json
import lzma
import sqlite3

import pytest

from ontoreview.build import check
from ontoreview.fixes import FixSession
from ontoreview.quality_checks import iri, reuse
from ontoreview.quality_checks.iri import maintenance, sources
from ontoreview.quality_checks.iri.http import expand_internal_entities, parse_rdf
from ontoreview.quality_checks.iri.obo import header_metadata, read_obo
from ontoreview.quality_checks.iri.store import TermStore, default_cache_path

OBO_TEXT = """format-version: 1.2
data-version: releases/2026-10-01/toy.obo
ontology: toy
idspace: TOY http://example.net/toy/TOY_
property_value: http://purl.org/dc/terms/license http://creativecommons.org/licenses/by/4.0/ xsd:string
property_value: http://purl.org/dc/elements/1.1/title "Toy Ontology" xsd:string

[Term]
id: TOY:0001
name: brain region {source="x"}

[Term]
id: TOY:0002
name: old thing
is_obsolete: true

[Term]
id: GO:0008150
name: biological_process

[Typedef]
id: part_of
name: part of

[Typedef]
id: RO:0002131
name: overlaps
"""


def test_obo_reader_streams_rows_and_header():
    header, rows = read_obo(OBO_TEXT.splitlines(True))
    rows = list(rows)
    assert ("http://example.net/toy/TOY_0001", ["http://www.w3.org/2002/07/owl#Class"], ["brain region"], False) in rows
    assert any(r[0].endswith("TOY_0002") and r[3] for r in rows)                      # obsolete
    assert any(r[0] == "http://purl.obolibrary.org/obo/GO_0008150" for r in rows)      # default OBO PURL
    assert not any(r[0].endswith("part_of") for r in rows)                             # unprefixed Typedef: skipped
    assert any(r[0].endswith("RO_0002131") and "ObjectProperty" in r[1][0] for r in rows)
    meta = header_metadata(header)
    assert meta["version_iris"] == ["http://purl.obolibrary.org/obo/toy/releases/2026-10-01/toy.obo"]
    assert meta["data_version"] == "releases/2026-10-01/toy.obo" and meta["title"] == "Toy Ontology"
    assert meta["licenses"] == ["http://creativecommons.org/licenses/by/4.0/"]


def test_internal_xml_entities_are_expanded_external_ones_refused():
    data = (b'<?xml version="1.0"?>\n<!DOCTYPE rdf:RDF [\n <!ENTITY ex "http://example.net/v#" >\n]>\n'
            b'<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
            b'xmlns:owl="http://www.w3.org/2002/07/owl#"><owl:Class rdf:about="&ex;A"/></rdf:RDF>')
    g, _ = parse_rdf(data, "http://example.net/v", "application/rdf+xml")
    assert len(g) == 1 and "http://example.net/v#A" in {str(s) for s in g.subjects()}
    for bad in (b'<!DOCTYPE x [<!ENTITY a SYSTEM "file:///etc/passwd">]><x>&a;</x>',
                b'<!DOCTYPE x [<!ENTITY a "x"><!ENTITY b "&a;&a;">]><x/>',
                b'<!DOCTYPE x SYSTEM "http://e.test/x.dtd"><x/>'):
        with pytest.raises(ValueError):
            expand_internal_entities(bad)


def test_owner_filter_keeps_only_own_namespaces():
    keep = sources.owner_filter({"term_namespace": "http://a.test/A_", "namespaces": ["http://a.test/extra/"]})
    assert keep("http://a.test/A_1") and keep("http://a.test/extra/x")
    assert not keep("http://www.w3.org/ns/sosa/Sensor")


VOCAB = """@prefix owl: <http://www.w3.org/2002/07/owl#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
<http://v.test/> a owl:Ontology ; owl:versionIRI <http://v.test/1.0/> ; owl:versionInfo "1.0" .
<http://v.test/Widget> a owl:Class ; rdfs:label "widget" .
<http://www.w3.org/ns/sosa/Sensor> a owl:Class ; rdfs:label "Sensor" .
"""


def test_fetch_records_provenance_and_filters_imports(monkeypatch, tmp_path):
    def fake_fetch(url, timeout, max_bytes):
        return ({"requested_url": url, "final_url": url + "?redirected", "http_status": 200,
                 "content_type": "text/turtle", "etag": '"abc"', "last_modified": "Tue, 01 Dec 2026 00:00:00 GMT",
                 "bytes": len(VOCAB), "redirects": []}, VOCAB.encode())
    monkeypatch.setattr(sources, "fetch", fake_fetch)
    entry = {"id": "v", "name": "V", "ontology_iri": "http://v.test/", "term_namespace": "http://v.test/",
             "download_url": "http://v.test/v.ttl"}
    store = TermStore(tmp_path / "t.sqlite3")
    try:
        res = sources.fetch_into(store, entry, [entry])
        stored = {r[0] for r in store.db.execute("SELECT iri FROM terms")}
        assert "http://v.test/Widget" in stored and "http://www.w3.org/ns/sosa/Sensor" not in stored   # import left out
        meta = res["metadata"]
        assert meta["catalog_id"] == "v" and meta["etag"] == '"abc"' and meta["final_url"].endswith("?redirected")
        assert meta["version_iris"] == ["http://v.test/1.0/"] and meta["version_info"] == ["1.0"]
        assert meta["retrieved_by"].startswith("ontoreview ") and len(res["sha256"]) == 64
    finally:
        store.close()


def test_bioportal_key_is_never_recorded(monkeypatch, tmp_path):
    seen = {}

    def fake_fetch(url, timeout, max_bytes):
        seen["url"] = url
        return ({"requested_url": url, "final_url": url, "http_status": 200, "content_type": "text/turtle"},
                VOCAB.encode())
    monkeypatch.setattr(sources, "fetch", fake_fetch)
    entry = {"id": "bp", "ontology_iri": "http://v.test/", "term_namespace": "http://v.test/", "format": "bioportal",
             "bioportal": "V"}
    store = TermStore(tmp_path / "t.sqlite3")
    try:
        with pytest.raises(ValueError, match="BioPortal API key"):
            sources.fetch_into(store, entry, [entry], api_key="")
        monkeypatch.setenv("BIOPORTAL_API_KEY", "SECRET123")
        res = sources.fetch_into(store, entry, [entry])
        assert "SECRET123" in seen["url"]
        assert "SECRET123" not in json.dumps(res["metadata"]) and "SECRET123" not in store.document("http://v.test/")["source_url"]
    finally:
        store.close()


def _db_with(path, key, iri, label, deprecated=False):
    st = TermStore(path)
    try:
        st.save_rows(key, [(iri, ["http://www.w3.org/2002/07/owl#Class"], [label], deprecated)], "u", "0" * 64, {})
    finally:
        st.close()


def test_cache_snapshot_hides_the_bundled_one(tmp_path):
    bundle, cache = tmp_path / "b.sqlite3", tmp_path / "c.sqlite3"
    _db_with(bundle, "http://v.test/", "http://v.test/Gadget", "gadget")
    _db_with(cache, "http://v.test/", "http://v.test/Gadget", "gadget", deprecated=True)   # newer: deprecated now
    _db_with(cache, "http://w.test/", "http://w.test/Gadget", "gadget")
    idx = reuse.TermIndex(bundle, cache)
    assert {r[0] for r in idx.get("gadget")} == {"http://w.test/Gadget"}


def test_old_cache_gets_a_names_index(tmp_path):
    path = tmp_path / "old.sqlite3"
    db = sqlite3.connect(path)
    db.executescript("""CREATE TABLE documents (key TEXT PRIMARY KEY, source_url TEXT NOT NULL, fetched_at TEXT NOT NULL,
        sha256 TEXT NOT NULL, metadata TEXT NOT NULL);
        CREATE TABLE terms (document_key TEXT NOT NULL, iri TEXT NOT NULL, types TEXT NOT NULL, labels TEXT NOT NULL,
        deprecated INTEGER NOT NULL, PRIMARY KEY(document_key, iri));
        INSERT INTO documents VALUES ('k', 'u', '2026-01-01T00:00:00+00:00', 'x', '{}');
        INSERT INTO terms VALUES ('k', 'http://v.test/Thing', '["http://www.w3.org/2002/07/owl#Class"]', '["gizmo"]', 0);
        PRAGMA user_version=4;""")
    db.close()
    st = TermStore(path)
    try:
        assert st.names_for(["gizmo"])[0][1] == "http://v.test/Thing"
    finally:
        st.close()


def test_online_search_is_cached_and_bounded(monkeypatch, tmp_path):
    calls = []

    def ols(name, kind, timeout, key=None):
        calls.append(name)
        return [{"iri": "http://onto.test/Gizmo", "label": "Gizmo", "source": "OLS (onto)"}]
    monkeypatch.setattr(reuse, "_ols", ols)
    s = reuse.OnlineSearch(tmp_path / "c.sqlite3", wikidata=False, api_key="")
    assert s.search("gizmo", "class")[0][0] == "http://onto.test/Gizmo"
    assert s.search("gizmo", "class") and len(calls) == 1                            # second time from the cache
    offline = reuse.OnlineSearch(tmp_path / "c.sqlite3", cache_only=True, wikidata=False, api_key="")
    assert offline.search("gizmo", "class") and len(calls) == 1
    monkeypatch.setattr(reuse, "_ols", lambda *a, **k: None)                         # unavailable
    s2 = reuse.OnlineSearch(tmp_path / "c2.sqlite3", wikidata=False, api_key="")
    assert s2.search("gizmo", "class") == [] and "ols" in s2.dead
    s3 = reuse.OnlineSearch(tmp_path / "c3.sqlite3", budget=0.000001, wikidata=False, api_key="")
    import time
    time.sleep(0.01)
    monkeypatch.setattr(reuse, "_ols", ols)
    assert s3.search("other", "class") == [] and s3.out_of_time


HEAD = """@prefix : <http://example.org/farm#> . @prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> . <http://example.org/farm> a owl:Ontology .
"""
OFF = {k: "off" for k in ("robot", "reasoner", "oops", "ontocheck", "iri_checks", "cdi", "si")}


def test_or029_finds_terms_online_and_wikidata_is_only_a_link(monkeypatch, tmp_path):
    monkeypatch.setattr(reuse, "_ols", lambda name, kind, *a: [
        {"iri": "http://purl.obolibrary.org/obo/XYZ_1", "label": "frobnicator", "source": "OLS (xyz)"}]
        if name.lower() == "frobnicator" else [])
    monkeypatch.setattr(reuse, "_wikidata", lambda name, kind, *a: [
        {"iri": f"http://www.wikidata.org/entity/Q{len(name)}", "label": name, "source": f"Wikidata (Q{len(name)})"}])
    p = tmp_path / "farm.ttl"
    p.write_text(HEAD + ':Frobnicator a owl:Class ; rdfs:label "frobnicator"@en .\n'
                        ':Zorblax a owl:Class ; rdfs:label "zorblax"@en .\n')
    _, r = check(str(p), evaluation=OFF)
    found = {f.subject: f.message for f in r.findings if f.rule == "OR029"}
    assert "found in OLS (xyz)" in found["http://example.org/farm#Frobnicator"]
    assert "http://example.org/farm#Zorblax" not in found                  # a Wikidata match alone: no finding
    s = FixSession(str(p))
    x = next(x for x in s.suggestions if x.rule == "OR029")
    labels = [o.label for o in x.options]
    assert any("Wikidata" in lab and "skos:exactMatch" in lab for lab in labels)
    wd = next(o for o in x.options if "Wikidata" in o.label)
    assert "skos/core#exactMatch" in wd.add[0][1]


def test_or029_offline_uses_only_the_term_database(monkeypatch, tmp_path):
    monkeypatch.setattr(reuse, "_ols", lambda *a, **k: pytest.fail("network used offline"))
    p = tmp_path / "farm.ttl"
    p.write_text(HEAD + ':Frobnicator a owl:Class ; rdfs:label "frobnicator"@en .\n')
    _, r = check(str(p), evaluation={**OFF, "iri_network": False})
    assert not [f for f in r.findings if f.rule == "OR029"]


def test_maintenance_downloads_large_and_keeps_snapshots_on_failure(monkeypatch, tmp_path):
    db = default_cache_path()
    catalog = [{"id": "big", "ontology_iri": "http://big.test/", "term_namespace": "http://big.test/",
                "placement": "large", "download_url": "http://big.test/big.obo", "format": "obo"},
               {"id": "bad", "ontology_iri": "http://bad.test/", "term_namespace": "http://bad.test/",
                "placement": "large", "download_url": "http://bad.test/x"}]
    monkeypatch.setattr(iri, "load_catalog", lambda *a, **k: catalog)

    def fake_fetch_into(store, entry, cat, **kw):
        if entry["id"] == "bad":
            raise ValueError("404")
        n = store.save_rows(entry["ontology_iri"], [("http://big.test/1", ["http://www.w3.org/2002/07/owl#Class"],
                                                     ["big thing"], False)], "u", "0" * 64, {})
        return {"terms": n}
    monkeypatch.setattr(sources, "fetch_into", fake_fetch_into)
    status = maintenance.run_maintenance(db, update=False)
    assert status["done"] == ["big (1 terms)"] and "bad" in status["errors"]
    assert [e["id"] for e in maintenance.missing_large(db, catalog)] == ["bad"]
    lock = maintenance._Lock(db)
    with lock:                                                               # another process is working
        assert maintenance.run_maintenance(db, update=False)["current"].startswith("another")


def test_compressed_bundle_is_unpacked_once(monkeypatch, tmp_path):
    src = tmp_path / "pkg"
    src.mkdir()
    _db_with(tmp_path / "plain.sqlite3", "k", "http://v.test/A", "alpha")
    with lzma.open(src / "top_terms.sqlite3.xz", "wb") as out:
        out.write((tmp_path / "plain.sqlite3").read_bytes())
    monkeypatch.setattr(iri, "data_file", lambda name: src / name)
    monkeypatch.setenv("ONTOREVIEW_BUNDLE_DIR", str(tmp_path / "shared"))
    first = iri.bundled_db()
    assert first.is_file() and first.name.startswith("bundle-") and first.parent == tmp_path / "shared"
    assert iri.bundled_db() == first
    assert sqlite3.connect(first).execute("SELECT count(*) FROM terms").fetchone()[0] == 1


def test_catalog_has_core_and_large_entries_with_sources():
    cat = iri.load_catalog()
    core = [e for e in cat if e.get("placement") == "core"]
    large = {e["id"] for e in cat if e.get("placement") == "large"}
    assert large == {"chebi", "ncbitaxon", "ncit", "pr"}
    assert len(core) >= 100 and all(e.get("download_url") or e.get("bioportal") for e in core)
    ids = {e["id"] for e in core}
    assert {"schema", "dcterms", "foaf", "bibo", "dbo", "crm", "dpv", "gconsent", "smashhitcore", "uberon"} <= ids


def test_bundle_manifest_records_provenance():
    manifest = json.loads(iri.data_file("top_terms.manifest.json").read_text())
    fetched = [m for m in manifest if m.get("status") == "fetched"]
    assert len(fetched) > 80
    for m in fetched:
        meta = m["metadata"]
        assert m["sha256"] and m["fetched_at"] and m["source_url"]
        assert meta.get("catalog_id") == m["id"] and meta.get("format") and meta.get("retrieved_by")



@pytest.mark.anyio
async def test_updates_tab_checks_and_updates(tmp_path, monkeypatch):
    pytest.importorskip("nicegui")
    from nicegui.testing.user_simulation import user_simulation

    from ontoreview import ui_core
    from ontoreview.ui import SESSION, build_page

    monkeypatch.setattr(ui_core, "SETTINGS_FILE", tmp_path / "cfg" / "ui.json")
    monkeypatch.setattr(ui_core, "HISTORY_FILE", tmp_path / "cfg" / "history.json")
    SESSION.reset()
    monkeypatch.setattr(maintenance, "check_updates", lambda db, **k: [
        {"id": "prov", "name": "PROV-O", "where": "bundled", "status": "changed", "version": None, "age_days": 40.0,
         "fetched_at": "2026-11-01T00:00:00+00:00"},
        {"id": "skos", "name": "SKOS", "where": "bundled", "status": "unchanged", "version": None, "age_days": 40.0,
         "fetched_at": "2026-11-01T00:00:00+00:00"}])
    updated = []
    monkeypatch.setattr(maintenance, "start_worker", lambda db, ids, **k: updated.extend(ids) or 4242)
    monkeypatch.setattr(maintenance, "missing_large", lambda db, cat: [])
    async with user_simulation(root=build_page) as user:
        await user.open("/terms")
        user.find("Updates").click()
        await user.should_see(marker="term-check-updates", retries=30)
        user.find(marker="term-check-updates").click()
        await user.should_see(marker="term-update", retries=30)
        await user.should_see("1 changed", retries=5)
        user.find(marker="term-update").click()
        await user.should_see("downloading 1 in the background", retries=30)
    assert updated == ["prov"]


def test_cli_terms_update_and_catalog(monkeypatch):
    from typer.testing import CliRunner

    from ontoreview.cli import app
    monkeypatch.setattr(maintenance, "check_updates", lambda db, **k: [
        {"id": "prov", "name": "PROV-O", "where": "bundled", "status": "changed", "version": None, "age_days": 1.0,
         "fetched_at": ""}])
    monkeypatch.setattr(maintenance, "update_vocabularies",
                        lambda db, ids, **k: [{"id": i, "ok": True, "terms": 5, "changed": True} for i in ids])
    r = CliRunner().invoke(app, ["terms", "update", "--check"])
    assert r.exit_code == 0 and "1 changed" in r.output
    r = CliRunner().invoke(app, ["terms", "update"])
    assert r.exit_code == 0 and "prov: 5 terms (changed)" in r.output
    r = CliRunner().invoke(app, ["terms", "catalog"])
    assert r.exit_code == 0 and "ncbitaxon" in r.output and "large" in r.output


def test_update_reports_progress_and_newest_copy_wins(monkeypatch, tmp_path):
    db = default_cache_path()
    catalog = [{"id": "v", "ontology_iri": "http://v.test/", "term_namespace": "http://v.test/", "placement": "core",
                "download_url": "http://v.test/v.ttl"},
               {"id": "bad", "ontology_iri": "http://bad.test/", "term_namespace": "http://bad.test/",
                "placement": "core", "download_url": "http://bad.test/x"}]
    monkeypatch.setattr(iri, "load_catalog", lambda *a, **k: catalog)

    def fake_fetch_into(store, entry, cat, report=None, **kw):
        if entry["id"] == "bad":
            raise ValueError("404")
        report(phase="downloading", bytes=5_000_000, total=10_000_000)
        n = store.save_rows(entry["ontology_iri"], [("http://v.test/1", ["http://www.w3.org/2002/07/owl#Class"],
                                                     ["v thing"], False)], "u", "1" * 64, {},
                            on_batch=lambda c: report(phase="storing", terms=c))
        return {"terms": n, "sha256": "1" * 64}
    monkeypatch.setattr(sources, "fetch_into", fake_fetch_into)
    maintenance.PROGRESS.clear()
    out = maintenance.update_vocabularies(db, ["v", "bad"])
    assert [r["ok"] for r in out] == [True, False]
    assert maintenance.PROGRESS["v"]["phase"] == "done" and maintenance.PROGRESS["v"]["terms"] == 1
    assert maintenance.PROGRESS["bad"]["phase"] == "failed" and "404" in maintenance.PROGRESS["bad"]["error"]
    import os  # another (live) worker is fetching it
    folder = maintenance.progress_dir(db)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{os.getppid()}.json").write_text(json.dumps({"pid": os.getppid(),
                                                             "items": {"v": {"phase": "downloading"}}}))
    assert maintenance.update_vocabularies(db, ["v"])[0]["skipped"]
    (folder / f"{os.getppid()}.json").unlink()
    maintenance.PROGRESS.clear()


def test_an_older_cached_copy_does_not_hide_a_newer_bundle(tmp_path):
    bundle, cache = tmp_path / "b.sqlite3", tmp_path / "c.sqlite3"
    _db_with(cache, "http://v.test/", "http://v.test/Old", "gadget")          # cached first (older)
    import time
    time.sleep(0.01)
    _db_with(bundle, "http://v.test/", "http://v.test/New", "gadget")         # bundled later (newer)
    assert {r[0] for r in reuse.TermIndex(bundle, cache).get("gadget")} == {"http://v.test/New"}


def test_python_api_for_the_term_database(tmp_path, monkeypatch):
    import ontoreview
    f = tmp_path / "v.ttl"
    f.write_text(VOCAB)
    res = ontoreview.terms.add(f)
    assert res["key"] == "http://v.test/" and res["terms"] >= 1
    assert any(h["iri"] == "http://v.test/Widget" for h in ontoreview.terms.search("widget"))
    assert any(g["group"] == "http://v.test/" for g in ontoreview.terms.vocabularies())
    assert any(e["id"] == "ncbitaxon" for e in ontoreview.terms.catalog())
    monkeypatch.setattr(maintenance, "check_updates", lambda db, **k: [
        {"id": "prov", "status": "changed"}, {"id": "skos", "status": "unknown"}, {"id": "org", "status": "unchanged"}])
    monkeypatch.setattr(maintenance, "update_vocabularies", lambda db, ids, **k: [{"id": i, "ok": True} for i in ids])
    assert [r["id"] for r in ontoreview.terms.update()] == ["prov"]
    assert [r["id"] for r in ontoreview.terms.update(include_unknown=True)] == ["prov", "skos"]
    assert ontoreview.terms.remove("http://v.test/")


def test_worker_progress_cancel_and_interrupted(tmp_path, monkeypatch):
    import subprocess
    import sys
    db = tmp_path / "iri.sqlite3"
    folder = maintenance.progress_dir(db)
    folder.mkdir(parents=True)
    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        (folder / f"{proc.pid}.json").write_text(json.dumps(
            {"pid": proc.pid, "items": {"ncbitaxon": {"phase": "downloading", "bytes": 10, "total": 100}}}))
        assert maintenance.active(db) == ["ncbitaxon"]
        assert maintenance.cancel(db) == ["ncbitaxon"]
        proc.wait(timeout=10)
        assert maintenance.progress(db)["ncbitaxon"]["phase"] == "cancelled" and maintenance.active(db) == []
    finally:
        proc.kill()
    # a worker that died while downloading: shown as interrupted, not as running forever
    (folder / "999999.json").write_text(json.dumps({"pid": 999999, "items": {"pr": {"phase": "storing"}}}))
    pr = maintenance.progress(db)["pr"]
    assert pr["phase"] == "failed" and "interrupted" in pr["error"]


def test_obo_vocabulary_is_merged_from_a_staging_database(monkeypatch, tmp_path):
    body = OBO_TEXT.encode()

    def fake_stream(url, dest, timeout, headers=None, report=None):
        dest.write_bytes(body)
        return {"requested_url": url, "final_url": url, "http_status": 200, "bytes": len(body), "sha256": "a" * 64,
                "etag": None, "last_modified": None, "redirects": [], "content_type": "text/plain"}
    monkeypatch.setattr(sources, "_stream", fake_stream)
    entry = {"id": "toy", "ontology_iri": "http://purl.obolibrary.org/obo/toy.owl",
             "term_namespace": "http://toy.test/TOY_", "download_url": "http://x/toy.obo", "format": "obo",
             "obo_idspaces": {"TOY": "http://toy.test/TOY_"}}         # example.net is a placeholder: not indexed
    store = TermStore(tmp_path / "c.sqlite3")
    seen = []
    try:
        res = sources.fetch_into(store, entry, [entry], report=lambda **kw: seen.append(kw.get("phase")))
        assert res["terms"] == 2 and store.names_for(["brainregion"])[0][1].endswith("TOY_0001")
        assert "storing" in seen and store.db.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    finally:
        store.close()


def test_a_worker_does_not_skip_its_own_queued_items(monkeypatch, tmp_path):
    import os
    db = tmp_path / "iri.sqlite3"
    folder = maintenance.progress_dir(db)
    folder.mkdir(parents=True)
    (folder / f"{os.getpid()}.json").write_text(json.dumps({"pid": os.getpid(), "items": {"v": {"phase": "queued"}}}))
    catalog = [{"id": "v", "ontology_iri": "http://v.test/", "term_namespace": "http://v.test/", "placement": "core",
                "download_url": "http://v.test/v.ttl"}]
    monkeypatch.setattr(iri, "load_catalog", lambda *a, **k: catalog)
    monkeypatch.setattr(sources, "fetch_into", lambda store, entry, cat, report=None, **kw: {"terms": 1, "sha256": "x"})
    out = maintenance.update_vocabularies(db, ["v"])
    assert out[0]["ok"] and not out[0].get("skipped")
    maintenance.PROGRESS.clear()


def test_large_vocabularies_are_opt_in(monkeypatch):
    from ontoreview.config import Config
    ev = Config().evaluation
    assert ev.term_db_large is False and ev.term_db_auto_update is False
    monkeypatch.delenv("ONTOREVIEW_NO_TERM_DB_MAINTENANCE", raising=False)
    monkeypatch.setattr(maintenance, "_started", False)
    monkeypatch.setattr(maintenance, "start_worker", lambda *a, **k: pytest.fail("downloaded without being asked"))
    assert maintenance.start_background(ev) is None


def test_prune_removes_only_cached_copies_older_than_the_bundle(tmp_path, monkeypatch):
    bundle, cache = tmp_path / "b.sqlite3", tmp_path / "c.sqlite3"
    _db_with(cache, "http://v.test/", "http://v.test/A", "alpha")             # cached first: older
    _db_with(cache, "http://w.test/", "http://w.test/B", "beta")              # only in the cache: kept
    import time
    time.sleep(0.01)
    _db_with(bundle, "http://v.test/", "http://v.test/A", "alpha")            # bundled later: newer
    monkeypatch.setattr(iri, "bundled_db", lambda: bundle)
    assert [g["group"] for g in iri.superseded(cache)] == ["http://v.test/"]
    iri.prune_superseded(cache)
    st = TermStore(cache)
    try:
        assert st.document_keys() == {"http://w.test/"}
    finally:
        st.close()


def test_online_searches_are_planned_then_run_in_parallel(monkeypatch, tmp_path):
    import threading
    seen = set()

    def ols(name, kind, *a):
        seen.add(threading.get_ident())
        return [{"iri": "http://purl.obolibrary.org/obo/XYZ_1", "label": name, "source": "OLS (xyz)"}] \
            if name.lower() == "frobnicator" else []
    monkeypatch.setattr(reuse, "_ols", ols)
    p = tmp_path / "farm.ttl"
    p.write_text(HEAD + "".join(f':T{i} a owl:Class ; rdfs:label "thing number {i}"@en .\n' for i in range(30))
                 + ':Frobnicator a owl:Class ; rdfs:label "frobnicator"@en .\n')
    _, r = check(str(p), evaluation=OFF)
    assert any("OLS (xyz)" in f.message for f in r.findings if f.rule == "OR029")
    assert len(seen) > 1                                                   # several worker threads


def test_concurrent_opening_of_a_new_database_does_not_race(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    for n in range(5):
        path = tmp_path / f"new{n}.sqlite3"

        def open_close(_):
            st = TermStore(path)
            st.close()
            return True
        with ThreadPoolExecutor(8) as pool:
            assert all(pool.map(open_close, range(8)))
        st = TermStore(path)
        try:
            assert st.db.execute("PRAGMA user_version").fetchone()[0] == 5
        finally:
            st.close()
