"""Enrich da Flex It + morph-it-ud (fatti lessicali, niente proxy)."""
from __future__ import annotations

from typing import Any, Callable


_UD_FEAT_MAP = {
    "Gender=Masc": ("morphology.gender", "Masc"),
    "Gender=Fem": ("morphology.gender", "Fem"),
    "Number=Sing": ("morphology.number", "Sing"),
    "Number=Plur": ("morphology.number", "Plur"),
    "Person=1": ("morphology.person", 1),
    "Person=2": ("morphology.person", 2),
    "Person=3": ("morphology.person", 3),
    "Mood=Ind": ("morphology.mood", "Ind"),
    "Mood=Imp": ("morphology.mood", "Imp"),
    "Mood=Sub": ("morphology.mood", "Sub"),
    "Mood=Cnd": ("morphology.mood", "Cnd"),
    "Tense=Pres": ("morphology.tense", "Pres"),
    "Tense=Past": ("morphology.tense", "Past"),
    "Tense=Imp": ("morphology.tense", "Past"),
    "Tense=Fut": ("morphology.tense", "Fut"),
    "VerbForm=Inf": ("morphology.verb_form", "Inf"),
    "VerbForm=Fin": ("morphology.verb_form", "Fin"),
    "VerbForm=Part": ("morphology.verb_form", "Part"),
    "VerbForm=Ger": ("morphology.verb_form", "Ger"),
    "Degree=Cmp": ("morphology.degree", "Cmp"),
    "Degree=Abs": ("morphology.degree", "Sup"),
    "PronType=Art": ("morphology.pron_type", "Art"),
    "PronType=Dem": ("morphology.pron_type", "Dem"),
    "PronType=Ind": ("morphology.pron_type", "Ind"),
    "PronType=Prs": ("morphology.pron_type", "Prs"),
    "PronType=Neg": ("morphology.polarity", "Neg"),
    "Definite=Def": ("morphology.definiteness", "Def"),
    "Definite=Ind": ("morphology.definiteness", "Ind"),
    "Poss=Yes": ("morphology.possessive", True),
    "Clitic=Yes": ("morphology.reflexive", False),  # clitic != reflexive; skip below
}


def collect_hits(con: Any, keys: list[str], tables: set[str]) -> dict[str, list]:
    out: dict[str, list] = {
        "flexit": [],
        "morphud": [],
        "ud_aux": [],
        "ud_noun": [],
    }
    if "flexit_form" in tables:
        for k in keys:
            for row in con.execute(
                "SELECT form, lemma, pos, gender, number, ending, inf_class, form_amb "
                "FROM flexit_form WHERE form=? OR lemma=? LIMIT 16",
                (k, k),
            ):
                out["flexit"].append(dict(row))
    if "morphud_form" in tables:
        for k in keys:
            for row in con.execute(
                "SELECT form, lemma, upos, feats FROM morphud_form "
                "WHERE form=? LIMIT 24",
                (k,),
            ):
                out["morphud"].append(dict(row))
    if "ud_verb_aux" in tables:
        for k in keys:
            for row in con.execute(
                "SELECT lemma, aux, count FROM ud_verb_aux WHERE lemma=? "
                "ORDER BY count DESC LIMIT 8",
                (k,),
            ):
                out["ud_aux"].append(dict(row))
    if "ud_noun_frame" in tables:
        for k in keys:
            for row in con.execute(
                "SELECT lemma, frame, count FROM ud_noun_frame WHERE lemma=? "
                "ORDER BY count DESC LIMIT 8",
                (k,),
            ):
                out["ud_noun"].append(dict(row))
    return out


def apply_ud_aux(rows: list[dict[str, Any]], set_door: Callable[..., None]) -> None:
    if not rows:
        return
    # set onesto: singleton o entrambi se entrambi sopra soglia in indice
    auxes = sorted({str(r.get("aux") or "") for r in rows if r.get("aux")})
    detail = {str(r["aux"]): int(r["count"]) for r in rows if r.get("aux")}
    set_door(
        "morphology.auxiliary_selection",
        auxes[0] if len(auxes) == 1 else auxes,
        "ud_isdt_aux",
        f"counts={detail}",
    )


def apply_ud_noun_mods(
    rows: list[dict[str, Any]], set_door: Callable[..., None]
) -> None:
    if not rows:
        return
    frames = [
        f"{r['frame']} (n={r['count']})" for r in rows[:8] if r.get("frame")
    ]
    set_door(
        "syntax.modifier_slots",
        frames,
        "ud_isdt_noun_mods",
        "dipendenze UD su testa NOUN/PROPN",
    )
    deps = sorted(
        {
            part.split(":")[0]
            for r in rows
            for part in str(r.get("frame") or "").split("+")
            if part
        }
    )
    if deps:
        set_door(
            "syntax.dependent_types",
            deps,
            "ud_isdt_noun_mods",
            "tipi dipendenza su nome",
        )


