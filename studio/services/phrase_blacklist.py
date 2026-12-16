"""Blacklist FRASI (intera unita'), separata dal rastrello (forme/parole/caratteri).

Motivo: il rastrello nasconde per token; qui si escludono frasi intere senza senso
(OCR spezzato, frammenti, non autonome) senza inquinare la blacklist morfologica.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from studio.services import exclusion_registry as EX
from studio.services.corpus_ocr import still_broken
from studio.services.phrase_library import remove_phrase
from studio.services.project_store import load_project, save_project

ROOT = Path(__file__).resolve().parents[2]
REMOVED_LOG = ROOT / "studio" / "data" / "phrase_blacklist_removed.jsonl"

REASON = "phrase_blacklist"
RULE = "phrase_blacklist.v1"

_HARD = frozenset(
    {
        "short_non_autonomous",
        "tiny_tokens",
        "spaced_letters",
        "too_few_letters",
        "empty",
        "truncated_meta",
        "unclosed_bracket",
    }
)


def score_phrase(text: str) -> list[str]:
    """Euristiche deterministiche (no LLM) sulla frase intera."""
    t = (text or "").strip()
    reasons: list[str] = []
    if not t:
        return ["empty"]
    if len(t) < 12 and t.endswith((".", "…", "...")):
        reasons.append("short_non_autonomous")
    toks = re.findall(r"[\w'’àèéìòù]+", t, flags=re.I)
    if toks and len(toks) <= 3 and (sum(len(x) for x in toks) / len(toks)) <= 2.5:
        reasons.append("tiny_tokens")
    if re.fullmatch(r"(?:\S\s+){1,8}\S\.?$", t):
        reasons.append("spaced_letters")
    letters = sum(1 for c in t if c.isalpha())
    if letters and letters < 6 and len(t) <= 20:
        reasons.append("too_few_letters")
    if "testo interrotto" in t.casefold():
        reasons.append("truncated_meta")
    # [a]/[re] editoriali chiusi OK; parentesi aperta spezza il testo = spazzatura.
    if "[" in t and "]" not in t:
        reasons.append("unclosed_bracket")
    if still_broken(t) and len(t) < 48:
        reasons.append("ocr_short")
    return reasons


def is_nonsense(text: str) -> bool:
    return bool(set(score_phrase(text)) & _HARD)


def blocked_ids(proj: dict[str, Any] | None = None) -> set[str]:
    p = proj if proj is not None else load_project()
    reg = p.get("exclusion_registry")
    if not isinstance(reg, list):
        return set()
    out: set[str] = set()
    for r in reg:
        if (
            r.get("status") == "ACTIVE"
            and r.get("object_type") == "frase"
            and (r.get("reason_code") or "") == REASON
        ):
            key = str(r.get("key") or "").strip()
            if key:
                out.add(key)
    return out


def list_entries(*, include_inactive: bool = False) -> dict[str, Any]:
    status = "" if include_inactive else "ACTIVE"
    raw = EX.list_exclusions(object_type="frase", status=status, query="")
    rows = [
        r
        for r in (raw.get("rows") or [])
        if (r.get("reason_code") or "") == REASON
    ]
    return {"ok": True, "rows": rows, "n": len(rows)}


def add_phrase(
    phrase_id: str,
    *,
    text: str = "",
    reasons: list[str] | None = None,
    evidence: str = "",
) -> dict[str, Any]:
    pid = (phrase_id or "").strip()
    if not pid:
        return {"ok": False, "reason": "phrase_id_empty"}
    why = ",".join(reasons or []) or "manual"
    return EX.add_exclusion(
        object_type="frase",
        key=pid,
        reason_code=REASON,
        reason_text=f"Blacklist frasi: {why}",
        origin="POLICY" if reasons else "MANUALE",
        rule=RULE,
        evidence=(evidence or text or "")[:240],
    )


def remove_entry(phrase_id: str) -> dict[str, Any]:
    """Toglie dalla blacklist frasi (non ripristina se hard-remove gia' fatto)."""
    pid = (phrase_id or "").strip()
    if not pid:
        return {"ok": False, "reason": "phrase_id_empty"}
    proj = load_project()
    reg = EX._ensure(proj)
    found = ""
    for r in reg:
        if (
            r.get("status") == "ACTIVE"
            and r.get("object_type") == "frase"
            and (r.get("reason_code") or "") == REASON
            and str(r.get("key") or "") == pid
        ):
            found = str(r.get("id") or "")
            break
    if not found:
        return {"ok": False, "reason": "not_found"}
    # restore_exclusion = disattiva la riga nel registro (nome storico).
    return EX.restore_exclusion(found)


def scan_candidates() -> dict[str, Any]:
    proj = load_project()
    already = blocked_ids(proj)
    purge: list[dict[str, Any]] = []
    keep_fix: list[dict[str, Any]] = []
    for row in proj.get("phrases") or []:
        if not isinstance(row, dict):
            continue
        pid = str(row.get("id") or "")
        text = str(row.get("text") or "")
        rs = score_phrase(text)
        if not rs:
            continue
        item = {
            "phrase_id": pid,
            "text": text,
            "reasons": rs,
            "already_blocked": pid in already,
        }
        if bool(set(rs) & _HARD):
            purge.append(item)
        else:
            keep_fix.append(item)
    return {
        "ok": True,
        "purge_n": len(purge),
        "keep_fix_n": len(keep_fix),
        "purge": purge,
        "keep_fix": keep_fix,
        "already_blocked_n": len(already),
    }


def _append_removed(row: dict[str, Any]) -> None:
    REMOVED_LOG.parent.mkdir(parents=True, exist_ok=True)
    with REMOVED_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def purge_nonsense(*, hard_remove: bool = True) -> dict[str, Any]:
    """Metti in blacklist frasi e, se hard_remove, elimina dal progetto (con log)."""
    scan = scan_candidates()
    blocked = 0
    removed = 0
    skipped = 0
    details: list[dict[str, Any]] = []
    for item in scan.get("purge") or []:
        pid = str(item.get("phrase_id") or "")
        text = str(item.get("text") or "")
        rs = list(item.get("reasons") or [])
        if not pid:
            skipped += 1
            continue
        if item.get("already_blocked") and not hard_remove:
            skipped += 1
            continue
        add = add_phrase(pid, text=text, reasons=rs, evidence=text)
        if add.get("ok"):
            blocked += 1
        if hard_remove:
            _append_removed(
                {
                    "ts": time.time(),
                    "phrase_id": pid,
                    "text": text,
                    "reasons": rs,
                }
            )
            out = remove_phrase(pid)
            if out.get("removed"):
                removed += 1
        details.append(
            {
                "phrase_id": pid,
                "text": text[:80],
                "reasons": rs,
                "add": add.get("ok"),
                "removed": bool(hard_remove),
            }
        )
    return {
        "ok": True,
        "hard_remove": hard_remove,
        "candidates": scan.get("purge_n"),
        "blocked": blocked,
        "removed": removed,
        "skipped": skipped,
        "keep_fix_n": scan.get("keep_fix_n"),
        "details": details,
        "log": str(REMOVED_LOG) if hard_remove else "",
    }
