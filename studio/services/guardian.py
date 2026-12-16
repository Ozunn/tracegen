"""Guardian indipendente (mandato 036 G7) — non ripete solo ok del produttore."""
from __future__ import annotations

import time
from typing import Any

from studio.services.project_store import load_project, load_snapshot


def _status(ok: bool, *, partial: bool = False, blocked: bool = False) -> str:
    if blocked:
        return "BLOCKED"
    if partial:
        return "PARTIAL"
    return "PASS" if ok else "FAIL"


def check_project_consistency() -> dict[str, Any]:
    """Pre/post condizioni su progetto corrente (staging o live)."""
    proj = load_project()
    issues: list[dict[str, Any]] = []
    pipe = proj.get("pipeline") or {}
    snap_id = proj.get("snapshot_id")
    snap = load_snapshot(snap_id) if snap_id else None

    if snap_id and snap is None:
        issues.append(
            {
                "code": "snapshot_gone",
                "level": "FAIL",
                "message": f"snapshot_id={snap_id} assente su disco",
                "station": "Libro",
            }
        )
    if snap is not None:
        mix_now = dict(proj.get("mix") or {})
        mix_snap = dict(snap.get("mix") or {})
        for k in ("n_pages", "density", "family_balance", "max_occ", "words_per_page"):
            if k in mix_snap and mix_now.get(k) != mix_snap.get(k):
                issues.append(
                    {
                        "code": "mix_drift",
                        "level": "OBSOLETO",
                        "message": f"mix.{k} cambiato rispetto allo snapshot",
                        "station": "Mix",
                        "expected": mix_snap.get(k),
                        "observed": mix_now.get(k),
                    }
                )
        if pipe.get("P4") == "stale" or pipe.get("P5") == "stale":
            issues.append(
                {
                    "code": "pipeline_stale",
                    "level": "OBSOLETO",
                    "message": "pipeline P4/P5 stale: snapshot non corrente",
                    "station": "Mix",
                    "pipeline": {k: pipe.get(k) for k in ("P4", "P5", "P6")},
                }
            )

    # blacklist vs exclusion registry mirror
    bl = {
        str(x).casefold()
        for x in ((proj.get("vocabulary") or {}).get("blacklist") or [])
    }
    reg = proj.get("exclusion_registry") or []
    active_forms = {
        str(r.get("key") or "").casefold()
        for r in reg
        if r.get("status") == "ACTIVE" and r.get("object_type") == "forma"
    }
    if active_forms - bl:
        issues.append(
            {
                "code": "exclusion_not_mirrored",
                "level": "PARTIAL",
                "message": "esclusioni ACTIVE non tutte in blacklist legacy",
                "station": "Vocabolario",
                "n": len(active_forms - bl),
            }
        )

    # tokens without phrase
    ids = {p.get("id") for p in (proj.get("phrases") or [])}
    orphan = [
        t.get("token_id")
        for t in (proj.get("tokens") or [])
        if t.get("phrase_id") not in ids
    ]
    if orphan:
        issues.append(
            {
                "code": "orphan_tokens",
                "level": "FAIL",
                "message": "token con phrase_id assente",
                "station": "Spezza",
                "n": len(orphan),
            }
        )

    levels = {i["level"] for i in issues}
    if "FAIL" in levels or "snapshot_gone" in {i.get("code") for i in issues}:
        st = "FAIL"
    elif "BLOCKED" in levels:
        st = "BLOCKED"
    elif "OBSOLETO" in levels or "PARTIAL" in levels:
        st = "PARTIAL"
    elif not issues:
        st = "PASS"
    else:
        st = "UNKNOWN"

    return {
        "ok": st == "PASS",
        "guardian": True,
        "status": st,
        "issues": issues,
        "snapshot_id": snap_id,
        "snapshot_present": snap is not None,
        "checked_at": time.time(),
        "producer_ok_not_trusted": True,
        "note": "Guardian indipendente: non copia il flag ok del produttore",
    }


def check_snapshot_book(snapshot_id: str | None = None) -> dict[str, Any]:
    from studio.services.layout_verifier import verify_layout

    proj = load_project()
    sid = snapshot_id or proj.get("snapshot_id")
    if not sid:
        return {
            "ok": False,
            "guardian": True,
            "status": "BLOCKED",
            "reason": "no_snapshot_id",
            "station": "Libro",
            "LAYOUT_VALID": False,
        }
    snap = load_snapshot(str(sid))
    if snap is None:
        return {
            "ok": False,
            "guardian": True,
            "status": "FAIL",
            "reason": "snapshot_gone",
            "snapshot_id": sid,
            "station": "Libro",
            "message": "GUI non deve mostrare pagine vuote come libro valido",
            "LAYOUT_VALID": False,
        }
    pages = list(snap.get("pages") or [])
    mix = dict(snap.get("mix") or {})
    dens = int(mix.get("density") or 0)
    max_occ = max(1, int(mix.get("max_occ") or 1))
    expected = mix.get("n_pages")
    # non fidarsi di book_valid del produttore
    producer_flag = snap.get("book_valid")
    layout = verify_layout(
        pages,
        density=dens if dens > 0 else 0,
        max_occ=max_occ,
        n_pages_expected=int(expected) if expected is not None else None,
    )
    issues = list(layout.get("issues") or [])
    if dens <= 0:
        issues.append({"code": "missing_density_in_mix"})
    if not pages:
        issues.append({"code": "empty_pages"})
    # classificazione: PASS solo se layout indipendente ok
    layout_ok = bool(layout.get("ok")) and bool(pages) and dens > 0
    st = "PASS" if layout_ok else "FAIL"
    return {
        "ok": layout_ok,
        "guardian": True,
        "status": st,
        "snapshot_id": sid,
        "pages_n": len(pages),
        "issues": issues,
        "LAYOUT_VALID": layout_ok,
        "producer_book_valid": producer_flag,
        "producer_ok_not_trusted": True,
        "independent_verify": layout,
        "certified": False,
        "experimental": True,
        "INVALID_DIAGNOSTIC_NOTE": (
            "104x2 storico non e' fronte se viola max_occ o altri invarianti"
        ),
    }
