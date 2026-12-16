"""Ruoli lessicali per famiglia IMP/ADV (MODEL_025). Non e' LexDB completa."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEX = json.loads((ROOT / "expansion" / "lex_expand_025.json").read_text(encoding="utf-8"))
FORMS = LEX["forms"]


def roles(form: str) -> set[str]:
    info = FORMS.get(form) or {}
    return set(info.get("roles") or [])


def is_imp(form: str) -> bool:
    return "IMP" in roles(form)


def is_adv(form: str) -> bool:
    return any(r.startswith("ADV_") for r in roles(form))


def adv_type(form: str) -> str | None:
    for r in roles(form):
        if r.startswith("ADV_"):
            return r
    return None


def classify_inventory(forms: list[str]) -> dict:
    imps = [f for f in forms if is_imp(f)]
    advs = [f for f in forms if is_adv(f)]
    other = [f for f in forms if not is_imp(f) and not is_adv(f)]
    return {
        "n": len(forms),
        "count_IMP": len(imps),
        "count_ADV": len(advs),
        "count_other": len(other),
        "distinct_forms": sorted(set(forms)),
        "distinct_IMP": sorted(set(imps)),
        "distinct_ADV": sorted(set(advs)),
        "distinct_n": len(set(forms)),
    }
