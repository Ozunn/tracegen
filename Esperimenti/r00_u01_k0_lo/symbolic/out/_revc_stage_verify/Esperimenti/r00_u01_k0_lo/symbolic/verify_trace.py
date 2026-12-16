"""Verifica multilivello di una traccia (non promuove POS a certificazione)."""
from __future__ import annotations

from typing import Any

from symbolic import family_spec as FS
from symbolic.morph_lock import lock_word, connect
from symbolic.tpas_valence import check_nominal_object


def resolve_family(family: dict[str, Any] | None) -> dict[str, Any]:
    """Famiglia esplicita o default FS; non muta FS."""
    if family is None:
        return {
            "symbols": list(FS.SYMBOLS),
            "lexica": {k: list(v) for k, v in FS.LEXICA.items()},
            "lock": {k: dict(v) for k, v in FS.LOCK.items()},
        }
    symbols = list(family.get("symbols") or FS.SYMBOLS)
    lexica = family.get("lexica") or {}
    lock = family.get("lock") or FS.LOCK
    return {
        "symbols": symbols,
        "lexica": {k: list(lexica.get(k) or []) for k in symbols},
        "lock": {k: dict(lock.get(k) or FS.LOCK.get(k) or {}) for k in symbols},
    }


def verify_path_symbols(symbols_chosen: list[str], expected: list[str] | None = None) -> dict[str, Any]:
    """Verifica SOLO il percorso ricevuto. Mai sostituirlo con FS.SYMBOLS."""
    exp = list(expected if expected is not None else FS.SYMBOLS)
    if not isinstance(symbols_chosen, list):
        return {
            "level": "formal_path",
            "status": "FAIL",
            "reason": "symbols_not_list",
            "got": symbols_chosen,
            "expected": exp,
        }
    if len(symbols_chosen) > len(exp):
        return {
            "level": "formal_path",
            "status": "FAIL",
            "reason": "too_many_symbols",
            "got": symbols_chosen,
            "expected": exp,
        }
    missing = [s for s in exp[: len(symbols_chosen)] if s not in symbols_chosen]
    ok = symbols_chosen == exp[: len(symbols_chosen)]
    complete = symbols_chosen == exp
    return {
        "level": "formal_path",
        "status": "PASS" if ok else "FAIL",
        "complete": complete,
        "reason": None if ok else "symbol_order_or_identity",
        "expected_prefix": exp[: len(symbols_chosen)],
        "got": list(symbols_chosen),
        "missing_vs_prefix": missing if not ok else [],
        "length": len(symbols_chosen),
    }


def verify_family_membership(
    words: list[str],
    symbols: list[str] | None,
    family: dict[str, Any] | None = None,
) -> dict[str, Any]:
    fam = resolve_family(family)
    if not words:
        return {"level": "family", "status": "FAIL", "reason": "empty"}
    if symbols is not None and len(symbols) != len(words):
        return {
            "level": "family",
            "status": "FAIL",
            "reason": "len_mismatch_words_symbols",
            "n_words": len(words),
            "n_symbols": len(symbols),
        }
    roles = symbols if symbols is not None else list(fam["symbols"][: len(words)])
    details = []
    ok = True
    for i, w in enumerate(words):
        if i >= len(roles):
            details.append({"word": w, "status": "FAIL", "reason": "no_role"})
            ok = False
            continue
        sym = roles[i]
        allowed = set(fam["lexica"].get(sym) or [])
        hit = w in allowed
        details.append(
            {
                "word": w,
                "symbol": sym,
                "in_family_slot": hit,
                "status": "PASS" if hit else "FAIL",
            }
        )
        if not hit:
            ok = False
    return {
        "level": "family",
        "status": "PASS" if ok else "FAIL",
        "details": details,
        "roles_source": "received_symbols" if symbols is not None else "assumed_family_order",
    }


