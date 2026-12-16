"""Controllo del collegamento job, snapshot e PDF. Un file alterato non passa."""
from __future__ import annotations

from typing import Any

RULES_VERSION = "tg-scale-02-reggenza-articolata"


def check_link(snapshot: dict[str, Any], pdf_sha256: str, pointer: dict[str, Any]) -> dict[str, Any]:
    reasons = []
    if str(pointer.get("snapshot_id") or "") != str(snapshot.get("snapshot_id") or ""):
        reasons.append("snapshot_discordante")
    expected = str(snapshot.get("pdf_sha256") or "")
    if not expected or expected != pdf_sha256:
        reasons.append("pdf_alterato")
    if snapshot.get("schema") in {
        "tracegen_tg_scale_02_snapshot_v1",
        "tracegen_tg_scale_03_snapshot_v1",
        "tracegen_tg_scale_04_snapshot_v1",
        "tracegen_tg_scale_05_snapshot_v1",
        "tracegen_tg_scale_06_snapshot_v1",
    }:
        if snapshot.get("rules_version") != pointer.get("rules_version"):
            reasons.append("regole_diverse")
        if snapshot.get("input_sha256") != pointer.get("input_sha256"):
            reasons.append("input_diverso")
        banks = snapshot.get("domains") or []
        if not isinstance(banks, list) or not banks:
            reasons.append("domini_assenti")
    return {"ok": not reasons, "reasons": reasons, "production_allowed": False}
