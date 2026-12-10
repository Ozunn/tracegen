"""Verificatori indipendenti: DFA da regole, Z3 su vincoli nativi, anti-tautologia."""
from __future__ import annotations

from typing import Dict, Iterable, List, Set, Tuple

from automata.fa.dfa import DFA
from z3 import And, Distinct, Int, Not, Or, Solver, sat, unsat

from acceptors import abstract_svtm_closed, g1_number_subj_verb


def dfa_from_role_rule(roles: Iterable[str], min_k: int = 3) -> DFA:
    """DFA sull'alfabeto dei ruoli: accetta stringhe dove a k>=min_k compare S e V
    e almeno T o M. Costruito dalla regola, non dall'elenco percorsi."""
    alphabet = set(roles)
    # Stati: frozenset di ruoli visti + lunghezza saturata come flag >=min via count capped
    # Usa stati stringa "seen|len"
    states: Set[str] = set()
    transitions: Dict[str, Dict[str, str]] = {}
    final: Set[str] = set()
    # BFS costruzione fino a lunghezza ragionevole 8
    from collections import deque

    q = deque([("{}", 0)])
    states.add("{}|0")
    while q:
        seen_s, ln = q.popleft()
        name = f"{seen_s}|{ln}"
        transitions.setdefault(name, {})
        seen = set() if seen_s == "{}" else set(seen_s.split(","))
        for a in alphabet:
            nseen = sorted(seen | {a})
            nln = min(ln + 1, min_k)
            ns = ",".join(nseen) if nseen else "{}"
            nxt = f"{ns}|{nln}"
            transitions[name][a] = nxt
            if nxt not in states:
                states.add(nxt)
                q.append((ns, nln))
    for st in states:
        seen_s, ln_s = st.split("|")
        ln = int(ln_s)
        seen = set() if seen_s == "{}" else set(seen_s.split(","))
        transitions.setdefault(st, {a: st for a in alphabet})
        # complete missing
        for a in alphabet:
            transitions[st].setdefault(a, st)
        if ln >= min_k and {"S", "V"} <= seen and (seen & {"T", "M"}):
            final.add(st)
    return DFA(
        states=states,
        input_symbols=alphabet,
        transitions=transitions,
        initial_state="{}|0",
        final_states=final,
        allow_partial=False,
    )


def z3_subj_verb_not_object() -> Dict[str, object]:
    """Vincolo nativo: num(S)==num(V); num(O) libero. Cerca controesempio se si
    imponesse erroneamente num(O)==num(V)."""
    s = Solver()
    ns, nv, no = Int("nS"), Int("nV"), Int("nO")
    for v in (ns, nv, no):
        s.add(Or(v == 0, v == 1))
    correct = ns == nv
    wrong_object_rule = And(ns == nv, no == nv)
    # Esiste modello corretto con oggetto diverso dal verbo
    s.push()
    s.add(correct, no != nv)
    r1 = s.check()
    m1 = None
    if r1 == sat:
        m = s.model()
        m1 = {str(k): m[k].as_long() for k in (ns, nv, no)}
    s.pop()
    # La regola sbagliata esclude quel modello
    s.push()
    s.add(wrong_object_rule, no != nv)
    r2 = s.check()
    s.pop()
    return {
        "exists_good_with_object_diff": str(r1),
        "model": m1,
        "wrong_rule_allows_object_diff": str(r2),
        "lesson": "Imporre accordo all'oggetto e una semplificazione indebita.",
        "python_check": g1_number_subj_verb(
            [
                {"role": "S", "num": "pl"},
                {"role": "V", "num": "pl"},
                {"role": "O", "num": "sg"},
            ]
        ),
    }


def z3_inevitable_closure_roles(role_seq_vars_max: int = 4) -> Dict[str, object]:
    """Z3: per una permutazione di pagine-ruolo fisse senza rivisita, la chiusura
    astratta e inevitabile? Codifica diretta, non copia di un conteggio."""
    roles = ["S", "V", "T", "M"]
    s = Solver()
    # posizione 0..3 assegna biiettivamente i ruoli
    pos = [Int(f"p{i}") for i in range(4)]
    for p in pos:
        s.add(p >= 0, p <= 3)
    s.add(Distinct(*pos))
    # pos[i] = role id in {0=S,1=V,2=T,3=M}; biiezione = permutazione pagine-ruolo
    # Chiusura a k: insieme ruoli[:k] contiene 0 e 1 e (2 o 3)
    def closed(k):
        have = []
        for r in range(4):
            have.append(Or([pos[i] == r for i in range(k)]))
        return And(have[0], have[1], Or(have[2], have[3]))

    # Esiste assegnamento senza chiusura a 3 e senza a 4?
    s.add(Not(closed(3)), Not(closed(4)))
    status = s.check()
    return {
        "unsat_means_inevitable_on_permutation_model": str(status),
        "expected": "unsat",
        "pass": status == unsat,
    }


def anti_tautology() -> Dict[str, object]:
    gen = lambda w: len(w) >= 3
    indep = lambda w: abstract_svtm_closed(w, len(w))
    universe = [
        ("T", "M", "T"),
        ("S", "V", "T"),
        ("T", "S", "V"),
        ("M", "T", "S", "V"),
    ]
    gen_ok = [u for u in universe if gen(u)]
    taut_reject = [u for u in gen_ok if not gen(u)]
    indep_reject = [u for u in gen_ok if not indep(u)]
    return {
        "taut_rejects": taut_reject,
        "indep_rejects": ["".join(x) for x in indep_reject],
        "pass": len(taut_reject) == 0 and len(indep_reject) > 0,
    }
