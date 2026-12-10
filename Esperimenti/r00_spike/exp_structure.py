"""Esperimenti strutturali: baseline v0.2, lineare/circolare, dead-end, reverse."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from domain import (
    enumerate_paths,
    expected_count,
    formula_circular_uniform,
    no_dead_end,
    reverse_closure_ok,
)

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "baseline_001"


def baseline_v02_compare() -> dict:
    sys.path.insert(0, str(BASE))
    import baseline as bl  # type: ignore

    banks_a = [p.split() for p in bl.A]
    banks_b = [p.split() for p in bl.B]
    # Profilo v0.2: escludere k=1
    a_v02 = expected_count(banks_a, range(2, 7), circular=True)
    a_hist = 65496
    a_theory_note = a_hist - 24  # 24 = 6 pagine * 4 parole * 1 direzione per k=1
    b_even = expected_count(banks_b, (2, 4, 6), circular=True)
    # Conteggio enumerato reale
    a_enum = sum(1 for _ in enumerate_paths(banks_a, range(2, 7), True))
    b_enum = sum(1 for _ in enumerate_paths(banks_b, (2, 4, 6), True))
    return {
        "A_historical_paths_incl_k1": a_hist,
        "A_v02_theory_excl_k1": a_theory_note,
        "A_v02_expected_count": a_v02,
        "A_v02_enumerated": a_enum,
        "A_match": a_v02 == a_enum == a_theory_note,
        "B_historical": 52416,
        "B_v02_expected": b_even,
        "B_enumerated": b_enum,
        "B_match": b_even == b_enum == 52416,
        "note": "A storico non e accettazione v0.2; B resta ristretto a lunghezze pari.",
    }


def linear_vs_circular() -> dict:
    n = 4
    lengths_all = [2, 3, 4]
    circ = no_dead_end(n, lengths_all, circular=True)
    lin_all = no_dead_end(n, lengths_all, circular=False)
    # Lineare con sola chiusura k=4: partenza centrale fallisce
    lin_fixed4 = no_dead_end(n, [4], circular=False)
    circ_fixed4 = no_dead_end(n, [4], circular=True)
    rev_c = reverse_closure_ok(n, lengths_all, True)
    rev_l = reverse_closure_ok(n, lengths_all, False)
    # Conteggi uniformi W=2
    banks = [["a", "b"]] * n
    c_count = expected_count(banks, lengths_all, True)
    l_count = expected_count(banks, lengths_all, False)
    formula = formula_circular_uniform(n, 2, lengths_all)
    return {
        "circular_no_dead_end_K234": circ,
        "linear_no_dead_end_K234": lin_all,
        "linear_fixed_K4_dead_ends": lin_fixed4,
        "circular_fixed_K4": circ_fixed4,
        "reverse_circular": rev_c,
        "reverse_linear": rev_l,
        "count_circular_W2": c_count,
        "count_linear_W2": l_count,
        "formula_circular_uniform": formula,
        "formula_matches_enum": formula == c_count,
        "finding": (
            "Lineare con K={4} lascia partenze senza chiusura nella direzione "
            "che esaurisce le pagine; circolare con K={4} evita il bordo."
        ),
    }


def stop_profiles() -> dict:
    """Confronta stop-after-m vs chiusure strutturali fisse."""
    n = 6
    # Profilo S1: tutte le k in [m..N]
    m = 2
    s1 = list(range(m, n + 1))
    # Profilo S2: solo lunghezze strutturali {3,6}
    s2 = [3, 6]
    # Profilo S3: solo pari (baseline B)
    s3 = [2, 4, 6]
    out = {}
    for name, K in [("S1_all_ge_m", s1), ("S2_structural", s2), ("S3_even", s3)]:
        out[name] = {
            "K": K,
            "circular": no_dead_end(n, K, True),
            "linear": no_dead_end(n, K, False),
            "reverse_circular": reverse_closure_ok(n, K, True),
            "paper_signal": (
                "S1: lettore decide stop dopo m se 'frase completa' — "
                "ambigua su carta senza segnale. "
                "S2/S3: lunghezza fissata riconoscibile (passi/parita) — "
                "eseguibile analogicamente se istruita."
            ),
        }
    out["implication"] = (
        "Chiusura 'solo quando la frase e completa' senza segnale cartaceo "
        "non e eseguibile dal solo libro; richiede regola analogica esplicita "
        "oppure accettazione di stop basato su giudizio del lettore (fuori contratto)."
    )
    return out


def main() -> None:
    report = {
        "baseline_v02": baseline_v02_compare(),
        "linear_vs_circular": linear_vs_circular(),
        "stop_profiles": stop_profiles(),
    }
    out = ROOT / "results" / "exp_structure.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"wrote": str(out), "A_match": report["baseline_v02"]["A_match"],
                      "dead_end_linear_K4": not report["linear_vs_circular"]["linear_fixed_K4_dead_ends"]["ok"]},
                     indent=2))


if __name__ == "__main__":
    main()
