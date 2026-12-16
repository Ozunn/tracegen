"""Fixture negative: violazione rilevata != crash; livello specifico obbligatorio."""
from __future__ import annotations

from typing import Any, Callable

from symbolic import family_spec as FS
from symbolic.combinatorics import cartesian
from symbolic.integral_accept import integral_compatibility
from symbolic.preflight import preflight_symbol
from symbolic.verify_trace import verify_morphosyntax, verify_trace


def _expect_fail(name: str, pred: Callable[[], dict[str, Any]], key: str = "status") -> dict[str, Any]:
    try:
        res = pred()
    except Exception as e:
        return {
            "id": name,
            "detected": False,
            "status": "ERROR",
            "blocked": True,
            "via": "exception",
            "error": str(e),
            "note": "crash != violazione correttamente rilevata",
        }
    st = res.get(key) or res.get("overall_machine") or res.get("preflight_pass")
    if isinstance(st, bool):
        fail = st is False
    else:
        fail = st in {"FAIL", "FAIL_MACHINE"} or (
            isinstance(res.get("all_necessary_ok"), bool) and res["all_necessary_ok"] is False
        )
    return {"id": name, "detected": bool(fail), "status": "OK", "result": res}


def _level(name: str, pred: Callable[[], dict], *, level: str, expect: str) -> dict[str, Any]:
    try:
        res = pred()
    except Exception as e:
        return {
            "id": name,
            "detected": False,
            "status": "ERROR",
            "blocked": True,
            "error": str(e),
            "expected_level": level,
            "expected_status": expect,
        }
    if level in {"all_necessary_ok", "integral"}:
        got = res.get(level)
        ok = got == expect
        return {
            "id": name,
            "detected": bool(ok),
            "status": "OK",
            "result": res,
            "expected_level": level,
            "expected_status": expect,
            "got": got,
        }
    if level == "overall_machine":
        got = res.get("overall_machine")
    else:
        node = res.get(level)
        got = node.get("status") if isinstance(node, dict) else None
    ok = got == expect
    return {
        "id": name,
        "detected": bool(ok),
        "status": "OK",
        "result": res,
        "expected_level": level,
        "expected_status": expect,
        "got": got,
    }


