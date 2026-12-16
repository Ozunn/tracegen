"""Predicato CLOSED espansione 025: IMP/ADV esteso + nominali + modali + riduplicazione."""
from __future__ import annotations

import json
from pathlib import Path

from mcheck.three_valued import FALSE, TRUE

TAGS = json.loads((Path(__file__).with_name("lex_expand_025.json")).read_text(encoding="utf-8"))


def _roles(form: str) -> set[str]:
    info = TAGS["forms"].get(form)
    return set(info["roles"]) if info else set()


def _adv_type(form: str) -> str | None:
    for r in _roles(form):
        if r.startswith("ADV_"):
            return r
    return None


def _has(form: str, role: str) -> bool:
    return role in _roles(form)


def _is_imp(form: str) -> bool:
    return _has(form, "IMP")


def _is_adv(form: str) -> bool:
    return _adv_type(form) is not None


def closed_expand(forms: list[str]) -> str:
    if any(f not in TAGS["forms"] for f in forms):
        return FALSE
    n = len(forms)
    if n < 3:
        return FALSE

    imps = [i for i, f in enumerate(forms) if _is_imp(f)]
    advs = [f for f in forms if _is_adv(f)]
    adv_types = [_adv_type(f) for f in advs]

    # R_IMP_2ADV / R_IMP_3ADV (019 esteso)
    if n == 3 and len(imps) == 1 and len(advs) == 2:
        if len(set(adv_types)) == 2 and imps[0] in (0, 1, 2):
            return TRUE
    if n == 4 and len(imps) == 1 and len(advs) == 3:
        if len(set(adv_types)) == 3 and imps[0] in (0, 3):
            return TRUE
    # R_IMP_kADV_END: k avverbi (min 3 tipi distinti) + imperativo finale
    # recupera percorsi P3 che ritardano il predicato (registro contemplativo marcato)
    if n >= 5 and len(imps) == 1 and len(advs) == n - 1 and imps[0] == n - 1:
        if len(set(adv_types)) >= 3 and n - 1 <= 6:
            return TRUE

    # R_ADV_DUP_IMP: piano piano ascolta / ascolta piano piano
    if n == 3:
        a, b, c = forms
        if _is_adv(a) and a == b and _is_imp(c) and _adv_type(a) in {"ADV_MANNER", "ADV_TEMP", "ADV_ASPECT", "ADV_FREQ"}:
            return TRUE
        if _is_imp(a) and _is_adv(b) and b == c and _adv_type(b) in {"ADV_MANNER", "ADV_TEMP", "ADV_ASPECT", "ADV_FREQ"}:
            return TRUE

    # R_NOM_CIRC (LOC + tempo/aspetto/giorno)
    if n == 3:
        roles = []
        ok = True
        for f in forms:
            if _has(f, "N_ABS"):
                roles.append("N_ABS")
            elif _adv_type(f) == "ADV_LOC":
                roles.append("ADV_LOC")
            elif _adv_type(f) in {"ADV_TEMP", "ADV_DAY", "ADV_ASPECT", "ADV_FREQ"}:
                roles.append(_adv_type(f))
            else:
                ok = False
                break
        if ok:
            licensed = {tuple(x) for x in TAGS["rules"]["R_NOM_CIRC"]["positions_licensed"]}
            if tuple(roles) in licensed:
                return TRUE

    # R_N_IMP_ADV
    if n == 3:
        n_idx = [i for i, f in enumerate(forms) if _has(f, "N_ABS")]
        a_idx = [i for i, f in enumerate(forms) if _is_adv(f)]
        if len(imps) == 1 and len(n_idx) == 1 and len(a_idx) == 1:
            if imps[0] in (0, 1) and n_idx[0] in (0, 1):
                return TRUE

    # R_MOD_INF_ADV
    if n == 3:
        mods = [i for i, f in enumerate(forms) if _has(f, "MOD")]
        infs = [i for i, f in enumerate(forms) if _has(f, "INF")]
        if len(mods) == 1 and len(infs) == 1 and len(advs) == 1:
            if mods[0] in (0, 1):
                return TRUE

    # R_IMP_SENZA_N
    if n == 3 and _is_imp(forms[0]) and _has(forms[1], "PREP_NEG") and _has(forms[2], "N_ABS"):
        return TRUE

    # R_V1_N_ADV
    if n == 3:
        v1 = [i for i, f in enumerate(forms) if _has(f, "V1")]
        ns = [i for i, f in enumerate(forms) if _has(f, "N_ABS")]
        if len(v1) == 1 and len(ns) == 1 and len(advs) == 1:
            return TRUE

    return FALSE


def interpret(forms: list[str]) -> dict | None:
    if closed_expand(forms) != TRUE:
        return None
    return {
        "surface": " ".join(forms),
        "engine": "closed_expand_025",
        "senses": [TAGS["forms"][f]["sense"] for f in forms],
        "len": len(forms),
        "status": "MODEL_CANDIDATE_NOT_EDITORIAL",
    }
