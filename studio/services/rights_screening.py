"""Screening diritti frase (036 REV.A) — fail-closed, no auto-APPROVED."""
from __future__ import annotations

import re
from typing import Any

_LICENSE_PD = re.compile(r"^PD-IT-UE-translator-\d{4}", re.IGNORECASE)
_SENSITIVE_MARKERS = (
    "tagore",
    "castellani",
    "uccelli_migranti",
    "regola_celeste",
    "ia_tagore",
    "ia_castellani",
)


def _blob(ph: dict[str, Any]) -> str:
    parts = (
        ph.get("source"),
        ph.get("provenance"),
        ph.get("source_path"),
        ph.get("source_url"),
        ph.get("license"),
    )
    return " ".join(str(x or "") for x in parts).casefold()


def _sensitive_source(ph: dict[str, Any]) -> bool:
    b = _blob(ph)
    return any(m in b for m in _SENSITIVE_MARKERS)


def edition_translator_verified(ph: dict[str, Any]) -> bool:
    if ph.get("rights_verified") is True or ph.get("translator_verified") is True:
        return True
    lic = str(ph.get("license") or "").strip()
    return bool(_LICENSE_PD.match(lic))


def evaluate_phrase_rights(ph: dict[str, Any]) -> dict[str, Any]:
    """Non promuove ADMISSIBLE importato a corpus produttivo senza evidenza."""
    rights = str(ph.get("rights") or "").strip()
    sensitive = _sensitive_source(ph)
    verified = edition_translator_verified(ph)

    if not rights:
        return {
            "effective": "UNSPECIFIED",
            "productive_corpus": False,
            "quarantine": False,
            "reason": "no_rights_field",
            "sensitive_source": sensitive,
            "edition_verified": verified,
        }

    if rights in {"author_owned", "catalog"}:
        return {
            "effective": rights.upper() if rights == "author_owned" else "CATALOG",
            "productive_corpus": rights == "author_owned",
            "quarantine": False,
            "reason": "declared_author_or_catalog",
            "sensitive_source": sensitive,
            "edition_verified": verified,
        }

    if rights == "ADMISSIBLE":
        if sensitive and not verified:
            return {
                "effective": "RIGHTS_UNVERIFIED",
                "productive_corpus": False,
                "quarantine": True,
                "reason": "sensitive_source_missing_edition_or_translator_proof",
                "sensitive_source": True,
                "edition_verified": False,
            }
        return {
            "effective": "ADMISSIBLE_PENDING_REVIEW",
            "productive_corpus": False,
            "quarantine": False,
            "reason": "admissible_requires_explicit_review_not_auto_productive",
            "sensitive_source": sensitive,
            "edition_verified": verified,
        }

    if rights in {"RIGHTS_UNKNOWN", "UNKNOWN", "RESTRICTED", "REJECTED"}:
        return {
            "effective": rights if rights != "UNKNOWN" else "RIGHTS_UNKNOWN",
            "productive_corpus": False,
            "quarantine": True,
            "reason": f"rights_flag_{rights.lower()}",
            "sensitive_source": sensitive,
            "edition_verified": verified,
        }

    return {
        "effective": "RIGHTS_UNVERIFIED",
        "productive_corpus": False,
        "quarantine": True,
        "reason": "unrecognized_rights_label",
        "sensitive_source": sensitive,
        "edition_verified": verified,
    }


def summarize_rights(phrases: list[dict[str, Any]]) -> dict[str, int]:
    out: dict[str, int] = {}
    for ph in phrases:
        rs = ph.get("rights_screen") or evaluate_phrase_rights(ph)
        key = str(rs.get("effective") or "UNKNOWN")
        out[key] = out.get(key, 0) + 1
    return out