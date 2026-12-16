"""Catena di provenienza parola (mandato 036): sorgente→alias→spezza→famiglia→pagina→PDF."""
from __future__ import annotations

from typing import Any

from studio.services.project_store import load_project, load_snapshot


def trace_form(form: str, *, snapshot_id: str | None = None) -> dict[str, Any]:
    """Ricostruisce la provenienza di una forma ortografica nel progetto/snapshot."""
    needle = (form or "").casefold().strip()
    if not needle:
        return {"ok": False, "reason": "empty_form"}
    proj = load_project()
    sid = snapshot_id or proj.get("snapshot_id")
    snap = load_snapshot(str(sid)) if sid else None

    token_hits = [
        t
        for t in (proj.get("tokens") or [])
        if str(t.get("form") or "").casefold() == needle
    ]
    chains: list[dict[str, Any]] = []
    phrases = {p.get("id"): p for p in (proj.get("phrases") or [])}
    aliases = proj.get("aliases") or {}

    for t in token_hits[:40]:
        pid = t.get("phrase_id")
        ph = phrases.get(pid) or {}
        al = aliases.get(pid) or {}
        page_hits = []
        if snap:
            for page in snap.get("pages") or []:
                forms = [str(x).casefold() for x in (page.get("forms") or [])]
                if needle in forms:
                    page_hits.append(
                        {
                            "page_id": page.get("page_id"),
                            "family_id": page.get("family_id"),
                            "symbol": page.get("symbol"),
                            "path": page.get("path"),
                            "position": forms.index(needle),
                        }
                    )
        chains.append(
            {
                "source": {
                    "phrase_id": pid,
                    "text": ph.get("text"),
                    "source_file": ph.get("source") or ph.get("provenance"),
                    "rights": ph.get("rights"),
                    "screen": (ph.get("screen") or {}).get("status"),
                },
                "alias": {
                    "text": al.get("alias") or t.get("alias"),
                    "status": al.get("status") or t.get("alias_status"),
                    "version": al.get("version"),
                    "author": al.get("author"),
                    "not_certified": al.get("not_certified", True),
                },
                "token": {
                    "token_id": t.get("token_id"),
                    "form": t.get("form"),
                    "role": t.get("role"),
                    "lemmas": t.get("lemmas"),
                    "pos": t.get("pos"),
                    "unknown_morph": t.get("unknown_morph"),
                },
                "pages": page_hits,
                "snapshot_id": sid,
            }
        )

    return {
        "ok": True,
        "form": form,
        "n_token_hits": len(token_hits),
        "n_chains": len(chains),
        "chains": chains,
        "snapshot_id": sid,
        "snapshot_present": snap is not None,
        "pdf_note": "stessa forma deve comparire nel PDF dello snapshot se pages non vuote",
    }
