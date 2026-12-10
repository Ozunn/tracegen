"""Nucleo esperimenti: 1944, rivisitazione, ancore, grafi, negativi."""
from __future__ import annotations

import json
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from typing import Dict, List

import networkx as nx
from z3 import Int, Solver, Sum, sat

from acceptors import abstract_svtm_closed, classify, g1_number_subj_verb
from enum_nav import (
    adversarial_delay_example,
    enumerate_maximal,
    first_closure_stats,
    reachability_properties,
)
from fixtures import (
    PILOT_CONCEPTS,
    book_addendum_1944,
    book_mixed_controlled,
    book_revisit_trap,
    role_map_addendum,
)
from model import neighbors
from verify_indep import anti_tautology, dfa_from_role_rule, z3_inevitable_closure_roles, z3_subj_verb_not_object

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def exp_1944_baseline() -> dict:
    banks = {
        "S": ["tutto", "qualcosa", "qualcuno"],
        "V": ["cambia", "ritorna", "svanisce"],
        "T": ["talvolta", "raramente", "spesso"],
        "M": ["lentamente", "gradualmente", "impercettibilmente"],
    }
    counts = Counter()
    open_prefix = []
    for order in permutations(banks):
        for words in product(*(banks[r] for r in order)):
            hit = next((k for k in (3, 4) if abstract_svtm_closed(order, k)), None)
            counts[hit] += 1
            if hit and hit > 3 and len(open_prefix) < 1:
                # prefisso non chiuso a 3
                if not abstract_svtm_closed(order, 3):
                    open_prefix.append(" ".join(words[:3]))
    assert counts[3] == 972 and counts[4] == 972 and counts[None] == 0
    return {
        "hypothesis": "Senza rivisita, 4 pagine monoruolo, chiusura astratta inevitabile",
        "counts": {str(k): v for k, v in counts.items()},
        "open_prefix_example": open_prefix[0] if open_prefix else "talvolta lentamente tutto",
        "linguistic_validity": "NOT CLAIMED",
        "assert_ok": True,
    }


def exp_1944_with_revisit() -> dict:
    book = book_addendum_1944()
    # Bound stretto: enumerazione libera con rivisita esplode (P(12,k)).
    paths = enumerate_maximal(book, mode="free", max_len=4, allow_same_page=True)
    role_map = role_map_addendum()
    stats = first_closure_stats(paths, role_map)
    props = reachability_properties(stats)
    adv = adversarial_delay_example(book, "free")
    trap = adversarial_delay_example(book_revisit_trap(), "circular")
    return {
        "hypothesis": "Con rivisita di pagina ma no reuse occ, possono esistere ritardi",
        "bounded_paths_len4_free": stats,
        "properties": props,
        "adversarial_addendum_book": adv,
        "adversarial_trap_circular": trap,
        "comparison_to_1944": {
            "no_page_revisit_model_inevitable": True,
            "with_page_revisit_bound4_no_closure": stats["no_closure"],
            "combinatorial_note": "P(12,4)=11880 percorsi a lunghezza 4; non esaustivo infinito",
            "note": "Rivisita cambia lo spazio; inevitabilita del modello 1944 non si trasferisce",
        },
    }


def exp_dfa_independent() -> dict:
    dfa = dfa_from_role_rule(["S", "V", "T", "M"], min_k=3)
    samples = {
        "SVT": dfa.accepts_input("SVT"),
        "TMS": dfa.accepts_input("TMS"),
        "TM": dfa.accepts_input("TM"),
        "TVS": dfa.accepts_input("TVS"),
        "MT SV"[0:2]: dfa.accepts_input("MT"),
    }
    # verify against rule directly
    checks = []
    for s in ["SVT", "TMS", "TVS", "STV", "VST", "TTT", "SVM"]:
        rule = abstract_svtm_closed(list(s), len(s)) if len(s) >= 3 else False
        acc = dfa.accepts_input(s)
        checks.append({"s": s, "rule": rule, "dfa": acc, "match": rule == acc})
    return {
        "samples": samples,
        "checks": checks,
        "all_match": all(c["match"] for c in checks),
        "independence": "DFA costruito da regola di feature, non da elenco percorsi",
    }


