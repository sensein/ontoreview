"""Streaming reader for the OBO flat-file format (``.obo``).

Large OBO ontologies (NCBITaxon, PR, ChEBI, NCIT, GO, …) are hundreds of MB to GB as OWL; loading
them with rdflib needs many GB of memory. Their ``.obo`` release carries what the term database
stores (id, name, obsolete flag) and is read here line by line, so memory stays small whatever the
size. OBO ids are turned into IRIs the way the OBO-to-OWL mapping does: an ``idspace`` declared in
the header, an override from the catalog, or ``http://purl.obolibrary.org/obo/PREFIX_LOCAL``.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator

from rdflib.namespace import OWL

OBO = "http://purl.obolibrary.org/obo/"
CLASS = str(OWL.Class)
OBJECT_PROPERTY = str(OWL.ObjectProperty)
_QUOTED = re.compile(r'^"((?:[^"\\]|\\.)*)"')
_PV = re.compile(r'^(\S+)\s+(?:"((?:[^"\\]|\\.)*)"|(\S+))')


def _unescape(s: str) -> str:
    return re.sub(r"\\(.)", r"\1", s)


def id_to_iri(obo_id: str, idspaces: dict[str, str]) -> str | None:
    """``UBERON:0000955`` → ``http://purl.obolibrary.org/obo/UBERON_0000955``; None for unprefixed ids."""
    if obo_id.startswith(("http://", "https://")):
        return obo_id
    if ":" not in obo_id:
        return None                    # e.g. a Typedef "part_of": its real IRI is in an xref
    prefix, local = obo_id.split(":", 1)
    if not prefix or not local:
        return None
    return idspaces.get(prefix, f"{OBO}{prefix}_") + local


def read_obo(lines: Iterable[str], idspaces: dict[str, str] | None = None) -> tuple[dict, Iterator[tuple]]:
    """(header metadata, rows) of an OBO file; rows are ``(iri, types, labels, deprecated)``.

    The header is read eagerly; the rows lazily, so a multi-GB file is never held in memory.
    """
    it = iter(lines)
    header: dict = {"idspaces": dict(idspaces or {}), "property_values": []}
    first_stanza = None
    for raw in it:
        line = raw.rstrip("\n\r")
        if line.startswith("["):
            first_stanza = line.strip()
            break
        tag, _, value = line.partition(":")
        value = value.strip()
        if tag == "idspace":
            parts = value.split()
            if len(parts) >= 2:
                header["idspaces"].setdefault(parts[0], parts[1])
        elif tag == "property_value":
            header["property_values"].append(value)
        elif tag in ("format-version", "data-version", "ontology", "date", "default-namespace", "remark"):
            header.setdefault(tag, value)

    def rows() -> Iterator[tuple]:
        stanza, fields = first_stanza, {}

        def emit():
            if stanza not in ("[Term]", "[Typedef]") or "id" not in fields:
                return None
            iri = id_to_iri(fields["id"], header["idspaces"])
            if iri is None:
                return None
            types = [CLASS if stanza == "[Term]" else OBJECT_PROPERTY]
            labels = [fields["name"]] if fields.get("name") else []
            return iri, types, labels, fields.get("is_obsolete") == "true"

        for raw in it:
            line = raw.rstrip("\n\r")
            if line.startswith("["):
                row = emit()
                if row:
                    yield row
                stanza, fields = line.strip(), {}
                continue
            if not line or line.startswith("!"):
                continue
            tag, _, value = line.partition(":")
            if tag in ("id", "name", "is_obsolete") and tag not in fields:
                value = value.strip()
                if tag == "name":
                    value = re.sub(r"\s+\{.*\}\s*$", "", value)         # trailing qualifiers {…}
                    value = _unescape(value)
                fields[tag] = value
        row = emit()
        if row:
            yield row

    return header, rows()


def header_metadata(header: dict) -> dict:
    """Provenance fields of an OBO header, in the shape :meth:`TermStore.save` records for RDF."""
    onto = header.get("ontology")
    data_version = header.get("data-version")
    meta: dict = {"format": "obo", "obo_format_version": header.get("format-version"),
                  "data_version": data_version, "ontology_iris": [f"{OBO}{onto}.owl"] if onto else [],
                  "version_iris": [], "version_info": [], "licenses": [], "rights": [], "title": None,
                  "imports_not_loaded": []}
    if data_version:
        meta["version_info"] = [data_version]
        if data_version.endswith((".owl", ".obo")):          # a release path, e.g. releases/2026-10-01/pato.obo
            path = data_version
            if not path.startswith("http") and onto and path.startswith("releases/"):
                path = f"{onto}/{path}"
            meta["version_iris"] = [path if path.startswith("http") else f"{OBO}{path}"]
    for pv in header.get("property_values", []):
        m = _PV.match(pv)
        if not m:
            continue
        prop, value = m.group(1), _unescape(m.group(2)) if m.group(2) is not None else m.group(3)
        if prop.endswith(("/license", ":license")):
            meta["licenses"].append(value)
        elif prop.endswith(("/title", ":title")) and not meta["title"]:
            meta["title"] = value
        elif prop.endswith(("/rights", ":rights")):
            meta["rights"].append(value)
    return meta


__all__ = ["header_metadata", "id_to_iri", "read_obo"]
