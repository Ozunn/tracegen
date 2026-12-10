"""Enumerazione vs DFA/automata-lib vs Z3; Hypothesis; anti-tautologia."""
from __future__ import annotations

import json
from pathlib import Path

from automata.fa.dfa import DFA
from hypothesis import given, settings, strategies as st
import hypothesis
from z3 import And, Bool, If, Int, Not, Or, Solver, Xor, sat, unsat

from domain import enumerate_paths, expected_count, no_dead_end, page_ids

ROOT = Path(__file__).resolve().parent


def build_path_dfa(n: int, k: int, circular: bool) -> DFA:
    """DFA che accetta le stringhe di indici pagina legali di lunghezza k."""
    language = set()
    for start in range(n):
        for d in (1, -1):
            ids = page_ids(start, d, k, n, circular)
            if ids and len(set(ids)) == len(ids):
                language.add("".join(str(i) for i in ids))
    if not language:
        return DFA(
            states={"q0"},
            input_symbols=set("0123456789"),
            transitions={"q0": {c: "q0" for c in "0123456789"}},
            initial_state="q0",
            final_states=set(),
        )
    alphabet = set("".join(language))
    return DFA.from_finite_language(input_symbols=alphabet, language=language)


def enum_vs_dfa(n: int = 4, k: int = 3) -> dict:
    banks = [["w"]] * n  # una parola: conta solo i percorsi di pagine
    enum_ids = {
        "".join(str(i) for i in ids)
        for ids, _, _, _ in enumerate_paths(banks, [k], True)
    }
    dfa = build_path_dfa(n, k, True)
    dfa_lang = set(dfa)
    return {
        "n": n,
        "k": k,
        "enum_count": len(enum_ids),
        "dfa_count": len(dfa_lang),
        "equal": enum_ids == dfa_lang,
        "expected_formula": expected_count(banks, [k], True),
    }


def z3_no_dead_end(n: int, lengths, circular: bool) -> dict:
    """SMT: esiste almeno una chiusura per ogni (s,d)."""
    s = Solver()
    # Variabili: per ogni (start,dir,k) booleano reachable
    facts = []
    for start in range(n):
        for d_i, d in enumerate((1, -1)):
            options = []
            for k in lengths:
                ids = page_ids(start, d, k, n, circular)
                ok = bool(ids) and len(set(ids)) == len(ids)
                b = Bool(f"r_{start}_{d}_{k}")
                s.add(b == ok)
                options.append(b)
            # Almeno una chiusura
            s.add(Or(options))
            facts.append((start, d, options))
    status = s.check()
    independent = no_dead_end(n, lengths, circular)
    return {
        "z3": str(status),
        "enum_ok": independent["ok"],
        "agree": (status == sat and independent["ok"])
        or (status == unsat and not independent["ok"]),
        "enum_failures": independent["failures"],
    }


def z3_agreement_counterexample() -> dict:
    """Cerca assegnamento N-V-N con accordo fallito: deve essere SAT come controesempio."""
    s = Solver()
    n0 = Int("num0")
    nv = Int("numV")
    n1 = Int("num1")
    s.add(Or(n0 == 0, n0 == 1))
    s.add(Or(nv == 0, nv == 1))
    s.add(Or(n1 == 0, n1 == 1))
    # Vincolo di validita: num soggetto == num verbo
    valid = n0 == nv
    s.push()
    s.add(Not(valid))
    bad = s.check()
    model = None
    if bad == sat:
        m = s.model()
        model = {str(k): m[k].as_long() for k in [n0, nv, n1]}
    s.pop()
    s.add(valid)
    good = s.check()
    return {
        "find_bad_agreement": str(bad),
        "bad_model": model,
        "exists_good": str(good),
        "note": "Z3 trova sia violazioni sia modelli validi; non e un accettore del generatore.",
    }


def tautology_trap() -> dict:
    """Mostra che un 'verificatore' che copia le regole del generatore e inutile."""
    # Generatore: accetta tutte le stringhe di lunghezza 3 sull'alfabeto {a,b}
    gen = lambda w: len(w) == 3 and set(w) <= {"a", "b"}
    # Verificatore tautologico: stessa regola
    taut = gen
    # Verificatore indipendente: richiede pattern a b a
    indep = lambda w: w == tuple("aba") or w == tuple("bab")
    universe = [("a", "a", "a"), ("a", "b", "a"), ("b", "a", "b"), ("b", "b", "b")]
    gen_set = [w for w in universe if gen(w)]
    taut_rejects = [w for w in gen_set if not taut(w)]
    indep_rejects = [w for w in gen_set if not indep(w)]
    return {
        "generator_accepts": ["".join(w) for w in gen_set],
        "tautological_rejects": ["".join(w) for w in taut_rejects],
        "independent_rejects": ["".join(w) for w in indep_rejects],
        "lesson": (
            "Il verificatore tautologico non trova mai errori. "
            "Solo un accettore con regola distinta puo falsificare."
        ),
        "pass_anti_tautology_test": len(taut_rejects) == 0 and len(indep_rejects) > 0,
    }


def hypothesis_reverse_property() -> dict:
    @settings(max_examples=80, deadline=None)
    @given(
        st.integers(min_value=3, max_value=8),
        st.sampled_from([True, False]),
    )
    def prop(n, circular):
        lengths = list(range(2, n + 1))
        # Per circolare, reverse_closure su tutte le K complete deve valere.
        from domain import reverse_closure_ok

        if circular:
            assert reverse_closure_ok(n, lengths, True)["ok"]
        else:
            # Lineare: reverse non sempre true per tutte le lunghezze da ogni start
            # Proprieta piu debole: se un percorso esiste, il reverse strutturale
            # delle pagine esiste come tupla invertita (non come K(end,-d) uguale).
            for start in range(n):
                for d in (1, -1):
                    ids = page_ids(start, d, 2, n, False)
                    if ids:
                        assert page_ids(ids[-1], -d, 2, n, False) == tuple(reversed(ids))

    try:
        prop()
        return {"hypothesis_version": hypothesis.__version__, "result": "PASS"}
    except Exception as exc:  # noqa: BLE001
        return {
            "hypothesis_version": hypothesis.__version__,
            "result": "FAIL",
            "error": str(exc),
        }


def main() -> None:
    report = {
        "enum_vs_dfa": enum_vs_dfa(4, 3),
        "z3_circular_ok": z3_no_dead_end(4, [2, 3, 4], True),
        "z3_linear_fixed4": z3_no_dead_end(4, [4], False),
        "z3_agreement": z3_agreement_counterexample(),
        "tautology_trap": tautology_trap(),
        "hypothesis_reverse": hypothesis_reverse_property(),
    }
    out = ROOT / "results" / "exp_symbolic.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "wrote": str(out),
        "enum_dfa_equal": report["enum_vs_dfa"]["equal"],
        "z3_linear_unsat_expected": report["z3_linear_fixed4"]["z3"] == "unsat",
        "anti_tautology": report["tautology_trap"]["pass_anti_tautology_test"],
        "hypothesis": report["hypothesis_reverse"]["result"],
    }, indent=2))


if __name__ == "__main__":
    main()
