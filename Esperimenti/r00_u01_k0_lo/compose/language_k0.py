"""Linguaggio chiuso K0: compilazione da regole tipizzate (non whitelist frasi)."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Categorie attive nel vocabolario K0 flex
CAT = {
    "tutto": "INDEF",
    "cambia": "V1",
    "nasce": "V1",
    "dura": "V1",
    "oggi": "ADV",
}

# Regola R_FLEX: qualunque permutazione di un token per categoria {INDEF,V1,ADV}
RULES = [
    {
        "rule_id": "R_FLEX_INDEF_V1_ADV",
        "version": "k0.1",
        "input_categories": ["INDEF", "V1", "ADV"],
        "order": "ANY_PERMUTATION",
        "output": "S",
        "semantics": "CHANGE(EVERYTHING) @ TODAY",
        "status": "TESTED_IN_DOMAIN",
    }
]


def categorize(form: str) -> str | None:
    return CAT.get(form.casefold())


def is_closure(forms: list[str]) -> str:
    from mcheck.three_valued import FALSE, TRUE

    if len(forms) < 3:
        return FALSE
    if len(forms) > 3:
        # H sperimentale = 3 per questo kernel
        return FALSE
    cats = [categorize(f) for f in forms]
    if None in cats:
        return FALSE
    if sorted(cats) == ["ADV", "INDEF", "V1"]:
        return TRUE
    return FALSE


def compile_L() -> dict:
    indef = [f for f, c in CAT.items() if c == "INDEF"]
    v1 = [f for f, c in CAT.items() if c == "V1"]
    adv = [f for f, c in CAT.items() if c == "ADV"]
    surfaces = []
    for a in indef:
        for v in v1:
            for d in adv:
                for perm in itertools.permutations([a, v, d]):
                    surfaces.append(" ".join(perm))
    surfaces = sorted(set(surfaces))
    # FIRST/LAST derived
    first = sorted({s.split()[0] for s in surfaces})
    last = sorted({s.split()[-1] for s in surfaces})
    blob = "\n".join(surfaces)
    return {
        "n": len(surfaces),
        "surfaces": surfaces,
        "FIRST": first,
        "LAST": last,
        "H": 3,
        "rules": RULES,
        "sha256": hashlib.sha256(blob.encode()).hexdigest(),
        "completeness_claim": "enumeration of all triples matching R_FLEX over CAT inventory",
    }


def g0_ok(seq_ids: list[str], all_ids: set[str]) -> bool:
    return len(seq_ids) == len(set(seq_ids)) and all(i in all_ids for i in seq_ids)


def closed_full(forms: list[str], formula_ok: bool = True, g3_ok: bool = True) -> str:
    """CLOSED = G1(flex) AND G2 AND G3_FORMAL."""
    from mcheck.three_valued import FALSE, TRUE

    g1 = is_closure(forms)
    if g1 != TRUE:
        return g1
    if not formula_ok:
        return FALSE
    if len(forms) < 3:
        return FALSE
    if not g3_ok:
        return FALSE
    return TRUE


if __name__ == "__main__":
    L = compile_L()
    (ROOT / "results" / "LANGUAGE_K0.json").write_text(json.dumps(L, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"n": L["n"], "FIRST": L["FIRST"], "sample": L["surfaces"][:6]}, indent=2))
