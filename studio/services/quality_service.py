"""P5 — qualita' integrale dichiarata; annotazioni su ID reali; cancel supportato."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Callable

from studio.services.mix_verify import verify_family_product
from studio.services.project_store import load_project, load_snapshot, save_project

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
if str(_LAB) not in sys.path:
    sys.path.insert(0, str(_LAB))

CancelFn = Callable[[], bool]
_GRADES = frozenset({"S0", "S1", "S2", "S3", "UNKNOWN"})


def run_quality(*, cancel: CancelFn | None = None) -> dict[str, Any]:
    proj = load_project()
    sid = proj.get("snapshot_id")
    if not sid:
        return {"ok": False, "reason": "nessuno_snapshot_P4", "status": "BLOCKED"}
    snap = load_snapshot(sid)
    if not snap:
        return {"ok": False, "reason": "snapshot_mancante", "status": "BLOCKED"}
    if cancel and cancel():
        return {"ok": False, "status": "CANCELLED", "cancelled": True, "committed": False}

    fam_map = {
        "A": ("S0_SUPERVISOR_V2S_ADJFP", ["square", "triangle", "rhombus", "circle"]),
        "B": ("S02_ADV_VFUT_ADJ_N", ["square", "rhombus", "triangle", "circle"]),
    }
    traces = []
    for fam_key, (fam_id, path) in fam_map.items():
        lex = (snap.get("lexica") or {}).get(fam_key)
        if not lex:
            continue
        if cancel and cancel():
            return {"ok": False, "status": "CANCELLED", "cancelled": True, "committed": False}
        ch = verify_family_product(fam_id, lex, path, cancel=cancel, max_full=81)
        if ch.get("cancelled"):
            return {"ok": False, "status": "CANCELLED", "cancelled": True, "committed": False}
        # metriche aggiuntive sulle pagine stampate
        pages = [p for p in (snap.get("pages") or []) if p.get("family_id") == fam_id]
        forms_printed = set()
        for p in pages:
            for f in p.get("forms") or []:
                forms_printed.add(str(f).lower())
        traces.append(
            {
                **ch,
                "pages_n": len(pages),
                "forms_printed_distinct": len(forms_printed),
                "samples": ch.get("fail_samples") or [],
            }
        )

    total_pass = sum(int(t.get("pass_machine") or 0) for t in traces)
    total_fail = sum(int(t.get("fail") or 0) for t in traces)
    total_th = sum(int(t.get("theoretical") or 0) for t in traces)
    total_chk = sum(int(t.get("checked") or 0) for t in traces)
    all_full = all(t.get("coverage") == "full" for t in traces) and len(traces) > 0
    all_integral = all(bool(t.get("integral")) for t in traces) and len(traces) > 0
    coverage = "full" if all_full and total_chk == total_th else "sampled"
    book_machine_valid = bool(all_integral and total_fail == 0 and total_pass == total_th)

    if cancel and cancel():
        return {"ok": False, "status": "CANCELLED", "cancelled": True, "committed": False}

    report = {
        "ok": True,
        "snapshot_id": sid,
        "levels": traces,
        "checks": traces,
        "pass_machine": total_pass,
        "fail": total_fail,
        "theoretical": total_th,
        "checked": total_chk,
        "coverage": coverage,
        "book_machine_valid": book_machine_valid,
        "book_machine_integral": book_machine_valid,
        "editorial_scale": "S0-S3_HUMAN_UNKNOWN",
        "CERTIFIED_BOOK": False,
        "morph_is_not_semantic_cert": True,
        "ts": time.time(),
        "committed": True,
        "note": (
            "book_machine_valid=True solo se coverage full e PASS==theoretical senza FAIL/UNKNOWN"
        ),
    }
    proj["quality"]["last_report"] = report
    proj["pipeline"]["P5"] = "ready"
    save_project(proj)
    return report


def add_annotation(
    phrase_id: str,
    grade: str,
    note: str = "",
    *,
    trace_id: str = "",
    snapshot_id: str = "",
) -> dict[str, Any]:
    if grade not in _GRADES:
        return {"ok": False, "reason": "grade_invalid"}
    proj = load_project()
    ids = {p["id"] for p in proj.get("phrases") or []}
    # annotazione su frase di libreria OPPURE su traccia dello snapshot
    sid = snapshot_id or proj.get("snapshot_id")
    ok_target = phrase_id in ids
    if not ok_target and sid:
        snap = load_snapshot(sid)
        if snap:
            for p in snap.get("pages") or []:
                if phrase_id in {p.get("page_id"), p.get("occurrence_id")}:
                    ok_target = True
                    break
            for ch in snap.get("checks") or []:
                if phrase_id == ch.get("family_id"):
                    ok_target = True
                    break
    if not ok_target:
        return {"ok": False, "reason": "orphan_annotation", "phrase_id": phrase_id}
    ann = {
        "phrase_id": phrase_id,
        "trace_id": trace_id or phrase_id,
        "snapshot_id": sid,
        "grade": grade,
        "note": note,
        "ts": time.time(),
        "human": True,
    }
    proj["quality"].setdefault("annotations", []).append(ann)
    save_project(proj)
    return {"ok": True, "annotation": ann}


def export_annotations(path: str) -> dict[str, Any]:
    proj = load_project()
    Path(path).write_text(
        json.dumps(proj.get("quality") or {}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return {"ok": True, "path": path}


def import_annotations(path: str) -> dict[str, Any]:
    """Merge non distruttivo: non cancella annotazioni esistenti; rifiuta orfane."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    proj = load_project()
    incoming = data.get("annotations") if isinstance(data, dict) else data
    if not isinstance(incoming, list):
        return {"ok": False, "reason": "format"}
    existing = list((proj.get("quality") or {}).get("annotations") or [])
    keys = {
        (a.get("phrase_id"), a.get("snapshot_id"), a.get("grade"), a.get("note"))
        for a in existing
    }
    added = 0
    rejected = 0
    for raw in incoming:
        if not isinstance(raw, dict):
            rejected += 1
            continue
        r = add_annotation(
            str(raw.get("phrase_id") or ""),
            str(raw.get("grade") or "UNKNOWN"),
            str(raw.get("note") or ""),
            trace_id=str(raw.get("trace_id") or ""),
            snapshot_id=str(raw.get("snapshot_id") or ""),
        )
        # add_annotation salva: ricarica
        if not r.get("ok"):
            rejected += 1
            continue
        key = (
            raw.get("phrase_id"),
            raw.get("snapshot_id"),
            raw.get("grade"),
            raw.get("note"),
        )
        if key not in keys:
            added += 1
            keys.add(key)
    proj = load_project()
    return {
        "ok": True,
        "n": len((proj.get("quality") or {}).get("annotations") or []),
        "added": added,
        "rejected": rejected,
        "merged": True,
    }
