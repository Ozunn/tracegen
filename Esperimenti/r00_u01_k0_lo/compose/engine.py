"""Motore di composizione K0.2 guidato dai Lexical Objects (niente CAT hardcoded)."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lexobj.loader import (  # noqa: E402
    LexDB,
    flex_category,
    has_intransitive_frame,
    load_db,
    readings_for_surface,
)


def choose_flex_reading(db: LexDB, surface: str) -> dict | None:
    for r in readings_for_surface(db, surface):
        if flex_category(r) is not None and r.get("status") != "UNKNOWN":
            if r.get("combinatory_type") is None:
                continue
            return r
    return None


def analyze_sequence(db: LexDB, forms: list[str]) -> dict:
    """G1 flex + classificazione ordine + semantica composizionale."""
    if len(forms) != 3:
        return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "len"}

    readings = []
    cats = []
    for f in forms:
        r = choose_flex_reading(db, f)
        if r is None:
            return {"g1": False, "status": "OUT_OF_DOMAIN", "reason": f"no_flex_reading:{f}", "forms": forms}
        if any(v == "UNKNOWN" for k, v in (r.get("features") or {}).items() if k in {"pers", "num"} and r.get("category") == "V1"):
            return {"g1": False, "status": "UNKNOWN", "reason": "feature_unknown"}
        cat = flex_category(r)
        cats.append(cat)
        readings.append(r)

    if sorted(cats) != ["ADV", "INDEF", "V1"]:
        return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "cat_multiset", "cats": cats}

    # accordi: indef 3sg con verbo 3sg
    indef = next(r for r, c in zip(readings, cats) if c == "INDEF")
    verb = next(r for r, c in zip(readings, cats) if c == "V1")
    adv = next(r for r, c in zip(readings, cats) if c == "ADV")
    if verb.get("features", {}).get("pers") not in (3, "3", None):
        return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "person"}
    if verb.get("features", {}).get("num") not in ("Sg", "SG", None):
        return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "number"}
    if not verb.get("declarative", True):
        return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "non_declarative"}
    if not has_intransitive_frame(verb.get("frame_ids") or []):
        return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "missing_intransitive_frame"}

    # ordine
    order = "".join(cats)
    order_map = {
        "INDEFV1ADV": ("UNMARKED", "SV+ADV"),
        "INDEFADVV1": ("MARKED_BUT_LICENSED", "ADV_medial"),
        "V1INDEFADV": ("MARKED_BUT_LICENSED", "VS"),
        "V1ADVINDEF": ("MARKED_BUT_LICENSED", "VS_ADV"),
        "ADVINDEFV1": ("MARKED_BUT_LICENSED", "ADV_initial"),
        "ADVV1INDEF": ("MARKED_BUT_LICENSED", "ADV_initial_VS"),
    }
    mark, pattern = order_map.get(order, ("UNKNOWN", order))
    caps = set(verb.get("order_capabilities") or ["SV"])
    if "VS" in pattern and "VS" not in caps:
        return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "order_capability", "mark": mark}

    # semantica composizionale dai sensi
    v_sense = (verb.get("sense_ids") or ["UNKNOWN"])[0]
    s_sense = (indef.get("sense_ids") or ["UNKNOWN"])[0]
    a_sense = (adv.get("sense_ids") or ["UNKNOWN"])[0]
    pred = {"CHANGE": "CHANGE", "ARISE": "ARISE", "LAST": "LAST", "ATTEND": "ATTEND"}.get(v_sense)
    if pred is None:
        return {"g1": True, "g2": False, "status": "UNKNOWN", "reason": "sense_unknown", "mark": mark}
    formula = f"AT({a_sense}, {pred}({s_sense}))"

    return {
        "g1": True,
        "status": "PASS_IN_DOMAIN",
        "mark": mark,
        "pattern": pattern,
        "cats": cats,
        "readings": [r["reading_id"] for r in readings],
        "roles": {"subject": indef["lemma"], "verb": verb["lemma"], "adverbial": adv["lemma"]},
        "frame": verb["frame_ids"][0],
        "formula": formula,
        "register": "contemporary_cnl_k0",
        "forms": forms,
    }


def closed_fn_factory(db: LexDB):
    from mcheck.three_valued import FALSE, TRUE, UNKNOWN

    def closed(forms: list[str]) -> str:
        r = analyze_sequence(db, forms)
        if r.get("status") == "PASS_IN_DOMAIN" and r.get("g1"):
            # G2/G3 checked by caller via formula typecheck
            return TRUE
        if r.get("status") == "UNKNOWN":
            return UNKNOWN
        return FALSE

    return closed


def compile_L(db: LexDB) -> dict:
    indef = []
    v1 = []
    adv = []
    for surface, fids in db.by_surface.items():
        r = choose_flex_reading(db, surface)
        if not r:
            continue
        c = flex_category(r)
        if c == "INDEF":
            indef.append(surface)
        elif c == "V1":
            v1.append(surface)
        elif c == "ADV":
            adv.append(surface)
    surfaces = []
    for a, v, d in itertools.product(indef, v1, adv):
        for perm in itertools.permutations([a, v, d]):
            surfaces.append(" ".join(perm))
    return {
        "n": len(set(surfaces)),
        "surfaces": sorted(set(surfaces)),
        "FIRST": sorted({s.split()[0] for s in surfaces}),
        "inventory": {"INDEF": indef, "V1": v1, "ADV": adv},
        "version": "k0.2",
    }


if __name__ == "__main__":
    db = load_db()
    for t in [
        "tutto cambia oggi",
        "oggi cambia tutto",
        "cambia oggi tutto",
        "tutto nasce oggi",
        "tempo cambia oggi",
    ]:
        print(t, analyze_sequence(db, t.split()))
