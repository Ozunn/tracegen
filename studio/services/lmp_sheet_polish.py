"""Riduce UNKNOWN spurii: anagrafe letterale, N/A per UPOS, DEFERRED espliciti."""
from __future__ import annotations

from typing import Any

# Porte tipiche del verbo: su NOUN/ADJ/ADV/ADP/DET → NOT_APPLICABLE
_VERB_ONLY = frozenset(
    {
        "morphology.person",
        "morphology.verb_form",
        "morphology.mood",
        "morphology.tense",
        "morphology.aspect",
        "morphology.voice",
        "morphology.auxiliary_selection",
        "syntax.argument_slots",
        "syntax.subject_requirement",
        "syntax.object_requirement",
        "syntax.valency_min_max",
        "syntax.transitivity",
        "syntax.infinitive_complement",
        "syntax.control_binding",
        "syntax.raising",
        "syntax.unaccusativity",
        "syntax.clitic_compatibility",
        "semantics.argument_role_types",
        "semantics.selectional_constraints",
        "semantics.predicate_signature",
    }
)

# Porte tipiche del nome/agg: su VERB puro senza participio → N/A
_NOM_ONLY = frozenset(
    {
        "morphology.gender",
        "morphology.definiteness",
        "morphology.degree",
    }
)

# Su nome comune Morph: questi tratti non si applicano (non «mancano»)
_NOUN_NA = frozenset(
    {
        "morphology.pron_type",
        "morphology.definiteness",
        "morphology.possessive",
        "morphology.reflexive",
        "morphology.polarity",
        "morphology.num_type",
        "morphology.contraction_parts",
        "syntax.preposition_government",
    }
)

_ADJ_NA = frozenset(
    {
        "morphology.pron_type",
        "morphology.definiteness",
        "morphology.possessive",
        "morphology.reflexive",
        "morphology.polarity",
        "morphology.num_type",
        "morphology.contraction_parts",
        "syntax.preposition_government",
    }
)

_VERB_EXTRA_NA = frozenset(
    {
        "morphology.pron_type",
        "morphology.definiteness",
        "morphology.possessive",
        "morphology.degree",
        "morphology.num_type",
        "morphology.contraction_parts",
        "morphology.polarity",
    }
)


def fill_identity(
    doors: list[dict[str, Any]],
    *,
    form: str,
    lemmas: list[str],
    readings: list[dict[str, Any]],
    tags: list[str],
) -> None:
    by = {d["field_id"]: d for d in doors}

    def _set(fid: str, value: Any, note: str) -> None:
        d = by.get(fid)
        if not d:
            return
        if d.get("status") in ("OBSERVED", "VALIDATED_SOURCE", "NOT_APPLICABLE"):
            if d.get("value") not in (None, ""):
                return
        d["status"] = "OBSERVED"
        d["value"] = value
        d["note"] = note

    if form:
        _set("identity.form_id", form.casefold(), "literal_form_key")
        _set("identity.surface_nfc", form, "literal")
    _set("identity.language", "it", "project_language")
    _set("identity.tokenization", "atomic_word", "default_atomic")
    if lemmas:
        _set(
            "identity.lexeme_ids",
            lemmas if len(lemmas) > 1 else lemmas[0],
            "morphit_lemma",
        )
        # paradigma Morph: lemma e' id paradigma onesto se porta ancora vuota
        d = by.get("morphology.paradigm_id")
        if d and d.get("status") in ("UNKNOWN", None):
            d["status"] = "OBSERVED"
            d["value"] = lemmas[0] if len(lemmas) == 1 else lemmas
            d["note"] = "morphit_lemma_as_paradigm"
    if readings:
        rids = [r.get("tag") or "" for r in readings]
        _set("identity.reading_ids", rids, "morphit_tags")
    elif tags:
        _set("identity.reading_ids", list(tags), "morphit_tags")


def apply_not_applicable(
    doors: list[dict[str, Any]], upos: Any
) -> None:
    """UNKNOWN spurio → NOT_APPLICABLE se la porta non riguarda quella categoria."""
    if isinstance(upos, list):
        cats = {str(x) for x in upos}
    elif upos:
        cats = {str(upos)}
    else:
        return
    is_verb = bool(cats & {"VERB", "AUX"})
    is_adj = "ADJ" in cats
    is_only_verb = is_verb and not (cats - {"VERB", "AUX"})
    is_aux = "AUX" in cats
    is_nounish = bool(cats & {"NOUN", "PROPN"}) and not is_adj and not is_verb
    _aux_extra = frozenset(
        {
            "morphology.degree",
            "morphology.pron_type",
            "morphology.definiteness",
            "morphology.possessive",
            "morphology.num_type",
            "morphology.polarity",
            "morphology.contraction_parts",
            "morphology.invariance",
            "morphology.auxiliary_selection",
        }
    )
    for d in doors:
        if d.get("status") not in ("UNKNOWN", None):
            continue
        fid = d.get("field_id") or ""
        if not is_verb and fid in _VERB_ONLY:
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = f"na_for_upos:{','.join(sorted(cats))}"
        elif is_only_verb and fid in _NOM_ONLY:
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_for_finite_verb"
        elif is_aux and fid in _aux_extra:
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_for_aux"
        elif is_only_verb and fid == "morphology.invariance":
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_invariance_not_verb"
        elif is_nounish and fid == "morphology.degree":
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_degree_not_noun"
        elif is_nounish and fid in _NOUN_NA:
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_for_common_noun"
        elif is_adj and not is_verb and fid in _ADJ_NA:
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_for_adj"
        elif is_only_verb and fid in _VERB_EXTRA_NA:
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_for_verb"


