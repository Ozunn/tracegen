"""Predicato CLOSED per probe espansione IMP+ADV (laboratorio, non motore K0.5)."""
from __future__ import annotations

import json
from pathlib import Path

from mcheck.three_valued import FALSE, TRUE

ROOT = Path(__file__).resolve().parents[1]
TAGS = json.loads((Path(__file__).with_name("lex_tags.json")).read_text(encoding="utf-8"))


def _roles(form: str) -> set[str]:
    info = TAGS["forms"].get(form)
    if not info:
        return set()
    return set(info["roles"])


def _adv_type(form: str) -> str | None:
    for r in _roles(form):
        if r.startswith("ADV_"):
            return r
    return None


def _is_imp(form: str) -> bool:
    return "IMP" in _roles(form)


def closed_imp(forms: list[str]) -> str:
    if any(f not in TAGS["forms"] for f in forms):
        return FALSE
    n = len(forms)
    imps = [i for i, f in enumerate(forms) if _is_imp(f)]
    advs = [f for f in forms if _adv_type(f)]
    if n == 3:
        rule = TAGS["rules"]["R_IMP_2ADV"]
        if len(imps) != 1:
            return FALSE
        if len(advs) != 2:
            return FALSE
        types = [_adv_type(f) for f in advs]
        if rule.get("adv_distinct_types") and len(set(types)) != 2:
            return FALSE
        if imps[0] not in rule["imp_positions_licensed"]:
            return FALSE
        return TRUE
    if n == 4:
        rule = TAGS["rules"]["R_IMP_3ADV"]
        if len(imps) != 1:
            return FALSE
        if len(advs) != 3:
            return FALSE
        types = [_adv_type(f) for f in advs]
        if rule.get("adv_distinct_types") and len(set(types)) != 3:
            return FALSE
        if imps[0] not in rule["imp_positions_licensed"]:
            return FALSE
        return TRUE
    return FALSE


def interpret(forms: list[str]) -> dict | None:
    if closed_imp(forms) != TRUE:
        return None
    senses = []
    for f in forms:
        senses.append(TAGS["forms"][f]["sense"])
    imp = next(f for f in forms if _is_imp(f))
    return {
        "surface": " ".join(forms),
        "imp": imp,
        "senses": senses,
        "formula": f"IMP({TAGS['forms'][imp]['sense']})" + "".join(
            f"+{_adv_type(f)}({TAGS['forms'][f]['sense']})" for f in forms if _adv_type(f)
        ),
        "len": len(forms),
    }
