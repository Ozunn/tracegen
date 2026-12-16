"""CLOSED IMP/ADV letto da LexDB (readings/features), non da lex_tags duplicato."""
from __future__ import annotations

from collections import defaultdict

from lexobj.loader_v3 import LexDB, load_db
from mcheck.three_valued import FALSE, TRUE

# Regole operative (stesso contratto R_IMP_* del probe 019, fonte LexDB)
R_IMP_2ADV = {"len": 3, "adv_distinct": True, "imp_pos": {0, 1, 2}}
R_IMP_3ADV = {"len": 4, "adv_distinct": True, "imp_pos": {0, 3}}


def _adv_class(reading: dict) -> str | None:
    feats = reading.get("features") or {}
    ac = feats.get("adv_class")
    if ac:
        return f"ADV_{ac}"
    cat = reading.get("category")
    if cat and str(cat).startswith("ADV"):
        return str(cat) if str(cat).startswith("ADV_") else None
    return None


def _is_imp(reading: dict) -> bool:
    if reading.get("category") == "IMP":
        return True
    feats = reading.get("features") or {}
    return feats.get("mood") == "IMP"


def index_forms(db: LexDB) -> dict[str, list[dict]]:
    by: dict[str, list[dict]] = defaultdict(list)
    for rid, r in (db.readings or {}).items():
        fid = r.get("form_id")
        form = (db.forms.get(fid) or {}).get("surface") if fid else None
        if not form:
            # alcuni DB usano surface sul reading
            form = r.get("surface") or r.get("form")
        if form:
            by[form].append(r)
    # fallback: forms map surface
    if not by and hasattr(db, "by_surface"):
        for surf, fids in db.by_surface.items():
            for fid in fids:
                for r in db.readings.values():
                    if r.get("form_id") == fid:
                        by[surf].append(r)
    return by


def closed_lex_imp(forms: list[str], db: LexDB | None = None) -> str:
    db = db or load_db()
    by = index_forms(db)
    if any(f not in by for f in forms):
        return FALSE
    # scegli una lettura IMP o ADV per forma (prima compatibile)
    chosen = []
    for f in forms:
        readings = by[f]
        pick = next((r for r in readings if _is_imp(r)), None)
        if pick is None:
            pick = next((r for r in readings if _adv_class(r)), None)
        if not pick:
            return FALSE
        chosen.append(pick)
    n = len(forms)
    imps = [i for i, r in enumerate(chosen) if _is_imp(r)]
    advs = [r for r in chosen if _adv_class(r)]
    if n == 3:
        rule = R_IMP_2ADV
        if len(imps) != 1 or len(advs) != 2:
            return FALSE
        types = [_adv_class(r) for r in advs]
        if rule["adv_distinct"] and len(set(types)) != 2:
            return FALSE
        if imps[0] not in rule["imp_pos"]:
            return FALSE
        return TRUE
    if n == 4:
        rule = R_IMP_3ADV
        if len(imps) != 1 or len(advs) != 3:
            return FALSE
        types = [_adv_class(r) for r in advs]
        if rule["adv_distinct"] and len(set(types)) != 3:
            return FALSE
        if imps[0] not in rule["imp_pos"]:
            return FALSE
        return TRUE
    return FALSE


def ablation(db: LexDB | None = None) -> dict:
    """Ablation: senza adv_class → chiusure crollano."""
    import itertools

    from expansion.closed_imp import TAGS
    from mcheck.analyze_k03 import editorial_gate

    db = db or load_db()
    forms = sorted(TAGS["forms"])
    gated = editorial_gate(lambda seq: closed_lex_imp(seq, db), 3)
    n_full = 0
    for r in (3, 4):
        for comb in itertools.product(forms, repeat=r):
            if gated(list(comb)) == TRUE:
                n_full += 1
    # ablazione: readings senza adv_class
    class Proxy:
        def __init__(self, real):
            self.forms = real.forms
            self.readings = {
                k: {**v, "features": {**(v.get("features") or {}), "adv_class": None}}
                for k, v in real.readings.items()
            }
            self.by_surface = getattr(real, "by_surface", {})

    gated2 = editorial_gate(lambda seq: closed_lex_imp(seq, Proxy(db)), 3)  # type: ignore
    n_ab = 0
    for r in (3, 4):
        for comb in itertools.product(forms, repeat=r):
            if gated2(list(comb)) == TRUE:
                n_ab += 1
    return {
        "closed_with_adv_class": n_full,
        "closed_ablated_no_adv_class": n_ab,
        "property_used": "readings.features.adv_class + category IMP",
        "note": "non dichiara le 552 del probe come G0_G3 sul modello LexDB pieno",
        "MODEL_VALIDATED": n_full > 0,
        "G0_G3_FORMALLY_VALIDATED": False,
        "EDITORIALLY_APPROVED": False,
    }
