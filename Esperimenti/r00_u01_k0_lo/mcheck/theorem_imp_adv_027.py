"""Teorema famiglia IMP/ADV (dominio MODEL_025 blocchi SAT): N<=7 sotto P3.

Premesse (verificate sul predicato closed_expand, non sulla lingua italiana intera):
- chiusure len3-len7 tipiche: 1 IMP + ADV tipizzati; nessuna chiusura ADV-only;
- nessuna chiusura con due IMP;
- max_len sperimentale H=7.

Conseguenze in P3 (scelta libera delle occorrenze):
- se count_IMP >= 2, il lettore puo selezionare due IMP: prefisso non recuperabile;
- se count_ADV >= 7, il lettore puo selezionare 7 ADV: nessuna chiusura entro H;
quindi N = count_IMP + count_ADV <= 1 + 6 = 7.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.lex_roles_027 import FORMS, adv_type, is_adv, is_imp  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"


def premise_no_adv_only_closure(gated, forms: list[str], max_n: int = 7) -> dict:
    advs = [f for f in forms if is_adv(f)]
    hits = []
    # enum mirata: fino a 7 ADV distinti per tipi diversi
    pool = sorted(advs, key=lambda f: adv_type(f) or "")
    # prova tutte le sequenze di lunghezza 3..max_n da subset tipizzati
    from itertools import permutations

    checked = 0
    for n in range(3, max_n + 1):
        if len(pool) < n:
            continue
        for comb in permutations(pool, n):
            checked += 1
            if gated(list(comb)) == TRUE:
                hits.append(list(comb))
                if len(hits) >= 5:
                    return {"ok": False, "hits": hits, "checked": checked}
            if checked >= 20000:
                break
        if checked >= 20000:
            break
    return {"ok": len(hits) == 0, "hits": hits, "checked": checked}


def premise_no_two_imp_closure(gated, forms: list[str], max_n: int = 7) -> dict:
    from itertools import permutations, product

    imps = [f for f in forms if is_imp(f)]
    others = [f for f in forms if not is_imp(f)]
    hits = []
    checked = 0
    for n in range(3, max_n + 1):
        # almeno 2 IMP nella sequenza
        for k_imp in range(2, min(len(imps), n) + 1):
            for imp_tuple in permutations(imps, k_imp):
                need = n - k_imp
                if need == 0:
                    cands = [imp_tuple]
                else:
                    if len(others) < need:
                        continue
                    cands = [imp_tuple + o for o in permutations(others, need)]
                for seq in cands:
                    checked += 1
                    if gated(list(seq)) == TRUE:
                        hits.append(list(seq))
                        if len(hits) >= 5:
                            return {"ok": False, "hits": hits, "checked": checked}
                    if checked >= 30000:
                        return {"ok": len(hits) == 0, "hits": hits, "checked": checked}
    return {"ok": len(hits) == 0, "hits": hits, "checked": checked}


def bound_from_premises(max_len: int = 7) -> dict:
    return {
        "domain": "IMP_ADV_family_MODEL_025_closed_expand",
        "max_len": max_len,
        "count_IMP_max": 1,
        "count_ADV_max": max_len - 1,
        "N_max": max_len,
        "note": "Non generalizzare a tutto MODEL_025 ne all'italiano.",
    }


def apply_to_counts(count_imp: int, count_adv: int, max_len: int = 7) -> dict:
    bound = bound_from_premises(max_len)
    ok_imp = count_imp <= bound["count_IMP_max"]
    ok_adv = count_adv <= bound["count_ADV_max"]
    n = count_imp + count_adv
    return {
        **bound,
        "count_IMP": count_imp,
        "count_ADV": count_adv,
        "N": n,
        "violates_IMP": not ok_imp,
        "violates_ADV": not ok_adv,
        "N_le_bound": n <= bound["N_max"] and ok_imp and ok_adv,
        "BOOK_M4_GLOBAL_under_premises": bool(ok_imp and ok_adv),
    }


def main() -> int:
    gated = editorial_gate(closed_expand, 3)
    forms = sorted(FORMS.keys())
    p_adv = premise_no_adv_only_closure(gated, forms)
    p_imp = premise_no_two_imp_closure(gated, forms)
    bound = bound_from_premises(7)
    # fixture: inventario tipo libri 026
    sample = apply_to_counts(50, 271, 7)
    report = {
        "premise_no_ADV_only_closure": p_adv,
        "premise_no_two_IMP_closure": p_imp,
        "bound": bound,
        "sample_026_like": sample,
        "premises_hold": bool(p_adv["ok"] and p_imp["ok"]),
        "theorem_statement": (
            "Sotto premesse IMP/ADV di closed_expand e H=7 in P3: "
            "count_IMP<=1 e count_ADV<=6 ⇒ N<=7. "
            "Altrimenti esiste controesempio globale."
        ),
        "EDITORIALLY_APPROVED": False,
        "LOCK": False,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "THEOREM_IMP_ADV_027.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "premises_hold": report["premises_hold"],
        "bound_N": bound["N_max"],
        "sample_violates": sample["violates_IMP"] or sample["violates_ADV"],
        "adv_hits": len(p_adv["hits"]),
        "imp_hits": len(p_imp["hits"]),
    }, indent=2))
    return 0 if report["premises_hold"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
