"""Verifica multilivello di una traccia (non promuove POS a certificazione)."""
from __future__ import annotations

from typing import Any

from symbolic import family_spec as FS
from symbolic.morph_lock import lock_word, connect
from symbolic.valence_rules import check_od_frame
from symbolic.verify_morpho import verify_morphosyntax


def resolve_family(family: dict[str, Any] | None) -> dict[str, Any]:
    """Famiglia esplicita o default FS; non muta FS. Nessun merge silenzioso di schema alieno."""
    if family is None:
        return {
            "family_id": FS.FAMILY_ID,
            "symbols": list(FS.SYMBOLS),
            "lexica": {k: list(v) for k, v in FS.LEXICA.items()},
            "lock": {k: dict(v) for k, v in FS.LOCK.items()},
            "valence_frame": {"slot": "square", "kind": "OD_FRAME"},
        }
    if family.get("status") in {"UNKNOWN", "BLOCKED"} or family.get("ok") is False:
        return {
            "family_id": family.get("family_id"),
            "symbols": [],
            "lexica": {},
            "lock": {},
            "valence_frame": None,
            "blocked": True,
            "status": family.get("status") or "BLOCKED",
        }
    symbols = list(family.get("symbols") or FS.SYMBOLS)
    lexica = family.get("lexica") or {}
    lock = family.get("lock") or {}
    # se lock vuoto e family_id diverso da S00 → BLOCKED, non FS.LOCK
    if not lock and family.get("family_id") not in {None, FS.FAMILY_ID}:
        return {
            "family_id": family.get("family_id"),
            "symbols": symbols,
            "lexica": {},
            "lock": {},
            "blocked": True,
            "status": "BLOCKED",
            "reason": "incomplete_family_no_lock",
        }
    if not lock:
        lock = FS.LOCK
    return {
        "family_id": family.get("family_id") or FS.FAMILY_ID,
        "symbols": symbols,
        "lexica": {k: list(lexica.get(k) or []) for k in symbols},
        "lock": {k: dict(lock.get(k) or {}) for k in symbols},
        "valence_frame": family.get("valence_frame"),
        "role_specs": family.get("role_specs"),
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


def verify_valence(
    words: list[str],
    schema_details: list[dict] | None = None,
    *,
    family: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Valenza sul frame dichiarato dalla famiglia (non sempre words[0])."""
    if not words:
        return {"level": "valence", "status": "FAIL", "reason": "empty_trace"}
    fam = family or {}
    frame = fam.get("valence_frame") or {"slot_index": 0, "kind": "OD_FRAME"}
    # slot per simbolo o indice
    slot_sym = frame.get("slot")
    symbols = list(fam.get("symbols") or [])
    idx = 0
    if slot_sym and slot_sym in symbols:
        idx = symbols.index(slot_sym)
    elif isinstance(frame.get("slot_index"), int):
        idx = int(frame["slot_index"])
    if idx < 0 or idx >= len(words):
        return {
            "level": "valence",
            "status": "UNKNOWN",
            "reason": "valence_slot_out_of_range",
            "slot": slot_sym,
        }
    readings = None
    if schema_details and idx < len(schema_details) and schema_details[idx].get("readings"):
        readings = schema_details[idx].get("readings")
    kind = frame.get("kind") or "OD_FRAME"
    if kind == "FUTURE_OD_HEURISTIC":
        from symbolic.valence_rules_s02 import check_future_od_frame

        r = dict(check_future_od_frame(words[idx], readings=readings))
        r["perimeter"] = "S02_future_od"
    else:
        r = dict(check_od_frame(words[idx], readings=readings))
        r["perimeter"] = "S01_od_frame_rules"
    r["valence_slot"] = slot_sym or idx
    r["valence_surface"] = words[idx]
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
    if fam_spec.get("blocked"):
        return {
            "words": words,
            "symbols_received": symbols,
            "overall_machine": "UNKNOWN",
            "PASS_FORMAL": False,
            "PASS_SCHEMA": False,
            "formal_path": {"status": "UNKNOWN", "reason": "family_blocked"},
            "family": {"status": "BLOCKED", "reason": fam_spec.get("reason") or fam_spec.get("status")},
            "schema_lock": {"status": "UNKNOWN"},
            "morphosyntax": {"status": "UNKNOWN"},
            "valence": {"status": "UNKNOWN"},
            "CERTIFIED_BOOK": False,
            "compatibility_note": "famiglia sconosciuta/incompleta = UNKNOWN/BLOCKED, non PASS S00",
        }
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
        # role_specs dalla famiglia (evita ROLE_SPECS S00 su altre famiglie)
        rspecs = fam_spec.get("role_specs")
        if not rspecs:
            rspecs = {
                s: (fam_spec["lock"].get(s) or {}).get("role_spec")
                for s in fam_spec["symbols"]
                if (fam_spec["lock"].get(s) or {}).get("role_spec")
            } or None
        morph = verify_morphosyntax(
            words,
            schema.get("details") or [],
            expected_roles=list(fam_spec["symbols"]),
            role_specs=rspecs,
        )
        val = verify_valence(words, schema.get("details") or [], family=fam_spec)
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
