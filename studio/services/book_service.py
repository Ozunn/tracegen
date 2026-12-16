"""P6 — Book Studio sperimentale + protezione CURRENT + scelte su manifest."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

from studio.services.project_store import load_project, load_snapshot

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_TRACE = Path(__file__).resolve().parents[2]
if str(_LAB) not in sys.path:
    sys.path.insert(0, str(_LAB))
if str(_TRACE) not in sys.path:
    sys.path.insert(0, str(_TRACE))

CURRENT = _LAB / "book_studio" / "bundles" / "CURRENT_BOOK.json"


def current_hash() -> str:
    if not CURRENT.is_file():
        return ""
    h = hashlib.sha256()
    h.update(CURRENT.read_bytes())
    return h.hexdigest().upper()


def load_book_pages() -> dict[str, Any]:
    proj = load_project()
    sid = proj.get("snapshot_id")
    h0 = current_hash()
    if not sid:
        return {
            "ok": False,
            "pages": [],
            "reason": "nessuno_snapshot",
            "current_hash": h0,
            "experimental": True,
        }
    snap = load_snapshot(sid)
    if not snap:
        return {"ok": False, "pages": [], "reason": "snapshot_gone", "current_hash": h0}
    pages = list(snap.get("pages") or [])
    return {
        "ok": True,
        "snapshot_id": sid,
        "pages": pages,
        "pages_n": len(pages),
        "current_hash": h0,
        "label": "SNAPSHOT_CANDIDATE_EXPERIMENTAL",
        "touches_current": False,
        "CERTIFIED": False,
        "book_valid": snap.get("book_valid"),
        "status": snap.get("status"),
    }


def _resolve_page(snap: dict[str, Any], page: dict[str, Any]) -> dict[str, Any] | None:
    """Solo pagine presenti nel manifest snapshot (ignora payload frontend alterato)."""
    pages = list(snap.get("pages") or [])
    pid = page.get("page_id")
    if not pid:
        return None
    for p in pages:
        if p.get("page_id") == pid:
            return dict(p)
    return None


def validate_choice(
    seq: list[dict[str, Any]],
    page: dict[str, Any],
    form: str,
) -> dict[str, Any]:
    """Valida contro lo snapshot corrente, non contro dati frontend arbitrari."""
    proj = load_project()
    sid = proj.get("snapshot_id")
    if not sid:
        return {"ok": False, "reason": "nessuno_snapshot"}
    snap = load_snapshot(sid)
    if not snap:
        return {"ok": False, "reason": "snapshot_gone"}
    if page.get("snapshot_id") and page.get("snapshot_id") != sid:
        return {"ok": False, "reason": "snapshot_mismatch", "expected": sid}

    real = _resolve_page(snap, page)
    if real is None:
        return {
            "ok": False,
            "reason": "unknown_page_id",
            "message": "Pagina non presente nel manifest dello snapshot.",
        }
    # rifiuta family/symbol/forms alterati rispetto al manifest
    if page.get("family_id") and page.get("family_id") != real.get("family_id"):
        return {"ok": False, "reason": "family_tampered"}
    if page.get("symbol") and page.get("symbol") != real.get("symbol"):
        return {"ok": False, "reason": "symbol_tampered"}
    form_l = (form or "").strip()
    forms = list(real.get("forms") or [])
    if form_l not in forms:
        return {"ok": False, "reason": "form_not_on_page", "forms": forms}

    fam = real.get("family_id")
    path = list(real.get("path") or [])
    if not path:
        return {"ok": False, "reason": "path_missing"}

    if not seq:
        exp = path[0]
        if real.get("symbol") != exp:
            return {
                "ok": False,
                "reason": "wrong_symbol",
                "expected": exp,
                "got": real.get("symbol"),
                "message": f"Inizia da una pagina con simbolo {exp}.",
            }
        return {
            "ok": True,
            "next": path[1] if len(path) > 1 else None,
            "page_id": real.get("page_id"),
            "snapshot_id": sid,
            "occurrence_id": real.get("occurrence_id"),
        }

    # prefisso: stessa famiglia e passi coerenti con path
    if any(s.get("family_id") != fam for s in seq):
        return {"ok": False, "reason": "family_contamination"}
    for i, step in enumerate(seq):
        if i >= len(path):
            return {"ok": False, "reason": "prefix_overflow"}
        if step.get("symbol") != path[i]:
            return {"ok": False, "reason": "prefix_symbol_mismatch", "step": i}
        # parola del passo deve esistere su una pagina reale di quel simbolo
        ok_word = False
        for p in snap.get("pages") or []:
            if p.get("family_id") == fam and p.get("symbol") == path[i]:
                if step.get("form") in (p.get("forms") or []):
                    ok_word = True
                    break
        if not ok_word:
            return {"ok": False, "reason": "prefix_form_not_in_manifest", "step": i}

    step_n = len(seq)
    if step_n >= len(path):
        return {"ok": False, "reason": "complete", "message": "Traccia completa."}
    exp = path[step_n]
    if real.get("symbol") != exp:
        return {
            "ok": False,
            "reason": "wrong_symbol",
            "expected": exp,
            "got": real.get("symbol"),
        }
    return {
        "ok": True,
        "next": path[step_n + 1] if step_n + 1 < len(path) else None,
        "page_id": real.get("page_id"),
        "snapshot_id": sid,
        "occurrence_id": real.get("occurrence_id"),
    }


def load_oracle_book() -> dict[str, Any]:
    from studio.services.scale_diagnostic import active_payload

    active = active_payload()
    if active is not None:
        return active
    from studio.services.alias_b001_book_current import ensure

    return ensure()


def export_oracle_pdf(path: str) -> dict[str, Any]:
    from studio.services.scale_diagnostic import export_active, has_active

    if has_active():
        return export_active(path)
    from studio.services.alias_b001_book_current import export_current

    return export_current(path)


def export_pdf_stub(path: str) -> dict[str, Any]:
    from studio.services.pdf_export import export_snapshot_pdf

    return export_snapshot_pdf(path)


def promote_current_blocked() -> dict[str, Any]:
    return {
        "ok": False,
        "blocked": True,
        "reason": "promote_requires_independent_PASS_and_author_GO",
        "current_hash": current_hash(),
        "message": "CURRENT resta protetto. Nessuna promozione automatica in 035.",
    }