def run_all_negatives() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []

    rows.append(
        _level(
            "NEG1_agreement_schema",
            lambda: verify_trace(
                ["meriti", "davvero", "nuovi", "occasioni"],
                list(FS.SYMBOLS),
            ),
            level="schema_lock",
            expect="FAIL",
        )
    )
    rows.append(
        _level(
            "NEG2_person_schema",
            lambda: verify_trace(
                ["merita", "davvero", "nuove", "occasioni"],
                list(FS.SYMBOLS),
            ),
            level="schema_lock",
            expect="FAIL",
        )
    )
    # NEG3: italiano 3p possibile, ma viola schema 2s
    r3 = verify_trace(["meritano", "davvero", "nuove", "occasioni"], list(FS.SYMBOLS))
    rows.append(
        {
            "id": "NEG3_schema_2s_not_grammar_error",
            "detected": (
                r3.get("overall_machine") == "FAIL"
                and (r3.get("schema_lock") or {}).get("status") == "FAIL"
                and "schema" in str((r3.get("schema_lock") or {}).get("note", "")).lower()
            ),
            "status": "OK",
            "result": r3,
            "expected_level": "schema_lock",
            "note": "FAIL di schema; non etichettato come errore grammaticale indipendente",
        }
    )
    lex = [FS.LEXICA[s] for s in FS.SYMBOLS]
    product_rows = list(cartesian(lex))
    sparse = product_rows[:10]
    ic = integral_compatibility(sparse, lex)
    rows.append(
        {
            "id": "NEG4_sparse_accept_sets",
            "detected": ic["integral"] is False and ic["sets_equal"] is False,
            "status": "OK",
            "result": ic,
            "expected_level": "integral",
            "rule": "Accept sparso != prodotto cartesiano",
        }
    )
    rows.append(
        _level(
            "NEG5_outside_family",
            lambda: verify_trace(
                ["meriti", "davvero", "nuove", "orizzonti"],
                list(FS.SYMBOLS),
            ),
            level="family",
            expect="FAIL",
        )
    )
    rows.append(
        _level(
            "NEG6_density_gt_vocab",
            lambda: preflight_symbol(["a", "b"], [["a", "b", "a"]], d=3, r_max=2),
            level="all_necessary_ok",
            expect=False,
        )
    )

    def neg7():
        return preflight_symbol(
            FS.LEXICA["square"],
            [["meriti", "desideri"], ["desideri", "meriti"]],
            d=2,
            r_max=2,
        )

    r7 = neg7()
    rows.append(
        {
            "id": "NEG7_duplicate_page_order",
            "detected": r7.get("duplicate_page_sets", 0) > 0 or not r7.get("all_necessary_ok"),
            "status": "OK",
            "result": r7,
            "expected_level": "duplicate_page_sets",
        }
    )
    r8 = preflight_symbol(
        ["a", "b", "c", "d"],
        [["a", "b"], ["a", "c"]],
        d=2,
        r_max=1,
    )
    rows.append(
        {
            "id": "NEG8_rmax_no_dup_pages",
            "detected": (not r8.get("all_necessary_ok")) and (r8.get("max_freq") or 0) > 1,
            "status": "OK",
            "result": r8,
            "expected_level": "max_freq",
        }
    )
    rows.append(
        _level(
            "NEG9_symbol_order_full_verify",
            lambda: verify_trace(
                ["meriti", "davvero", "nuove", "occasioni"],
                ["square", "rhombus", "triangle", "circle"],
            ),
            level="formal_path",
            expect="FAIL",
        )
    )
    rows.append(
        _level(
            "NEG10_missing_reading",
            lambda: verify_trace(
                ["tavolo", "davvero", "nuove", "occasioni"],
                list(FS.SYMBOLS),
            ),
            level="schema_lock",
            expect="FAIL",
        )
    )
    m = verify_morphosyntax(["meriti", "davvero", "nuove", "occasioni"], [])
    rows.append(
        {
            "id": "NEG11_morphosyntax_empty_evidence",
            "detected": m.get("status") == "UNKNOWN",
            "status": "OK",
            "result": m,
            "expected_level": "morphosyntax",
            "expected_status": "UNKNOWN",
        }
    )
    # NEG12: fake PASS non allineato non diventa PASS
    m12 = verify_morphosyntax(["meriti", "davvero", "nuove", "occasioni"], [{"status": "PASS"}])
    rows.append(
        {
            "id": "NEG12_morphosyntax_fake_pass",
            "detected": m12.get("status") != "PASS",
            "status": "OK",
            "result": m12,
            "expected_level": "morphosyntax",
        }
    )
    # NEG13: pagine vuote non valide
    r13 = preflight_symbol(["a", "b", "c"], [], d=2, r_max=2)
    rows.append(
        {
            "id": "NEG13_empty_pages",
            "detected": r13.get("all_necessary_ok") is False and r13.get("P_symbol") == 0,
            "status": "OK",
            "result": r13,
            "expected_level": "has_pages",
        }
    )
    # NEG14: vocabolario duplicato segnalato
    r14 = preflight_symbol(
        ["a", "a", "b"],
        [["a", "b"]],
        d=2,
        r_max=2,
    )
    rows.append(
        {
            "id": "NEG14_dup_vocab",
            "detected": (r14.get("duplicate_vocab_entries") or 0) > 0 and not r14.get("all_necessary_ok"),
            "status": "OK",
            "result": r14,
            "expected_level": "duplicate_vocab_entries",
        }
    )
    # NEG15: percorso errato su traccia parziale = FAIL
    r15 = verify_trace(["meriti", "davvero"], ["square", "rhombus"])
    rows.append(
        {
            "id": "NEG15_partial_wrong_path_fail",
            "detected": r15.get("overall_machine") == "FAIL"
            and (r15.get("formal_path") or {}).get("status") == "FAIL",
            "status": "OK",
            "result": r15,
            "expected_level": "formal_path",
        }
    )

    ok = all(r.get("detected") for r in rows)
    return {"negatives": rows, "all_detected": ok, "n": len(rows)}