def apply_flexit(rows: list[dict[str, Any]], set_door: Callable[..., None]) -> None:
    if not rows:
        return
    classes = sorted({str(r.get("inf_class") or "") for r in rows if r.get("inf_class")})
    lemmas = sorted({str(r.get("lemma") or "") for r in rows if r.get("lemma")})
    if classes:
        set_door(
            "morphology.inflection_class",
            classes[0] if len(classes) == 1 else classes,
            "flex_it",
            "classe flessiva Flex It (declension)",
        )
    if lemmas:
        set_door(
            "morphology.paradigm_id",
            lemmas[0] if len(lemmas) == 1 else lemmas[:6],
            "flex_it",
            "lemma Flex It come id paradigma nominale/agg",
        )
    # ambiguita' di forma documentata
    amb = [r for r in rows if str(r.get("form_amb") or "") not in ("", "no_amb")]
    if amb:
        set_door(
            "morphology.allomorph_condition",
            "form_ambiguous_flexit",
            "flex_it",
            "Form_amb != no_amb",
        )


def apply_morphud(rows: list[dict[str, Any]], set_door: Callable[..., None]) -> None:
    if not rows:
        return
    upos_set = sorted({str(r.get("upos") or "") for r in rows if r.get("upos")})
    if upos_set:
        set_door(
            "syntax.head_types",
            upos_set,
            "morph_it_ud",
            "UPOS Morph→UD come tipo testa della forma",
        )
    feat_bags: list[set[str]] = []
    for r in rows:
        feats = str(r.get("feats") or "_")
        if feats == "_":
            feat_bags.append(set())
            continue
        bag = {p.strip() for p in feats.split("|") if p.strip()}
        feat_bags.append(bag)
        for key, (fid, val) in _UD_FEAT_MAP.items():
            if key == "Clitic=Yes":
                continue
            if key in bag:
                set_door(fid, val, "morph_it_ud", f"UD:{key}")
    # Invarianza: morph-it-ud collassa Gender/Number se underspecified
    # → assenza di Gender/Number su ADJ/NOUN con altre letture = segnale
    nom_rows = [r for r in rows if str(r.get("upos") or "") in ("ADJ", "NOUN")]
    if nom_rows:
        has_g = any("Gender=" in str(r.get("feats") or "") for r in nom_rows)
        has_n = any("Number=" in str(r.get("feats") or "") for r in nom_rows)
        if (not has_g) or (not has_n):
            set_door(
                "morphology.invariance",
                {
                    "gender_underspecified": not has_g,
                    "number_underspecified": not has_n,
                    "source_rule": "morph_it_ud_collapse",
                },
                "morph_it_ud",
                "FEATS senza Gender/Number dopo collapse UD",
            )
    # vincoli accordo minimi = tratti presenti
    agree: list[str] = []
    for bag in feat_bags:
        for prefix, name in (
            ("Gender=", "Gender"),
            ("Number=", "Number"),
            ("Person=", "Person"),
        ):
            if any(x.startswith(prefix) for x in bag) and name not in agree:
                agree.append(name)
    if agree:
        set_door(
            "morphology.agreement_constraints",
            agree,
            "morph_it_ud",
            "tratti UD su cui la forma marca accordo",
        )
    # Se Gender+Number sono marcati → non invariante (fatto UD)
    if nom_rows:
        has_g = any("Gender=" in str(r.get("feats") or "") for r in nom_rows)
        has_n = any("Number=" in str(r.get("feats") or "") for r in nom_rows)
        if has_g and has_n:
            set_door(
                "morphology.invariance",
                False,
                "morph_it_ud",
                "Gender e Number marcati → non invariante",
            )
    # ADJ senza Degree in UD = grado positivo (convenzione UD IT)
    adj_rows = [r for r in rows if str(r.get("upos") or "") == "ADJ"]
    if adj_rows and not any(
        "Degree=" in str(r.get("feats") or "") for r in adj_rows
    ):
        set_door(
            "morphology.degree",
            "Pos",
            "morph_it_ud",
            "nessun Degree= → positivo (UD IT)",
        )


def apply_underspec_na(doors: list[dict[str, Any]]) -> None:
    """Se invarianza UD dice underspecified → gender/number/agreement N/A."""
    by = {d["field_id"]: d for d in doors}
    inv = by.get("morphology.invariance") or {}
    val = inv.get("value")
    if not isinstance(val, dict):
        return
    if val.get("gender_underspecified"):
        d = by.get("morphology.gender")
        if d and d.get("status") == "UNKNOWN":
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_underspecified_morphud"
    if val.get("number_underspecified"):
        d = by.get("morphology.number")
        if d and d.get("status") == "UNKNOWN":
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_underspecified_morphud"
    if val.get("gender_underspecified") or val.get("number_underspecified"):
        d = by.get("morphology.agreement_constraints")
        if d and d.get("status") == "UNKNOWN":
            d["status"] = "NOT_APPLICABLE"
            d["value"] = None
            d["note"] = "na_underspecified_no_agreement_feats"


def apply_verb_conj_from_lemma(
    lemmas: list[str], set_door: Callable[..., None]
) -> None:
    """Classe coniugazione verbale da desinenza lemma (grammatica IT, non proxy)."""
    classes: list[str] = []
    for lem in lemmas or []:
        s = str(lem).casefold()
        if s.endswith("are"):
            classes.append("I_are")
        elif s.endswith("ere") or s.endswith("arre") or s.endswith("orre"):
            classes.append("II_ere")
        elif s.endswith("ire"):
            classes.append("III_ire")
    classes = sorted(set(classes))
    if not classes:
        return
    set_door(
        "morphology.inflection_class",
        classes[0] if len(classes) == 1 else classes,
        "morph_lemma_conj",
        "coniugazione da desinenza lemma",
    )
