"""Coesistenza fisica multifamiglia — percorsi A/B, pagine miste, no filtro lessicale."""
from __future__ import annotations

import hashlib
import json
from itertools import product as iproduct
from pathlib import Path
from typing import Any

from symbolic.family_contract import ensure_builtin_families, load_family
from symbolic.verify_trace import verify_trace

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "symbolic" / "out"

PATH_A = ["square", "triangle", "rhombus", "circle"]
PATH_B = ["square", "rhombus", "triangle", "circle"]


def page_id(family_id: str, symbol: str, form: str, page_index: int) -> str:
    raw = f"{family_id}|{symbol}|{form}|{page_index}"
    return "pg_" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def build_mixed_book(
    family_ids: list[str] | None = None,
) -> dict[str, Any]:
    ensure_builtin_families()
    ids = family_ids or ["S0_SUPERVISOR_V2S_ADJFP", "S02_ADV_VFUT_ADJ_N"]
    pages = []
    collisions = []
    by_start: dict[str, list[dict]] = {}
    for fid in ids:
        loaded = load_family(fid)
        if not loaded.get("ok"):
            return {"ok": False, "status": "BLOCKED", "reason": loaded}
        fam = loaded["family"]
        vfam = loaded["verify"]
        path = list(fam["symbol_path"])
        lex = fam["lexica"]
        # una pagina per (simbolo, forma) della famiglia
        idx = 0
        for sym in path:
            for form in lex[sym]:
                pid = page_id(fid, sym, form, idx)
                page = {
                    "page_id": pid,
                    "family_id": fid,
                    "symbol": sym,
                    "form": form,
                    "path": path,
                    "path_label": fam.get("path_label"),
                    "schema_name": fam.get("schema_name"),
                    "miniature": f"{fid}:{sym}",
                    "experimental": True,
                }
                pages.append(page)
                if sym == "square":
                    by_start.setdefault(fid, []).append(page)
                idx += 1
        # verifica tutte le tuple del percorso
        pools = [lex[s] for s in path]
        traces = []
        for tup in iproduct(*pools):
            vr = verify_trace(list(tup), list(path), family=vfam)
            traces.append(
                {
                    "words": list(tup),
                    "surface": " ".join(tup),
                    "overall": vr.get("overall_machine"),
                    "valence": (vr.get("valence") or {}).get("status"),
                    "family_id": fid,
                }
            )
        n_fail = sum(1 for t in traces if t["overall"] == "FAIL")
        if n_fail:
            collisions.append({"family_id": fid, "fail_traces": n_fail})

    # collisioni ID
    ids_seen: dict[str, int] = {}
    for p in pages:
        ids_seen[p["page_id"]] = ids_seen.get(p["page_id"], 0) + 1
    id_collisions = [k for k, n in ids_seen.items() if n > 1]

    # dead ends: ogni start square deve avere percorso completo
    dead_ends = []
    for fid, starts in by_start.items():
        loaded = load_family(fid)
        path = loaded["family"]["symbol_path"]
        for st in starts:
            # percorso: da square seguire path; ogni step richiede pagine della stessa famiglia
            fam_pages = [p for p in pages if p["family_id"] == fid]
            ok_path = True
            for sym in path:
                if not any(p["symbol"] == sym for p in fam_pages):
                    ok_path = False
                    break
            if not ok_path:
                dead_ends.append({"start": st["page_id"], "family_id": fid})

    report = {
        "ok": not id_collisions and not collisions and not dead_ends,
        "pages_n": len(pages),
        "families": ids,
        "paths": {"A": PATH_A, "B": PATH_B},
        "id_collisions": id_collisions,
        "family_fail_traces": collisions,
        "dead_ends": dead_ends,
        "pages": pages,
        "note": (
            "pagine miste; scelta iniziale = square della famiglia; "
            "sequenza sulla pagina di partenza; nessun filtro lessicale"
        ),
        "CERTIFIED": False,
        "touches_current": False,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "S02_MIXED_BOOK.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def detect_wrong_path(
    chosen_pages: list[dict],
    *,
    expected_family_id: str,
) -> dict[str, Any]:
    """Rileva sequenza/famiglia errata conoscendo l'identita' reale delle pagine."""
    if not chosen_pages:
        return {"status": "FAIL", "reason": "empty"}
    fams = {p.get("family_id") for p in chosen_pages}
    if fams != {expected_family_id}:
        return {
            "status": "FAIL",
            "reason": "family_contamination",
            "got": list(fams),
            "expected": expected_family_id,
        }
    loaded = load_family(expected_family_id)
    if not loaded.get("ok"):
        return {"status": "UNKNOWN", "reason": "family_unknown"}
    path = loaded["family"]["symbol_path"]
    got = [p.get("symbol") for p in chosen_pages]
    if got != path[: len(got)]:
        return {"status": "FAIL", "reason": "wrong_symbol_sequence", "got": got, "expected": path}
    return {"status": "PASS", "family_id": expected_family_id, "path": got}
