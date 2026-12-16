"""Registro 173 proprieta' LMP_FIELDS.json — non ridotto."""
from __future__ import annotations

import json
from pathlib import Path

TRACE = Path(__file__).resolve().parents[3]
FIELDS_PATH = TRACE / "Evergreen" / "LMP" / "LMP_FIELDS.json"


def load_fields_registry() -> dict:
    data = json.loads(FIELDS_PATH.read_text(encoding="utf-8"))
    fields = data.get("fields") or []
    by_area: dict[str, list] = {}
    for f in fields:
        fid = f.get("field_id") or ""
        area = fid.split(".", 1)[0] if "." in fid else "other"
        by_area.setdefault(area, []).append(f)
    return {
        "schema_version": data.get("schema_version"),
        "status": data.get("status"),
        "fact_statuses": data.get("fact_statuses"),
        "fact_required_metadata": data.get("fact_required_metadata"),
        "fields_n": len(fields),
        "fields": fields,
        "by_area": {k: len(v) for k, v in sorted(by_area.items())},
        "by_area_fields": by_area,
        "source_path": str(FIELDS_PATH.relative_to(TRACE)),
        "NOTE": "registro estensibile; nessuna proprieta' qui e' acquisita di per se'",
    }


def empty_fact(field_id: str, entity_id: str, scope: str, **kwargs) -> dict:
    """Fatto LMP con metadati obbligatori; default UNKNOWN."""
    meta = {
        "field_id": field_id,
        "entity_id": entity_id,
        "scope": scope,
        "value": kwargs.get("value"),
        "status": kwargs.get("status", "UNKNOWN"),
        "evidence_id": kwargs.get("evidence_id"),
        "source_version": kwargs.get("source_version"),
        "source_locator": kwargs.get("source_locator"),
        "method": kwargs.get("method"),
        "parameters": kwargs.get("parameters") or {},
        "domain": kwargs.get("domain", "it"),
        "license": kwargs.get("license"),
        "validation_status": kwargs.get("validation_status", "NOT_VALIDATED"),
        "commercial_use_status": kwargs.get("commercial_use_status", "UNKNOWN"),
        "timestamp": kwargs.get("timestamp"),
    }
    if meta["status"] == "NOT_APPLICABLE" and not kwargs.get("na_reason"):
        meta["na_reason_missing"] = True
    if kwargs.get("na_reason"):
        meta["na_reason"] = kwargs["na_reason"]
    return meta
