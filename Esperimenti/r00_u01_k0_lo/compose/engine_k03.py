"""Motore K0.4: regole/feature/frame/sensi realmente operativi."""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lexobj.feature_domains import INVALID, NOT_APPLICABLE, UNKNOWN, VALID, agreement  # noqa: E402
from lexobj.loader_v3 import LexDB, get_frame, get_sense, is_intransitive_v1_frame, load_db, readings_for_surface  # noqa: E402
from semantics.g2_data import analyze_formula, formula_candidates  # noqa: E402

ORDER_FLEX = {
    "INDEFV1ADV": ("UNMARKED", "SV+ADV", "SV"),
    "INDEFADVV1": ("MARKED_BUT_LICENSED", "ADV_medial", "SV"),
    "V1INDEFADV": ("MARKED_BUT_LICENSED", "VS", "VS"),
    "V1ADVINDEF": ("MARKED_BUT_LICENSED", "VS_ADV", "VS"),
    "ADVINDEFV1": ("MARKED_BUT_LICENSED", "ADV_initial", "SV"),
    "ADVV1INDEF": ("MARKED_BUT_LICENSED", "ADV_initial_VS", "VS"),
}
ORDER_LOC = {
    "NV1ADV": ("LICENSED_POETIC", "SV+LOC", "SV"),
    "NADVV1": ("LICENSED_POETIC", "LOC_medial", "SV"),
    "V1NADV": ("LICENSED_STANDARD", "VS_unaccusative", "VS"),
    "V1ADVN": ("LICENSED_POETIC", "VS_LOC", "VS"),
    "ADVNV1": ("LICENSED_POETIC", "LOC_initial", "SV"),
    "ADVV1N": ("LICENSED_POETIC", "LOC_initial_VS", "VS"),
}


def candidate_readings(db: LexDB, surface: str) -> list[dict]:
    out = []
    for r in readings_for_surface(db, surface):
        if r.get("status") in {"REJECTED", "UNKNOWN"}:
            continue
        if r.get("combinatory_type") is None:
            continue
        if r.get("status") != "TESTED_IN_DOMAIN":
            continue
        out.append(r)
    return out


def _role_flex(r: dict, db: LexDB) -> str | None:
    cat, ctype = r.get("category"), r.get("combinatory_type")
    if cat == "INDEF" and ctype == "NP" and r.get("subject_ok", True) is not False:
        return "INDEF"
    if cat == "ADV" and ctype in {"S\\S", "S/S"} and r.get("scope") == "clausal" and r.get("features", {}).get("adv_type") == "TEMPORAL":
        return "ADV"
    if cat == "V1" and ctype == "S\\NP":
        for fid in r.get("frame_ids") or []:
            if is_intransitive_v1_frame(db, fid, r.get("lemma")):
                return "V1"
    return None


def _role_loc(r: dict, db: LexDB) -> str | None:
    cat, ctype = r.get("category"), r.get("combinatory_type")
    if cat == "ADV" and ctype in {"S\\S", "S/S"} and r.get("features", {}).get("adv_type") == "LOCATIVE" and r.get("scope") == "clausal":
        return "LOC_ADV"
    if cat == "N" and ctype == "NP" and r.get("bare_subject_ok") and r.get("subject_ok", True) is not False:
        return "N"
    if cat == "V1" and ctype == "S\\NP":
        for fid in r.get("frame_ids") or []:
            if is_intransitive_v1_frame(db, fid, r.get("lemma")):
                return "V1"
    return None


def _active_rule(db: LexDB, rid: str) -> dict | None:
    rule = db.rules.get(rid)
    if not rule:
        return None
    if rule.get("status") == "REJECTED":
        return None
    if rule.get("status") not in {None, "TESTED_IN_DOMAIN", "DERIVED_CANDIDATE"}:
        return None
    return rule


def _select_frame(db: LexDB, verb: dict) -> tuple[str | None, str]:
    for fid in verb.get("frame_ids") or []:
        fr = get_frame(db, fid)
        if fr is None:
            continue
        if fr.get("required_args"):
            continue
        if is_intransitive_v1_frame(db, fid, verb.get("lemma")):
            return fid, "ok"
    if not (verb.get("frame_ids") or []):
        return None, "no_frame"
    return None, "no_compatible_frame"


def _evidence_ok(db: LexDB, readings: list[dict], rule: dict) -> tuple[bool, str]:
    if not rule.get("requires_evidence", True):
        return True, "informative_skip"
    if not db.evidence:
        return False, "evidence_registry_empty"
    for r in readings:
        eids = r.get("evidence_ids") or []
        if not eids:
            return False, f"evidence_missing:{r.get('reading_id')}"
        for eid in eids:
            if eid not in db.evidence:
                return False, f"evidence_dangling:{eid}"
    return True, "ok"