def mark_deferred(doors: list[dict[str, Any]]) -> None:
    """DOOR_DEFERRED: day-2; ricerca 2026-12-12 senza lessico lemma scaricabile."""
    for d in doors:
        if d.get("door_class") == "DOOR_DEFERRED" and d.get("status") == "UNKNOWN":
            d["status"] = "DEFERRED"
            d["note"] = (
                "deferred_day2_no_lemma_lexicon_exhausted_20261212"
            )


def apply_reflexive_from_lemma(
    doors: list[dict[str, Any]],
    lemmas: list[str],
    tags: list[str],
    upos: Any,
) -> None:
    """Riflessivo: -si / +si → True; verbo senza indizi → False (evidenza Morph negativa)."""
    by = {d["field_id"]: d for d in doors}
    d = by.get("morphology.reflexive")
    if not d or d.get("status") not in ("UNKNOWN", None):
        return
    if any(str(x).casefold().endswith("si") for x in (lemmas or [])):
        d["status"] = "OBSERVED"
        d["value"] = True
        d["note"] = "lemma_ends_si"
        return
    if any("+si" in str(t) for t in (tags or [])):
        d["status"] = "OBSERVED"
        d["value"] = True
        d["note"] = "morph_tag_si"
        return
    cats = {str(x) for x in (upos if isinstance(upos, list) else [upos] if upos else [])}
    if cats & {"VERB", "AUX"}:
        d["status"] = "OBSERVED"
        d["value"] = False
        d["note"] = "no_si_in_morph_tag"
    dc = by.get("syntax.clitic_compatibility")
    if dc and dc.get("status") in ("UNKNOWN", None) and cats & {"VERB", "AUX"}:
        if not any("+" in str(t) and any(
            c in str(t)
            for c in ("+lo", "+la", "+li", "+le", "+mi", "+ti", "+ci", "+vi", "+ne", "+gli")
        ) for t in (tags or [])):
            dc["status"] = "OBSERVED"
            dc["value"] = []
            dc["note"] = "no_clitic_in_morph_tag"


def apply_infinitive_na(doors: list[dict[str, Any]]) -> None:
    """Infinito: person/mood/number/aspect/voice non si applicano (non sono buchi)."""
    by = {d["field_id"]: d for d in doors}
    vf = by.get("morphology.verb_form") or {}
    if vf.get("value") != "Inf" and vf.get("value") != ["Inf"]:
        return
    for fid in (
        "morphology.person",
        "morphology.mood",
        "morphology.number",
        "morphology.aspect",
        "morphology.voice",
        "morphology.agreement_constraints",
    ):
        d = by.get(fid)
        if d and d.get("status") in ("UNKNOWN", None):
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_for_infinitive"


def apply_invariance_from_readings(
    doors: list[dict[str, Any]], readings: list[dict[str, Any]]
) -> None:
    """Se la stessa forma ha generi/numeri confliggenti nei tag Morph → invarianza OBSERVED."""
    genders: set[str] = set()
    numbers: set[str] = set()
    for r in readings or []:
        tr = r.get("traits") or {}
        g = tr.get("morphology.gender")
        n = tr.get("morphology.number")
        if g:
            genders.add(str(g))
        if n:
            numbers.add(str(n))
    by = {d["field_id"]: d for d in doors}
    d = by.get("morphology.invariance")
    if not d or d.get("status") not in ("UNKNOWN", None):
        return
    if len(genders) > 1 or len(numbers) > 1:
        d["status"] = "OBSERVED"
        d["value"] = {
            "gender_underspecified": len(genders) > 1,
            "number_underspecified": len(numbers) > 1,
        }
        d["note"] = "morph_conflicting_readings"


def polish_doors(
    doors: list[dict[str, Any]],
    *,
    form: str,
    lemmas: list[str],
    readings: list[dict[str, Any]],
    tags: list[str],
    upos: Any,
) -> list[dict[str, Any]]:
    fill_identity(doors, form=form, lemmas=lemmas, readings=readings, tags=tags)
    apply_not_applicable(doors, upos)
    apply_infinitive_na(doors)
    apply_reflexive_from_lemma(doors, lemmas, tags, upos)
    apply_invariance_from_readings(doors, readings)
    mark_deferred(doors)
    return doors


def recount(doors: list[dict[str, Any]]) -> dict[str, int]:
    known = {"OBSERVED", "VALIDATED_SOURCE", "NOT_APPLICABLE", "DEFERRED"}
    observed_n = sum(1 for d in doors if d.get("status") in ("OBSERVED", "VALIDATED_SOURCE"))
    na_n = sum(1 for d in doors if d.get("status") == "NOT_APPLICABLE")
    def_n = sum(1 for d in doors if d.get("status") == "DEFERRED")
    unk_n = sum(1 for d in doors if d.get("status") == "UNKNOWN")
    return {
        "observed_n": observed_n,
        "unknown_n": unk_n,
        "not_applicable_n": na_n,
        "deferred_n": def_n,
        "doors_n": len(doors),
        "resolved_n": sum(1 for d in doors if d.get("status") in known),
    }
