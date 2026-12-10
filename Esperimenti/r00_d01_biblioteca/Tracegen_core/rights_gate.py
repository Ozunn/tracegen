"""Gate diritti fail-closed via registro centrale."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG_PATH = ROOT / "sources" / "SOURCE_REGISTRY.json"
FALLBACK_REG = ROOT / "sources" / "registry.json"

_CACHE = None


def load_registry() -> dict:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    path = REG_PATH if REG_PATH.exists() else FALLBACK_REG
    data = json.loads(path.read_text(encoding="utf-8"))
    sources = {}
    for s in data.get("sources", []):
        sources[s["source_id"]] = s
    _CACHE = {"path": str(path), "sources": sources, "raw": data}
    return _CACHE


def evaluate_rights(rec: dict) -> dict:
    """Non fidarsi dell'autodichiarazione del record."""
    reg = load_registry()
    sid = rec.get("source_id")
    declared = rec.get("rights_status")
    editorial = rec.get("editorial_status")

    if editorial == "REJECTED":
        return {
            "ok": False,
            "effective_rights": "REJECTED",
            "reason": "editorial_rejected",
            "productive_corpus": False,
            "linguistic_candidate": False,
        }

    if not sid or sid not in reg["sources"]:
        return {
            "ok": False,
            "effective_rights": "RIGHTS_UNKNOWN",
            "reason": "source_not_in_registry",
            "productive_corpus": False,
            "linguistic_candidate": False,
        }

    src = reg["sources"][sid]
    reg_rights = src.get("rights_status") or "RIGHTS_UNKNOWN"
    # status inventati nel record non contano
    if declared and declared not in {
        "ADMISSIBLE",
        "RIGHTS_UNKNOWN",
        "UNKNOWN",
        "RESTRICTED",
        "REJECTED",
        "NON_COMMERCIAL_ONLY",
    }:
        return {
            "ok": False,
            "effective_rights": "RIGHTS_UNKNOWN",
            "reason": "declared_rights_bogus",
            "productive_corpus": False,
            "linguistic_candidate": False,
        }

    if reg_rights != "ADMISSIBLE":
        return {
            "ok": False,
            "effective_rights": reg_rights,
            "reason": f"registry:{reg_rights}",
            "productive_corpus": False,
            "linguistic_candidate": reg_rights not in {"REJECTED"},
        }

    # registry ADMISSIBLE: record non puo' auto-promuoversi oltre
    effective = "ADMISSIBLE"
    if declared in {"RIGHTS_UNKNOWN", "UNKNOWN", "RESTRICTED", "REJECTED", "NON_COMMERCIAL_ONLY"}:
        effective = declared
        return {
            "ok": False,
            "effective_rights": effective,
            "reason": "record_more_restrictive",
            "productive_corpus": False,
            "linguistic_candidate": effective != "REJECTED",
        }

    # PENDING_EDITORIAL_REVIEW = candidato sperimentale, NON produttivo
    production_ok = editorial in {"APPROVED", "APPROVED_WITH_EXCLUSIONS"}
    return {
        "ok": True,
        "effective_rights": effective,
        "reason": "registry_admissible",
        "productive_corpus": production_ok,
        "linguistic_candidate": True,
        "experimental_candidate": editorial in {
            "PENDING_EDITORIAL_REVIEW",
            "FIXTURE",
            "APPROVED",
            "APPROVED_WITH_EXCLUSIONS",
        },
        "editorially_approved": production_ok,
    }
