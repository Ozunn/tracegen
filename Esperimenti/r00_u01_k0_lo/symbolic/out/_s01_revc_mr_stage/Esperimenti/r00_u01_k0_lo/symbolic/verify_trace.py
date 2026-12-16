"""Verifica multilivello di una traccia (non promuove POS a certificazione)."""
from __future__ import annotations

from typing import Any

from symbolic import family_spec as FS
from symbolic.morph_lock import lock_word, connect
from symbolic.morph_tags import ROLE_SPECS, reading_matches_spec
from symbolic.valence_rules import check_od_frame

ALLOWED_ROLES = set(FS.SYMBOLS)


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
    return {
        "level": "formal_path",
        "status": "PASS" if ok else "FAIL",
        "complete": symbols_chosen == exp,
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
        hit = w in set(fam["lexica"].get(sym) or [])
        details.append(
            {"word": w, "symbol": sym, "in_family_slot": hit, "status": "PASS" if hit else "FAIL"}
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
    fam = resolve_family(family)
    if len(words) != 4:
        return {"level": "schema_lock", "status": "FAIL", "reason": "need_4_words"}
    roles = list(fam["symbols"])
    details = []
    statuses = []
    for sym, w in zip(roles, words):
        r = lock_word(w, fam["lock"][sym], con, symbol=sym)
        r = dict(r)
        r["form"] = w
        r["word"] = w
        r["symbol_role"] = sym
        if r["status"] == "PASS":
            r["failure_kind"] = None
        elif r["status"] == "UNKNOWN":
            r["failure_kind"] = r.get("failure_kind") or "unknown_form"
        else:
            r["failure_kind"] = r.get("failure_kind") or "schema_role_mismatch"
        details.append(r)
        statuses.append(r["status"])
    if any(s == "FAIL" for s in statuses):
        st = "FAIL"
    elif any(s == "UNKNOWN" for s in statuses):
        st = "UNKNOWN"
    else:
        st = "PASS"
    return {
        "level": "schema_lock",
        "status": st,
        "details": details,
        "note": (
            "lucchetto Morph-it su schema famiglia (strutturato); "
            "UNKNOWN=forma assente; FAIL=letture presenti ma ruolo incompatibile; "
            "violazione di schema != errore grammaticale indipendente"
        ),
    }


def _evidence_ok(d: dict, word: str, expected_role: str | None) -> tuple[bool, str | None]:
    form = d.get("form") or d.get("word")
    if form != word:
        return False, "evidence_word_misaligned"
    role = d.get("symbol_role")
    if not role:
        return False, "missing_symbol_role"
    if role not in ALLOWED_ROLES:
        return False, "symbol_role_not_in_family"
    if expected_role and role != expected_role:
        return False, "symbol_role_mismatch_expected"
    readings = d.get("readings")
    matched = d.get("matched")
    if not isinstance(readings, list) or len(readings) == 0:
        return False, "readings_empty_or_missing"
    if not isinstance(matched, list) or len(matched) == 0:
        return False, "matched_empty_or_missing"
    # ogni matched deve riferirsi alla forma controllata
    for m in matched:
        if not isinstance(m, dict):
            return False, "matched_entry_invalid"
        if m.get("form") not in (None, word) and m.get("form") != word:
            return False, "matched_form_mismatch_word"
        if m.get("form") is None and m.get("lemma") is None and not m.get("tag"):
            return False, "matched_empty_fields"
    # letture grezze: se dichiarano form, deve coincidere
    for r in readings:
        if isinstance(r, dict) and r.get("form") not in (None, word) and r.get("form") != word:
            return False, "reading_form_mismatch_word"
    spec = ROLE_SPECS.get(expected_role or role or "")
    ok_match = False
    for m in matched:
        tag = m.get("tag")
        if not tag:
            return False, "matched_lacks_morph_traits"
        # lemma di matched deve apparire tra le readings della stessa forma
        lem = m.get("lemma")
        if lem is not None:
            lemmas = {x.get("lemma") for x in readings if isinstance(x, dict)}
            if lem not in lemmas:
                return False, "matched_lemma_not_in_readings"
        if spec and reading_matches_spec(tag, spec):
            ok_match = True
        elif not spec:
            ok_match = True
    if spec and not ok_match:
        return False, "matched_tags_fail_role_spec"
    if d.get("status") != "PASS":
        return False, "schema_evidence_status_not_pass"
    return True, None


def verify_morphosyntax(
    words: list[str],
    details_schema: list[dict],
    *,
    expected_roles: list[str] | None = None,
) -> dict[str, Any]:
    """Non si fida delle sole etichette PASS: richiede ruoli, letture, tratti reali."""
    if len(words) != 4:
        return {"level": "morphosyntax", "status": "FAIL", "reason": "need_4_words"}
    if not details_schema:
        return {
            "level": "morphosyntax",
            "status": "UNKNOWN",
            "reason": "no_schema_evidence",
        }
    if len(details_schema) != len(words):
        return {
            "level": "morphosyntax",
            "status": "UNKNOWN",
            "reason": "evidence_count_mismatch",
            "n_words": len(words),
            "n_evidence": len(details_schema),
        }
    roles = expected_roles or list(FS.SYMBOLS)
    gaps = []
    hard_fail = False
    for i, (w, d) in enumerate(zip(words, details_schema)):
        exp = roles[i] if i < len(roles) else None
        ok, reason = _evidence_ok(d, w, exp)
        if not ok:
            gaps.append({"word": w, "reason": reason, "symbol_role": d.get("symbol_role")})
            if reason in {"schema_evidence_status_not_pass"} or d.get("status") == "FAIL":
                hard_fail = True
            if d.get("status") == "FAIL":
                hard_fail = True
    if gaps and hard_fail:
        return {
            "level": "morphosyntax",
            "status": "FAIL",
            "reason": "aligned_schema_evidence_failed",
            "gaps": gaps,
            "dependent_on": "schema_lock",
            "note": "FAIL ereditato; non grammatica indipendente",
        }
    if gaps:
        return {
            "level": "morphosyntax",
            "status": "UNKNOWN",
            "reason": "incomplete_or_untrusted_evidence",
            "gaps": gaps,
            "note": "etichetta PASS senza tratti/ruoli validi non basta",
        }
    return {
        "level": "morphosyntax",
        "status": "PASS",
        "dependent_on": "schema_lock",
        "note": "evidenze strutturate allineate; non prova semantica editoriale",
    }


def verify_valence(words: list[str], schema_details: list[dict] | None = None) -> dict[str, Any]:
    """Valenza produttiva = regole S01 (non T-PAS LICENSE_UNKNOWN)."""
    if not words:
        return {"level": "valence", "status": "FAIL", "reason": "empty_trace"}
    readings = None
    if schema_details and schema_details[0].get("readings"):
        readings = schema_details[0].get("readings")
    r = dict(check_od_frame(words[0], readings=readings))
    r["perimeter"] = "S01_od_frame_rules"
    r["experimental_tpas_not_used"] = True
    return r


def _merge_status(statuses: list[str]) -> str:
    if any(s == "FAIL" for s in statuses):
        return "FAIL"
    if any(s == "UNKNOWN" for s in statuses):
        return "UNKNOWN"
    if all(s == "PASS" for s in statuses):
        return "PASS"
    return "PARTIAL"


def _overall(path, fam, schema, morph, val, *, incomplete: bool) -> str:
    # Valenza regole S01: FAIL blocca; UNKNOWN non blocca.
    hard = [path.get("status"), fam.get("status"), schema.get("status"), morph.get("status")]
    if any(s == "FAIL" for s in hard) or val.get("status") == "FAIL":
        return "FAIL"
    if incomplete:
        return "PARTIAL"
    if all(s == "PASS" for s in hard):
        return "PASS_MACHINE"
    if path.get("status") == "UNKNOWN" and all(
        s in {"PASS", "UNKNOWN"} for s in hard
    ) and fam.get("status") == "PASS" and schema.get("status") == "PASS" and morph.get(
        "status"
    ) == "PASS":
        return "PASS_LINGUISTIC"
    return "PARTIAL"


def verify_trace(
    words: list[str],
    symbols: list[str] | None = None,
    family: dict[str, Any] | None = None,
) -> dict[str, Any]:
    fam_spec = resolve_family(family)
    con = connect()
    try:
        if symbols is None:
            path = {
                "level": "formal_path",
                "status": "UNKNOWN",
                "reason": "no_physical_path_provided",
                "got": None,
            }
            fam = verify_family_membership(words, None, fam_spec)
        else:
            path = verify_path_symbols(list(symbols), fam_spec["symbols"])
            fam = verify_family_membership(words, list(symbols), fam_spec)

        if len(words) < 4:
            overall = _overall(
                path, fam, {"status": "UNKNOWN"}, {"status": "UNKNOWN"}, {"status": "UNKNOWN"},
                incomplete=True,
            )
            if path.get("status") == "FAIL" or fam.get("status") == "FAIL":
                overall = "FAIL"
            return {
                "words": words,
                "symbols_received": symbols,
                "formal_path": path,
                "family": fam,
                "schema_lock": {"level": "schema_lock", "status": "UNKNOWN", "reason": "incomplete"},
                "morphosyntax": {"level": "morphosyntax", "status": "UNKNOWN"},
                "valence": {"level": "valence", "status": "UNKNOWN", "experimental": True},
                "semantic_editorial": {"level": "semantic_editorial", "status": "UNKNOWN"},
                "overall_machine": overall,
                "CERTIFIED_BOOK": False,
            }

        schema = verify_schema(words, symbols, con, fam_spec)
        morph = verify_morphosyntax(
            words, schema.get("details") or [], expected_roles=list(fam_spec["symbols"])
        )
        val = verify_valence(words, schema.get("details") or [])
        sem = {
            "level": "semantic_editorial",
            "status": "UNKNOWN",
            "note": "scala S0-S3 umana; non override formale",
        }
        overall = _overall(path, fam, schema, morph, val, incomplete=False)
        pass_formal = path.get("status") == "PASS" and fam.get("status") == "PASS"
        pass_schema = schema.get("status") == "PASS" and morph.get("status") == "PASS"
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
            "PASS_FORMAL": pass_formal,
            "PASS_SCHEMA": pass_schema,
            "overall_machine": overall,
            "compatibility_note": (
                "PASS_MACHINE = percorso+famiglia+schema+morfo (+valenza se FAIL assente); "
                "non e' compatibilita' linguistica integrale ne' qualita' editoriale"
            ),
            "CERTIFIED_BOOK": False,
        }
    finally:
        con.close()