def _order_need_allowed(rule: dict, need: str) -> bool:
    pol = rule.get("order", "LICENSED_PERMS")
    if pol == "SV_ONLY":
        return need == "SV"
    if pol == "VS_ONLY":
        return need == "VS"
    return True


def try_combo(db: LexDB, forms: list[str], readings: list[dict], kind: str) -> dict | None:
    if kind == "FLEX":
        rid = "R_FLEX_INDEF_V1_ADV"
        roles = [_role_flex(r, db) for r in readings]
        if sorted(x for x in roles if x) != ["ADV", "INDEF", "V1"] or None in roles:
            return None
        order_map = ORDER_FLEX
        role_key = "".join(roles)
        subj = next(r for r, c in zip(readings, roles) if c == "INDEF")
        verb = next(r for r, c in zip(readings, roles) if c == "V1")
        adv = next(r for r, c in zip(readings, roles) if c == "ADV")
    else:
        rid = "R_LOC_UNACC_N"
        roles = [_role_loc(r, db) for r in readings]
        if sorted(x for x in roles if x) != ["LOC_ADV", "N", "V1"] or None in roles:
            return None
        order_map = ORDER_LOC
        role_key = "".join(roles).replace("LOC_ADV", "ADV")
        subj = next(r for r, c in zip(readings, roles) if c == "N")
        verb = next(r for r, c in zip(readings, roles) if c == "V1")
        adv = next(r for r, c in zip(readings, roles) if c == "LOC_ADV")
        if not verb.get("unaccusative"):
            return None

    rule = _active_rule(db, rid)
    if rule is None:
        return {"status": "REJECTED_IN_DOMAIN", "reason": "rule_inactive"}

    req_dom = rule.get("requires_loc_domain")
    if req_dom and adv.get("loc_domain") != req_dom:
        return {"status": "REJECTED_IN_DOMAIN", "reason": "loc_domain"}

    if subj.get("subject_ok") is False:
        return {"status": "REJECTED_IN_DOMAIN", "reason": "subject_ok_false"}
    if any(r.get("status") == "REJECTED" for r in readings):
        return {"status": "REJECTED_IN_DOMAIN", "reason": "reading_rejected"}
    if not verb.get("declarative", True):
        return {"status": "REJECTED_IN_DOMAIN", "reason": "non_declarative"}

    frame_id, why_f = _select_frame(db, verb)
    if frame_id is None:
        return {"status": "REJECTED_IN_DOMAIN", "reason": why_f}

    agr, why_a = agreement(subj.get("features") or {}, verb.get("features") or {})
    if agr == UNKNOWN:
        return {"status": "UNKNOWN", "reason": why_a}
    if agr in {INVALID, NOT_APPLICABLE}:
        return {"status": "REJECTED_IN_DOMAIN", "reason": why_a}

    if adv.get("scope") != "clausal":
        return {"status": "REJECTED_IN_DOMAIN", "reason": "adv_scope"}

    ok_e, why_e = _evidence_ok(db, [subj, verb, adv], rule)
    if not ok_e:
        return {"status": "REJECTED_IN_DOMAIN", "reason": why_e}

    mark, pattern, need = order_map.get(role_key, ("UNKNOWN", role_key, "SV"))
    if not _order_need_allowed(rule, need):
        return {"status": "REJECTED_IN_DOMAIN", "reason": "rule_order_policy", "mark": mark}
    caps = set(verb.get("order_capabilities") or [])
    if not caps:
        return {"status": "REJECTED_IN_DOMAIN", "reason": "order_capabilities_absent"}
    if need not in caps:
        return {"status": "REJECTED_IN_DOMAIN", "reason": "order_capability", "mark": mark}

    # bare noun license for LOC
    license = mark
    if kind == "LOC":
        bol = (rule.get("bare_order_license") or {}).get(pattern)
        if bol:
            license = bol
        if license in {"REJECTED_IN_DOMAIN", "UNKNOWN"}:
            return {"status": license if license != "REJECTED_IN_DOMAIN" else "REJECTED_IN_DOMAIN", "reason": "bare_order_license", "license": license}
        if license == "REQUIRES_CONTEXT":
            return {"status": "UNKNOWN", "reason": "requires_context", "license": license}

    cands = formula_candidates(db, verb, subj, adv)
    if not cands:
        return {"status": "UNKNOWN", "reason": "no_sense_combo", "enumeration": "READINGS_ONLY"}
    chosen = None
    for formula, meta in cands:
        g2 = analyze_formula(formula, db=db)
        if g2.get("WELL_TYPED") and g2.get("SEMANTICALLY_LICENSED"):
            chosen = (formula, meta, g2)
            break
    if chosen is None:
        return {"status": "REJECTED_IN_DOMAIN", "reason": "no_licensed_sense_combo", "enumeration": "SENSES_ENUMERATED"}
    formula, meta, g2 = chosen

    return {
        "status": "PASS_IN_DOMAIN",
        "g1": True,
        "g2": g2,
        "mark": license if kind == "LOC" else mark,
        "pattern": pattern,
        "license": license if kind == "LOC" else mark,
        "construction": kind,
        "roles": {"subject": subj["lemma"], "verb": verb["lemma"], "adverbial": adv["lemma"]},
        "readings": [r["reading_id"] for r in readings],
        "frame": frame_id,
        "senses": meta,
        "formula": formula,
        "forms": forms,
        "register": "contemplative_poetic" if kind == "LOC" and license == "LICENSED_POETIC" else "contemporary_cnl_k0",
        "enumeration": "READINGS_AND_SENSES",
    }


