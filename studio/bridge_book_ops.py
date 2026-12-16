"""Helper Mix/book per bridge (limite 399 righe)."""
from __future__ import annotations

import json
from typing import Any

def validate_choice_payload(seq_json: str, page_json: str, form: str) -> dict[str, Any]:
    from studio.services import book_service as BS
    try:
        seq = json.loads(seq_json) if seq_json else []
        page = json.loads(page_json) if page_json else {}
    except json.JSONDecodeError:
        return {"ok": False, "reason": "bad_json"}
    return BS.validate_choice(seq, page, form)


def last_quality_report() -> dict[str, Any]:
    from studio.services.project_store import load_project
    rep = (load_project().get("quality") or {}).get("last_report") or {}
    return rep or {"ok": False, "reason": "nessun_report"}


def current_mix_payload() -> dict[str, Any]:
    from studio.services import mix_service as MX
    from studio.services.project_store import load_project

    proj = load_project()
    return {
        "ok": True,
        "mix": MX.effective_mix(proj),
        "snapshot_id": proj.get("snapshot_id"),
        "feasibility": MX.preview_feasibility(),
    }

