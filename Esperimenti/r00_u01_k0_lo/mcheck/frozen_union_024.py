"""Unione frozen K0(24)+019(552)=576; SAT multinsieme N=3..5. Non e' motore certificato."""
from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import TAGS, closed_imp  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"
EXPECTED_FORMS = [
    "ancora", "ascolta", "cambia", "dentro", "dura", "nasce", "oggi",
    "ora", "osserva", "piano", "qui", "quiete", "respira", "tutto",
]


def load_k0_closed() -> set[str]:
    for rel in ("results_k05_frozen/LANGUAGE_K0.json", "results/LANGUAGE_K0.json"):
        p = ROOT / rel
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            return set(data.get("L_CLOSED") or data.get("surfaces") or [])
    raise FileNotFoundError("LANGUAGE_K0 frozen mancante")


def enum_imp_closed() -> set[str]:
    forms = sorted(TAGS["forms"])
    gated = editorial_gate(closed_imp, 3)
    out: set[str] = set()
    for r in (3, 4):
        for comb in itertools.product(forms, repeat=r):
            if gated(list(comb)) == TRUE:
                out.add(" ".join(comb))
    return out


def multisets(forms: list[str], n: int):
    # con ripetizione: combinazioni con ripetizione
    return itertools.combinations_with_replacement(forms, n)


def all_perms(multi: tuple[str, ...]):
    return set(itertools.permutations(multi))


def sat_multiset(multi: tuple[str, ...], L: set[str], min_len: int = 3) -> bool:
    """M4 esatto su P3: ogni permutazione ha prefisso chiuso in L."""
    for perm in all_perms(multi):
        ok = False
        for k in range(min_len, len(perm) + 1):
            if " ".join(perm[:k]) in L:
                ok = True
                break
        if not ok:
            return False
    return True


def main() -> int:
    OUT.mkdir(exist_ok=True)
    k0 = load_k0_closed()
    imp = enum_imp_closed()
    union = k0 | imp
    forms = sorted({w for s in union for w in s.split()})
    len3 = sum(1 for s in union if len(s.split()) == 3)
    len4 = sum(1 for s in union if len(s.split()) == 4)

    sat_rows = []
    total_cfg = 0
    total_sat = 0
    for n in (3, 4, 5):
        cfgs = 0
        sats = 0
        examples = []
        for multi in multisets(forms, n):
            cfgs += 1
            if sat_multiset(multi, union):
                sats += 1
                if len(examples) < 5:
                    examples.append(list(multi))
        total_cfg += cfgs
        total_sat += sats
        sat_rows.append({
            "N": n,
            "configs": cfgs,
            "SAT": sats,
            "examples_sat": examples,
            "expected": {3: (560, 48), 4: (2380, 24), 5: (8568, 0)}[n],
            "match": (cfgs, sats) == {3: (560, 48), 4: (2380, 24), 5: (8568, 0)}[n],
        })

    report = {
        "kind": "COMBINATORIAL_CONTROL_NOT_CERTIFIED_ENGINE",
        "k0_closed": len(k0),
        "imp019_closed": len(imp),
        "union_closed": len(union),
        "overlap": len(k0 & imp),
        "len3": len3,
        "len4": len4,
        "forms_n": len(forms),
        "forms": forms,
        "forms_match_gpt14": forms == EXPECTED_FORMS,
        "multiset_sat": sat_rows,
        "total_configs": total_cfg,
        "total_sat": total_sat,
        "claim": "unione aumenta formulazioni ma NON capacita massima P3 oltre N=4",
        "gpt_match": all(r["match"] for r in sat_rows)
        and len(k0) == 24
        and len(imp) == 552
        and len(union) == 576
        and len3 == 288
        and len4 == 288
        and len(forms) == 14,
    }
    out = OUT / "FROZEN_UNION_024.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # dump L for graph
    (OUT / "FROZEN_L_UNION_024.json").write_text(
        json.dumps({"L": sorted(union), "forms": forms}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "gpt_match": report["gpt_match"],
        "union": len(union),
        "forms": len(forms),
        "sat": [(r["N"], r["configs"], r["SAT"], r["match"]) for r in sat_rows],
    }, indent=2))
    return 0 if report["gpt_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
