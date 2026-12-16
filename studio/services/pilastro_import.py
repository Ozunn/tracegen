"""Import staging PILASTRO_ORIGINALE / ORIGINAL_READY (non certifica, non CURRENT)."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from studio.services.project_store import load_project, new_phrase_id, save_project

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "studio" / "data" / "pilastri_staging"


def _sha(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def _norm_role(role: str) -> str:
    r = (role or "").strip().upper()
    if r in ("RIFLESSIONE", "RIFLESSIONI", "REFLECTION"):
        return "RIFLESSIONE"
    if r in ("CONSIGLIO_DIRETTO", "CONSIGLIO", "CONSIGLI_DIRETTI"):
        return "CONSIGLIO_DIRETTO"
    return "UNKNOWN"


def load_p000_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        rows.append(json.loads(ln))
    return rows


def validate_pilastro_row(row: dict[str, Any]) -> dict[str, Any]:
    text = str(row.get("text") or "").strip()
    issues = []
    if not text:
        issues.append("empty_text")
    if not row.get("id"):
        issues.append("missing_id")
    role = _norm_role(str(row.get("role") or ""))
    if role == "UNKNOWN":
        issues.append("role_unknown")
    rights = str(row.get("rights_status") or row.get("rights") or "")
    if rights.upper() in ("RIGHTS_UNKNOWN", "UNKNOWN", ""):
        # P000 dichiara composizione originale: non auto-APPROVED
        pass
    prov = row.get("provenance")
    if not isinstance(prov, dict):
        issues.append("provenance_missing")
    return {
        "ok": not issues,
        "issues": issues,
        "role": role,
        "text": text,
        "text_sha256": str(row.get("text_sha256") or _sha(text)),
    }


def import_pilastri_staging(
    path: str | Path,
    *,
    mark_original_ready: bool = False,
    into_project_aliases: bool = False,
) -> dict[str, Any]:
    """Importa JSONL in staging. into_project_aliases=False di default (no produttivo)."""
    p = Path(path)
    if not p.is_file():
        return {"ok": False, "reason": "file_missing", "path": str(p)}
    raw_rows = load_p000_jsonl(p)
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen_hash: set[str] = set()
    dup = 0
    for row in raw_rows:
        v = validate_pilastro_row(row)
        h = v["text_sha256"]
        if h in seen_hash:
            dup += 1
            rejected.append({**row, "reject": "duplicate_text"})
            continue
        seen_hash.add(h)
        if not v["ok"]:
            rejected.append({**row, "reject": v["issues"]})
            continue
        rec = {
            "id": str(row.get("id")),
            "text": v["text"],
            "text_sha256": h,
            "role": v["role"],
            "theme": row.get("theme") or "",
            "subtheme": row.get("subtheme") or "",
            "source_channel": "PILASTRO_ORIGINALE",
            "provenance": row.get("provenance"),
            "rights_status": row.get("rights_status") or "AUTHOR_DECLARED_PENDING",
            "review_state": row.get("review_state") or "CANDIDATO",
            "eligibility": row.get("eligibility") or "STAGING",
            "sanity_axes": row.get("sanity_axes") or {},
            "tipo": "ORIGINAL_READY" if mark_original_ready else "PILASTRO_CANDIDATO",
            # mai APPROVED_AUTHOR automatico per GPT
            "approved_author": False,
        }
        if mark_original_ready and rec["review_state"] == "CANDIDATO":
            rec["tipo"] = "PILASTRO_CANDIDATO"
            rec["note"] = "ORIGINAL_READY richiede revisione umana"
        accepted.append(rec)
    STAGE.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out = STAGE / f"pilastri_{stamp}.jsonl"
    out.write_text(
        "\n".join(json.dumps(x, ensure_ascii=False) for x in accepted)
        + ("\n" if accepted else ""),
        encoding="utf-8",
    )
    roles = {"RIFLESSIONE": 0, "CONSIGLIO_DIRETTO": 0, "UNKNOWN": 0}
    for a in accepted:
        roles[a["role"]] = roles.get(a["role"], 0) + 1
    result: dict[str, Any] = {
        "ok": True,
        "path": str(out),
        "n_in": len(raw_rows),
        "n_accepted": len(accepted),
        "n_rejected": len(rejected),
        "duplicates": dup,
        "roles": roles,
        "ratio_note": "80/20 sul libro composabile; qui solo conteggio staging",
        "into_project": False,
    }
    if into_project_aliases:
        # solo staging mirror: frasi in lista + alias non produttivi
        proj = load_project()
        aliases = proj.setdefault("aliases", {})
        phrases = proj.setdefault("phrases", [])
        if not isinstance(phrases, list):
            return {"ok": False, "reason": "phrases_not_list"}
        n_ph = n_al = 0
        for rec in accepted:
            pid = new_phrase_id()
            phrases.append(
                {
                    "id": pid,
                    "text": rec["text"],
                    "author": "pilastro_staging",
                    "collection_id": "PILASTRO_STAGING",
                    "screen": {"ok_mechanical": True, "reasons": []},
                    "pilastro": rec,
                }
            )
            n_ph += 1
            aid = f"alias_{pid}"
            aliases[aid] = {
                "id": aid,
                "phrase_id": pid,
                "alias": rec["text"],
                "status": "BOZZA",
                "locked": False,
                "not_certified": True,
                "identity_status": "IDENTITY_UNREVIEWED",
                "tipo": rec["tipo"],
                "source_channel": "PILASTRO_ORIGINALE",
                "role": rec["role"],
                "provenance": rec["provenance"],
                "approved_author": False,
            }
            n_al += 1
        save_project(proj)
        result["into_project"] = True
        result["phrases_added"] = n_ph
        result["aliases_added"] = n_al
        result["warning"] = "staging_in_project_not_certified_not_original_ready"
    return result


def default_p000_path() -> Path:
    return (
        ROOT
        / "studio"
        / "data"
        / "goldprep"
        / "p000_staging"
        / "extracted"
        / "P000_GPT01.jsonl"
    )
