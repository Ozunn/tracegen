"""Controlli morfosinattici su evidenze schema (tratti reali)."""
from __future__ import annotations

from typing import Any

from symbolic import family_spec as FS
from symbolic.morph_tags import ROLE_SPECS, reading_matches_spec

ALLOWED_ROLES = set(FS.SYMBOLS)


def evidence_ok(
    d: dict,
    word: str,
    expected_role: str | None,
    *,
    role_specs: dict[str, dict] | None = None,
) -> tuple[bool, str | None]:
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
    for m in matched:
        if not isinstance(m, dict):
            return False, "matched_entry_invalid"
        if m.get("form") not in (None, word) and m.get("form") != word:
            return False, "matched_form_mismatch_word"
    for r in readings:
        if isinstance(r, dict) and r.get("form") not in (None, word) and r.get("form") != word:
            return False, "reading_form_mismatch_word"
    specs = role_specs or {}
    spec = specs.get(expected_role or role or "") or ROLE_SPECS.get(expected_role or role or "")
    # se famiglia disabilita global e manca spec locale → non usare ROLE_SPECS S00
    if role_specs is not None and (expected_role or role) not in role_specs:
        # usa solo matched lock status
        spec = None
    ok_match = False
    for m in matched:
        tag = m.get("tag")
        if not tag:
            return False, "matched_lacks_morph_traits"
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
    role_specs: dict[str, dict] | None = None,
) -> dict[str, Any]:
    if len(words) != 4:
        return {"level": "morphosyntax", "status": "FAIL", "reason": "need_4_words"}
    if not details_schema:
        return {"level": "morphosyntax", "status": "UNKNOWN", "reason": "no_schema_evidence"}
    if len(details_schema) != len(words):
        return {
            "level": "morphosyntax",
            "status": "UNKNOWN",
            "reason": "evidence_count_mismatch",
        }
    roles = expected_roles or list(FS.SYMBOLS)
    gaps = []
    hard_fail = False
    for i, (w, d) in enumerate(zip(words, details_schema)):
        exp = roles[i] if i < len(roles) else None
        ok, reason = evidence_ok(d, w, exp, role_specs=role_specs)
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
        }
    if gaps:
        return {
            "level": "morphosyntax",
            "status": "UNKNOWN",
            "reason": "incomplete_or_untrusted_evidence",
            "gaps": gaps,
        }
    return {
        "level": "morphosyntax",
        "status": "PASS",
        "dependent_on": "schema_lock",
        "note": "evidenze strutturate; non prova semantica editoriale",
    }