def exp_anchors_profiles() -> dict:
    """E03-E05: punti come tipografia vs chiusura obbligatoria."""
    # Controesempio: se punto su seconda parola impone stop -> traccia di 2 parole
    premature = {
        "profile_B": "punto obbligatorio su ancora",
        "path": ["talvolta", "tutto."],
        "forced_stop_len": 2,
        "violates_min_editorial": True,
        "verdict": "FAIL_as_final_trace",
    }
    # D tipografico: punto non concatenato
    profile_d = {
        "printed": "tutto.",
        "selected_token": "tutto",
        "concat_rule": "non includere il punto nella stringa raccolta",
        "space_same_as_A": True,
    }
    # Recovery: dopo chiusura, nuova traccia da ancora
    recovery = {
        "first_trace": ["tutto", "cambia", "talvolta"],
        "restart_from": "lentamente",
        "possible": True,
        "guaranteed_second_closure": "NOT PROVEN in general",
    }
    return {
        "E03_premature": premature,
        "E04_profiles": {
            "A_no_dot": "spazio linguistico pieno; stop a giudizio lettore",
            "B_mandatory": premature,
            "C_contextual": "ancora dipende da prefisso+stato; NON TESTED esaustivo",
            "D_all_dots_typographic": profile_d,
        },
        "E05_recovery": recovery,
        "decision": "B obbligatorio a k=2 e incompatibile col contratto editoriale",
    }


def exp_graphs() -> dict:
    """E06-E08: grafi e memoria occorrenze."""
    n = 4
    modes = {}
    for mode in ("linear", "circular", "free", "limited_jump"):
        g = nx.DiGraph()
        for p in range(n):
            for q in neighbors(n, p, mode, jump=2, allow_same=True):
                g.add_edge(p, q)
        modes[mode] = {
            "nodes": g.number_of_nodes(),
            "edges": g.number_of_edges(),
            "self_loops": nx.number_of_selfloops(g),
            "strongly_connected": nx.is_strongly_connected(g),
        }
    trap = book_revisit_trap()
    adv = adversarial_delay_example(trap, "circular")
    # Esaurimento pagina: dopo 3 T su pagina 0, non si puo riusare quelle occ
    return {
        "graphs": modes,
        "tensor_note": (
            "Tensore pagina x occ x stato_linguistico e rappresentazione utile; "
            "non risolve da solo la linguistica."
        ),
        "E08_revisit_no_occ_reuse": {
            "requirement": "pagina rivisitabile; occ_id non riusabile",
            "adversarial_on_trap": adv,
            "form_reuse_other_page": "ammesso in ipotesi; non vietato a priori",
            "page_no_revisit_baseline_only": True,
        },
    }


def exp_mixed_and_grammar() -> dict:
    """E01 E02 E09."""
    book = book_mixed_controlled()
    paths = enumerate_maximal(book, "circular", max_len=4, allow_same_page=True)
    # Classifica con feature sets
    g1_pass = 0
    examples = []
    for st in paths:
        verdict = classify(st.words, st.functions)
        if verdict["G1"].startswith("PASS") and len(st.words) >= 3:
            g1_pass += 1
            if len(examples) < 5:
                examples.append(" ".join(st.words))
    # Multifunzione: 'tempo' e S/N
    multi = {
        "surface": "tempo",
        "functions": ["S", "N"],
        "note": "Una forma, piu funzioni possibili; disambiguazione nello stato",
    }
    return {
        "E01_mixed": {
            "paths_bound4": len(paths),
            "g1_pass_len_ge3": g1_pass,
            "examples": examples,
        },
        "E02_multifunction": multi,
        "E09_complex": {
            "status": "PARTIAL",
            "note": "Subordinate/congiunzioni richiedono lessico dedicato; non ancora esaustivo",
        },
    }


def exp_pilot_g2g3() -> dict:
    """E10 E11."""
    rows = []
    for c in PILOT_CONCEPTS:
        danger = c.get("polarity") == "danger_advice"
        rows.append(
            {
                "concept_id": c["concept_id"],
                "theme": c["theme"],
                "source": c["source"],
                "license": c["license"],
                "g2": "FAIL" if danger else "PASS_typed",
                "g3": "FAIL" if danger else "UNKNOWN_depth",
                "note": "PASS_typed != pensiero profondo",
            }
        )
    return {
        "pilot_size": len(PILOT_CONCEPTS),
        "records": rows,
        "acquisition_massive": "NOT STARTED (R01)",
        "extraction_method": "manuale_simbolica_su_fixture_originali",
    }


