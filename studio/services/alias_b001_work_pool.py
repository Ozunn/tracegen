"""Pool di lavoro distinto dal pool stampabile.

Valida un export gia' scritto. Non crea decisioni, non toglie lo staging,
non forza il guard e non promuove CURRENT.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any


def manifest_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_manifest_hash(items_path: Path, sha_path: Path) -> str:
    """Controlla l'impronta del manifest prima di usarlo."""
    expected = sha_path.read_text(encoding="utf-8").strip().split()[0]
    if manifest_digest(items_path) != expected:
        raise ValueError("manifest_hash_mismatch")
    return expected


def validate_existing_export(
    payload: dict,
    items: list[dict],
    items_path: Path,
    sha_path: Path,
) -> list[dict]:
    """Solo validazione. Il chiamante non deve scrivere decisioni finte sul vivo."""
    from studio.services.porte_contract_evidence import validate_author_decisions

    expected = require_manifest_hash(items_path, sha_path)
    return validate_author_decisions(payload, items, expected)


def _no(reason: str) -> dict[str, Any]:
    return {
        "work_pool": False,
        "printable": False,
        "production_candidate": False,
        "production_allowed": False,
        "current": False,
        "guard": reason,
        "staging_lot": "",
    }


def consider(
    row: dict[str, Any],
    decision: dict[str, Any] | None,
    *,
    rights_verified: bool,
    door_ready: bool,
) -> dict[str, Any]:
    """Candidato di lavoro se l'autore ha accettato e i diritti sono stati ricontrollati.

    Il contratto di ricombinazione puo' restare sconosciuto.
    La candidatura alla produzione chiede la porta intera, e anche allora
    lo staging resta e il pool stampabile resta chiuso.
    """
    from studio.services.alias_staging_guard import block_reason

    if not isinstance(row, dict) or not row.get("staging_lot"):
        return _no("manca_lo_staging")
    guard = block_reason(row) or "STAGING_ONLY"
    accept = (
        isinstance(decision, dict)
        and decision.get("editorial_decision") == "ACCEPT"
        and decision.get("production_allowed") is False
    )
    work = bool(accept and rights_verified is True and guard == "STAGING_ONLY")
    return {
        "work_pool": work,
        "printable": False,
        "production_candidate": bool(work and door_ready is True),
        "production_allowed": False,
        "current": False,
        "guard": guard,
        "staging_lot": row.get("staging_lot"),
    }