def analyze_sequence(db: LexDB, forms: list[str]) -> dict:
    if len(forms) != 3:
        return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "len", "forms": forms}
    pools = [candidate_readings(db, f) for f in forms]
    if any(not p for p in pools):
        return {"g1": False, "status": "OUT_OF_DOMAIN", "reason": "no_reading", "forms": forms}
    passes, unknowns, rejects = [], [], []
    for combo in itertools.product(*pools):
        for kind in ("FLEX", "LOC"):
            r = try_combo(db, forms, list(combo), kind)
            if r is None:
                continue
            if r.get("status") == "PASS_IN_DOMAIN":
                passes.append(r)
            elif r.get("status") == "UNKNOWN":
                unknowns.append(r)
            else:
                rejects.append(r)
    if passes:
        best = passes[0]
        best["alt_count"] = len(passes)
        return best
    if unknowns:
        return {"g1": False, "status": "UNKNOWN", "reason": unknowns[0].get("reason"), "forms": forms, "enumeration": "READINGS_AND_SENSES"}
    if rejects:
        return {"g1": False, "status": rejects[0].get("status", "REJECTED_IN_DOMAIN"), "reason": rejects[0].get("reason"), "forms": forms}
    return {"g1": False, "status": "REJECTED_IN_DOMAIN", "reason": "no_combo", "forms": forms}


def compile_L(db: LexDB) -> dict:
    surfaces = sorted(db.by_surface.keys())
    flex_s = {"INDEF": [], "V1": [], "ADV": []}
    loc_s = {"N": [], "V1": [], "LOC_ADV": []}
    for s in surfaces:
        for r in candidate_readings(db, s):
            rf, rl = _role_flex(r, db), _role_loc(r, db)
            if rf in flex_s and s not in flex_s[rf]:
                flex_s[rf].append(s)
            if rl in loc_s and s not in loc_s[rl]:
                loc_s[rl].append(s)
    cand = set()
    for a, v, d in itertools.product(flex_s["INDEF"], flex_s["V1"], flex_s["ADV"]):
        for p in itertools.permutations([a, v, d]):
            cand.add(" ".join(p))
    for a, v, d in itertools.product(loc_s["N"], loc_s["V1"], loc_s["LOC_ADV"]):
        for p in itertools.permutations([a, v, d]):
            cand.add(" ".join(p))
    L_cand, L_closed, L_unk = sorted(cand), [], []
    for s in L_cand:
        r = analyze_sequence(db, s.split())
        if r.get("status") == "PASS_IN_DOMAIN":
            L_closed.append(s)
        elif r.get("status") == "UNKNOWN":
            L_unk.append(s)
    return {
        "version": "k0.4",
        "L_CANDIDATE": L_cand,
        "L_CLOSED": L_closed,
        "L_UNKNOWN": L_unk,
        "n_candidate": len(L_cand),
        "n_closed": len(L_closed),
        "surfaces": L_closed,
        "n": len(L_closed),
        "FIRST": sorted({x.split()[0] for x in L_closed}),
        "inventory": {"FLEX": flex_s, "LOC": loc_s},
        "families": {
            "SUBJECT": sorted(set(flex_s["INDEF"] + loc_s["N"])),
            "VERB": sorted(set(flex_s["V1"] + loc_s["V1"])),
            "ADVERBIAL": sorted(set(flex_s["ADV"] + loc_s["LOC_ADV"])),
        },
    }


if __name__ == "__main__":
    import json
    db = load_db()
    for t in ["tutto cambia oggi", "tutto ascolta oggi", "dentro nasce quiete", "quiete nasce dentro"]:
        print(t, analyze_sequence(db, t.split()).get("status"), analyze_sequence(db, t.split()).get("reason"), analyze_sequence(db, t.split()).get("license"))
    print(json.dumps({"L": compile_L(db)["n_closed"], "FIRST": compile_L(db)["FIRST"]}, indent=2))