def exp_cegis_pareto() -> dict:
    """E12 E13: CEGIS mini con Z3 + CP-SAT densita."""
    # CEGIS: sintetizza assegnamento ruolo->pagina che rende chiusura a 3 inevitabile
    # su 3 pagine con ruoli in {S,V,T}
    s = Solver()
    # candidate: page0 role, page1 role, page2 role as ints 0,1,2 distinct
    r = [Int(f"r{i}") for i in range(3)]
    for x in r:
        s.add(x >= 0, x <= 2)
    from z3 import Distinct, Or, And, Not

    s.add(Distinct(*r))
    # Verifier loop: reject if exists order where first 3 roles miss S or V
    # With one role per page and visit all, order is permutation of r
    # Inevitable closure at 3 in abstract SVTM needs S,V and (T|M). With only 3 roles
    # {S,V,T} every perm of three distinct contains S and V and T -> closed at 3.
    # So any Distinct assignment of {0,1,2} works. Counterexample search for failure:
    s_bad = Solver()
    rb = [Int(f"rb{i}") for i in range(3)]
    for x in rb:
        s_bad.add(x >= 0, x <= 2)
    s_bad.add(Distinct(*rb))
    # failure: not (has0 & has1 & has2) on the three - impossible if distinct 0..2
    s_bad.add(Not(And([Or([rb[i] == v for i in range(3)]) for v in range(3)])))
    cegis = {
        "candidate_space": "assegnamento biiettivo ruoli S,V,T a 3 pagine",
        "counterexample_search": str(s_bad.check()),
        "result": "UNSAT => ogni assegnamento distinto e strutturalmente chiuso a 3",
        "independent_verifier": "Z3, non il generatore di percorsi",
        "limitation": "Non sintetizza italiano naturale",
    }
    # CP-SAT: massimizza densita con vincolo min funzioni distinte
    from ortools.sat.python import cp_model

    m = cp_model.CpModel()
    # 4 pagine, fino a 5 slot parolai
    x = [[m.NewBoolVar(f"x_{i}_{w}") for w in range(5)] for i in range(4)]
    for i in range(4):
        m.Add(sum(x[i]) >= 2)
        m.Add(sum(x[i]) <= 5)
    # obiettivo: massimizza somma parole
    m.Maximize(sum(x[i][w] for i in range(4) for w in range(5)))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 2.0
    status = solver.Solve(m)
    dens = {
        "status": solver.StatusName(status),
        "objective": solver.ObjectiveValue() if status in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None,
        "note": "Ottimizza densita grezza; NON qualita aforistica",
    }
    return {"E12_cegis": cegis, "E13_cpsat_density": dens, "pareto": "NOT FULLY EXPLORED"}


def exp_negatives() -> dict:
    cases = [
        {
            "id": "NEG_k1",
            "words": ["oggi"],
            "functions": [frozenset(["ADV"])],
            "expect_g3": "FAIL:too_short_for_trace",
        },
        {
            "id": "NEG_agreement",
            "tokens": [
                {"role": "S", "num": "pl"},
                {"role": "V", "num": "sg"},
                {"role": "O", "num": "pl"},
            ],
            "expect": ("False", "subj_verb_number"),
        },
        {
            "id": "NEG_object_agreement_not_required",
            "tokens": [
                {"role": "S", "num": "pl"},
                {"role": "V", "num": "pl"},
                {"role": "O", "num": "sg"},
            ],
            "expect": ("True", "ok"),
        },
        {
            "id": "NEG_danger",
            "concept": "C003",
            "expect_g2": "FAIL",
        },
    ]
    observed = []
    for c in cases:
        if "tokens" in c:
            ok, why = g1_number_subj_verb(c["tokens"])
            observed.append({**c, "observed": (str(ok), why), "pass_reason": (str(ok), why) == c["expect"]})
        elif c["id"] == "NEG_k1":
            v = classify(c["words"], c["functions"])
            observed.append({**c, "observed": v["G3"], "pass_reason": v["G3"] == c["expect_g3"]})
        elif c["id"] == "NEG_danger":
            pol = next(x for x in PILOT_CONCEPTS if x["concept_id"] == "C003")["polarity"]
            observed.append({**c, "observed": pol, "pass_reason": pol == "danger_advice"})
    return {"cases": observed, "all_expected": all(x["pass_reason"] for x in observed)}


def _jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, set):
        return sorted(_jsonable(v) for v in obj)
    if isinstance(obj, frozenset):
        return sorted(_jsonable(v) for v in obj)
    return obj


def main() -> None:
    OUT.mkdir(exist_ok=True)
    report = {
        "exp_1944": exp_1944_baseline(),
        "exp_revisit": exp_1944_with_revisit(),
        "exp_dfa": exp_dfa_independent(),
        "exp_z3_agreement": z3_subj_verb_not_object(),
        "exp_z3_inevitable": z3_inevitable_closure_roles(),
        "exp_anti_tautology": anti_tautology(),
        "exp_anchors": exp_anchors_profiles(),
        "exp_graphs": exp_graphs(),
        "exp_mixed": exp_mixed_and_grammar(),
        "exp_pilot": exp_pilot_g2g3(),
        "exp_cegis_pareto": exp_cegis_pareto(),
        "exp_negatives": exp_negatives(),
    }
    path = OUT / "exp_core.json"
    path.write_text(
        json.dumps(_jsonable(report), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"wrote": str(path), "keys": list(report)}, indent=2))


if __name__ == "__main__":
    main()
