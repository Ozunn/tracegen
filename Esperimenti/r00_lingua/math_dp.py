"""DP sui conteggi di ruolo: riproduce i numeri del supervisore senza enumerare."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results"


def closed_mask(have_s: int, have_v: int, have_t: int, have_m: int, length: int) -> bool:
    return length >= 3 and have_s > 0 and have_v > 0 and (have_t > 0 or have_m > 0)


def count_paths(max_k: int, initial=(3, 3, 3, 3)):
    """Stato: remaining (S,V,T,M) + have flags + length. Conta percorsi di lunghezza k.
    Poiche le occorrenze dello stesso ruolo sono indistinguibili per la chiusura astratta,
    moltiplichiamo per le scelte residue di quel ruolo.
    """

    @lru_cache(maxsize=None)
    def ways(rem_s, rem_v, rem_t, rem_m, hs, hv, ht, hm, length, need_open):
        """need_open=True: conta solo percorsi che non hanno mai chiuso fino a length."""
        if length > 0 and closed_mask(hs, hv, ht, hm, length):
            if need_open:
                return 0
        if length == max_k:
            if need_open:
                return 0 if closed_mask(hs, hv, ht, hm, length) else 1
            return 1
        total = 0
        for role, rem, add in (
            (0, rem_s, (1, 0, 0, 0)),
            (1, rem_v, (0, 1, 0, 0)),
            (2, rem_t, (0, 0, 1, 0)),
            (3, rem_m, (0, 0, 0, 1)),
        ):
            if rem <= 0:
                continue
            ns, nv, nt, nm = rem_s, rem_v, rem_t, rem_m
            if role == 0:
                ns -= 1
            elif role == 1:
                nv -= 1
            elif role == 2:
                nt -= 1
            else:
                nm -= 1
            nhs = hs or add[0]
            nhv = hv or add[1]
            nht = ht or add[2]
            nhm = hm or add[3]
            # se need_open e il prossimo stato chiude, quei rami non contano per open
            branch = ways(ns, nv, nt, nm, nhs, nhv, nht, nhm, length + 1, need_open)
            total += rem * branch
        return total

    total = ways(*initial, 0, 0, 0, 0, 0, False)
    # open = never closed at any prefix >=3 up to max_k
    # Ricorsione con flag ever_closed

    @lru_cache(maxsize=None)
    def ways2(rem_s, rem_v, rem_t, rem_m, hs, hv, ht, hm, length, ever_closed):
        if length == max_k:
            return (0 if ever_closed else 1), (1 if ever_closed else 0)
        open_c = closed_c = 0
        for role, rem, add in (
            (0, rem_s, (1, 0, 0, 0)),
            (1, rem_v, (0, 1, 0, 0)),
            (2, rem_t, (0, 0, 1, 0)),
            (3, rem_m, (0, 0, 0, 1)),
        ):
            if rem <= 0:
                continue
            ns = rem_s - (1 if role == 0 else 0)
            nv = rem_v - (1 if role == 1 else 0)
            nt = rem_t - (1 if role == 2 else 0)
            nm = rem_m - (1 if role == 3 else 0)
            nhs, nhv, nht, nhm = hs or add[0], hv or add[1], ht or add[2], hm or add[3]
            nlen = length + 1
            nclosed = ever_closed or closed_mask(nhs, nhv, nht, nhm, nlen)
            o, c = ways2(ns, nv, nt, nm, nhs, nhv, nht, nhm, nlen, nclosed)
            open_c += rem * o
            closed_c += rem * c
        return open_c, closed_c

    never, ever = ways2(*initial, 0, 0, 0, 0, 0, False)
    return {"k": max_k, "total": never + ever, "never_closed": never, "ever_closed": ever}


def lower_bound_B(non_predicate_count: int) -> dict:
    """Se ogni chiusura richiede >=1 predicato e Q occ non sono predicati, B >= Q+1."""
    return {
        "Q_non_predicate": non_predicate_count,
        "B_lower": non_predicate_count + 1,
        "assumptions": "chiusura richiede almeno un predicato; apertura libera; no reuse occ",
        "sufficient": False,
        "necessary_under_assumptions": True,
    }


def main() -> None:
    OUT.mkdir(exist_ok=True)
    report = {
        "method": "DP su conteggi di ruolo equivalenti (Parikh)",
        "equivalence_note": (
            "Per la chiusura astratta S/V/(T|M) le occorrenze dello stesso ruolo "
            "sono intercambiabili; il moltiplicatore 'rem' conserva il conteggio dei percorsi."
        ),
        "k4": count_paths(4),
        "k9": count_paths(9),
        "k10": count_paths(10),
        "expected_supervisor": {
            "k4_total": 11880,
            "k4_never": 6048,
            "k9_never": 725760,
            "k10_never": 0,
        },
        "bound": lower_bound_B(9),  # se solo 3 V sono predicati, Q=9 non-V
    }
    report["match_k4"] = (
        report["k4"]["total"] == 11880 and report["k4"]["never_closed"] == 6048
    )
    report["match_k9"] = report["k9"]["never_closed"] == 725760
    report["match_k10"] = report["k10"]["never_closed"] == 0
    path = OUT / "math_dp.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("match_k4", "match_k9", "match_k10", "k4", "k9", "k10", "bound")}, indent=2))


if __name__ == "__main__":
    main()
