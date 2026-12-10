"""Arricchisce record editoriali incompleti verso lo schema canonico."""
from __future__ import annotations

from Tracegen_core.schema import SCHEMA_VERSION


def enrich_import_record(raw: dict, defaults: dict | None = None) -> dict:
    d = dict(defaults or {})
    rec = {**d, **raw}
    if "record_id" not in rec or not rec["record_id"]:
        sid = rec.get("source_record_id") or "UNK"
        rec["record_id"] = f"IT-{sid}"
    rec.setdefault("language", "it")
    rec.setdefault("schema_version", SCHEMA_VERSION)
    rec.setdefault("provenance", "AGENT_TRANSLATION")
    rec.setdefault("editorial_status", "PENDING_EDITORIAL_REVIEW")
    rec.setdefault("rights_status", "RIGHTS_UNKNOWN")
    rec.setdefault("content_type", "translation_candidate")
    if "source_id" not in rec and rec.get("source_record_id"):
        rec["source_id"] = rec["source_record_id"]
    return rec