def verify_schema(
    words: list[str],
    symbols: list[str] | None = None,
    con=None,
    family: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Lucchetto Morph-it sullo schema dichiarato. Non e' grammatica indipendente."""
    fam = resolve_family(family)
    if len(words) != 4:
        return {"level": "schema_lock", "status": "FAIL", "reason": "need_4_words"}
    roles = list(fam["symbols"])
    details = []
    ok = True
    for sym, w in zip(roles, words):
        r = lock_word(w, fam["lock"][sym], con)
        r = dict(r)
        r["form"] = w
        r["word"] = w
        r["symbol_role"] = sym
        r["failure_kind"] = None if r["status"] == "PASS" else "schema_role_mismatch"
        details.append(r)
        if r["status"] != "PASS":
            ok = False
    return {
        "level": "schema_lock",
        "status": "PASS" if ok else "FAIL",
        "details": details,
        "note": (
            "lucchetto Morph-it su schema famiglia; "
            "violazione di schema != dimostrazione di errore grammaticale indipendente"
        ),
    }


def verify_morphosyntax(words: list[str], details_schema: list[dict]) -> dict[str, Any]:
    """
    Richiede evidenze complete allineate a parole e ruoli.
    schema_lock da solo non basta; assenza evidenze = UNKNOWN (mai PASS).
    """
    if len(words) != 4:
        return {"level": "morphosyntax", "status": "FAIL", "reason": "need_4_words"}
    if not details_schema:
        return {
            "level": "morphosyntax",
            "status": "UNKNOWN",
            "reason": "no_schema_evidence",
            "note": "non trasformare assenza di evidenze in PASS",
        }
    if len(details_schema) != len(words):
        return {
            "level": "morphosyntax",
            "status": "UNKNOWN",
            "reason": "evidence_count_mismatch",
            "n_words": len(words),
            "n_evidence": len(details_schema),
        }
    gaps = []
    hard_fail = False
    for w, d in zip(words, details_schema):
        form = d.get("form") or d.get("word")
        if form != w:
            gaps.append({"word": w, "reason": "evidence_word_misaligned", "got": form})
            continue
        if not d.get("symbol_role"):
            gaps.append({"word": w, "reason": "missing_symbol_role"})
            continue
        matched = d.get("matched")
        readings = d.get("readings")
        if matched is None and readings is None:
            gaps.append({"word": w, "reason": "missing_morph_evidence"})
            continue
        if d.get("status") != "PASS":
            hard_fail = True
            gaps.append(
                {
                    "word": w,
                    "reason": "schema_evidence_fail",
                    "failure_kind": d.get("failure_kind") or "schema_role_mismatch",
                }
            )
    if gaps and not hard_fail:
        return {
            "level": "morphosyntax",
            "status": "UNKNOWN",
            "reason": "incomplete_aligned_evidence",
            "gaps": gaps,
            "note": "schema_lock senza evidenze allineate non e' verifica indipendente",
        }
    if hard_fail or gaps:
        return {
            "level": "morphosyntax",
            "status": "FAIL",
            "reason": "aligned_schema_evidence_failed",
            "gaps": gaps,
            "dependent_on": "schema_lock",
            "note": (
                "FAIL ereditato da evidenze di schema; "
                "non prova autonomamente un errore grammaticale italiano"
            ),
        }
    return {
        "level": "morphosyntax",
        "status": "PASS",
        "dependent_on": "schema_lock",
        "note": (
            "S00: accordo ereditato dal lucchetto Morph-it dello schema; "
            "non prova morfologica indipendente"
        ),
    }


def verify_valence(words: list[str]) -> dict[str, Any]:
    """Valenza S00: subset T-PAS. OD nominale != G_sem PASS."""
    if not words:
        return {"level": "valence", "status": "FAIL", "reason": "empty_trace"}
    try:
        r = check_nominal_object(words[0])
        r = dict(r)
        r["perimeter"] = "S00_three_verbs_tpas_subset"
        r["not_semantic_pass"] = True
        r["note"] = (
            (r.get("note") or "")
            + "; presenza pattern OD non implica G_sem PASS su ogni sostantivo"
        ).strip("; ")
        return r
    except FileNotFoundError as exc:
        return {
            "level": "valence",
            "status": "FAIL",
            "reason": "tpas_subset_missing",
            "detail": str(exc),
        }


def _overall(
    path: dict,
    fam: dict,
    schema: dict,
    morph: dict,
    val: dict,
    *,
    incomplete: bool,
) -> str:
    statuses = [path.get("status"), fam.get("status"), schema.get("status"), morph.get("status"), val.get("status")]
    if any(s == "FAIL" for s in statuses):
        return "FAIL"
    if incomplete:
        return "PARTIAL"
    if all(s == "PASS" for s in statuses):
        return "PASS_MACHINE"
    if path.get("status") == "UNKNOWN" and all(
        s in {"PASS", "UNKNOWN"} for s in statuses
    ) and fam.get("status") == "PASS" and schema.get("status") == "PASS" and morph.get(
        "status"
    ) == "PASS" and val.get("status") == "PASS":
        return "PASS_LINGUISTIC"
    return "PARTIAL"


def verify_trace(
    words: list[str],
    symbols: list[str] | None = None,
    family: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    symbols:
      - lista esplicita = percorso fisico ricevuto (mai sostituito).
      - None = nessuna prova di percorso; formal_path = UNKNOWN.
    family:
      - dict esplicito con symbols/lexica/lock; default FS senza mutarlo.
    """
    fam_spec = resolve_family(family)
    con = connect()
    try:
        if symbols is None:
            path = {
                "level": "formal_path",
                "status": "UNKNOWN",
                "reason": "no_physical_path_provided",
                "got": None,
                "note": "verifica linguistica senza percorso fisico",
            }
            fam = verify_family_membership(words, None, fam_spec)
        else:
            path = verify_path_symbols(list(symbols), fam_spec["symbols"])
            fam = verify_family_membership(words, list(symbols), fam_spec)

        if len(words) < 4:
            overall = _overall(
                path,
                fam,
                {"status": "UNKNOWN"},
                {"status": "UNKNOWN"},
                {"status": "UNKNOWN"},
                incomplete=True,
            )
            # percorso esplicitamente errato su traccia parziale = FAIL, non PARTIAL
            if path.get("status") == "FAIL" or fam.get("status") == "FAIL":
                overall = "FAIL"
            return {
                "words": words,
                "symbols_received": symbols,
                "formal_path": path,
                "family": fam,
                "schema_lock": {"level": "schema_lock", "status": "UNKNOWN", "reason": "incomplete"},
                "morphosyntax": {"level": "morphosyntax", "status": "UNKNOWN"},
                "valence": {"level": "valence", "status": "UNKNOWN"},
                "semantic_editorial": {"level": "semantic_editorial", "status": "UNKNOWN"},
                "overall_machine": overall,
                "CERTIFIED_BOOK": False,
            }

        schema = verify_schema(words, symbols, con, fam_spec)
        morph = verify_morphosyntax(words, schema.get("details") or [])
        val = verify_valence(words)
        sem = {
            "level": "semantic_editorial",
            "status": "UNKNOWN",
            "note": "audit umano/AI-assisted ammesso come sperimentale; non override formale",
        }
        overall = _overall(path, fam, schema, morph, val, incomplete=False)
        return {
            "words": words,
            "surface": " ".join(words),
            "symbols_received": symbols,
            "formal_path": path,
            "family": fam,
            "schema_lock": schema,
            "morphosyntax": morph,
            "valence": val,
            "semantic_editorial": sem,
            "overall_machine": overall,
            "CERTIFIED_BOOK": False,
        }
    finally:
        con.close()
