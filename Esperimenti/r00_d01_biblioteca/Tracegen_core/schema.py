"""Schema canonico importazione italiana Tracegen."""
from __future__ import annotations

REQUIRED = (
    "record_id",
    "text_it",
    "language",
    "provenance",
    "editorial_status",
    "rights_status",
    "schema_version",
)

OPTIONAL = (
    "source_id",
    "source_locator",
    "source_record_id",
    "content_type",
    "translation_scope",
    "source_span",
    "notes",
    "author",
    "translator",
    "work_title",
    "license_id",
)

SCHEMA_VERSION = "tracegen_it_import_v1"

ALLOWED_RIGHTS = {
    "ADMISSIBLE",
    "RIGHTS_UNKNOWN",
    "UNKNOWN",
    "RESTRICTED",
    "REJECTED",
    "NON_COMMERCIAL_ONLY",
}

ALLOWED_EDITORIAL = {
    "PENDING_EDITORIAL_REVIEW",
    "APPROVED",
    "APPROVED_WITH_EXCLUSIONS",
    "REJECTED",
    "QUARANTINE",
    "FIXTURE",
    "HISTORICAL",
}


def validate_record(rec: object) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not isinstance(rec, dict):
        return False, ["record_not_object"]
    for k in REQUIRED:
        if k not in rec:
            errors.append(f"missing:{k}")
            continue
        if rec[k] in (None, ""):
            errors.append(f"empty:{k}")
    text = rec.get("text_it")
    if "text_it" in rec and not isinstance(text, str):
        errors.append("type:text_it_not_str")
    for k in ("record_id", "language", "provenance", "editorial_status", "rights_status", "schema_version"):
        if k in rec and rec[k] is not None and not isinstance(rec[k], str):
            errors.append(f"type:{k}_not_str")
    if rec.get("language") not in (None, "it", "it-historical"):
        if rec.get("language") != "it":
            errors.append("language_not_it")
    if rec.get("schema_version") not in (None, SCHEMA_VERSION):
        if rec.get("schema_version") != SCHEMA_VERSION:
            errors.append("schema_version_mismatch")
    rs = rec.get("rights_status")
    if rs is not None and rs not in ALLOWED_RIGHTS:
        errors.append("rights_status_invalid")
    es = rec.get("editorial_status")
    if es is not None and es not in ALLOWED_EDITORIAL:
        errors.append("editorial_status_invalid")
    return (not errors), errors
