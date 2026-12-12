"""Deriva porte da UniMorph / T-PAS senza inventare (solo fatti nei bundle)."""
from __future__ import annotations

from typing import Any, Callable


_UM_MAP = {
    "MASC": ("morphology.gender", "Masc"),
    "FEM": ("morphology.gender", "Fem"),
    "NEUT": ("morphology.gender", "Neut"),
    "SG": ("morphology.number", "Sing"),
    "PL": ("morphology.number", "Plur"),
    "1": ("morphology.person", 1),
    "2": ("morphology.person", 2),
    "3": ("morphology.person", 3),
    "IND": ("morphology.mood", "Ind"),
    "IMP": ("morphology.mood", "Imp"),
    "SBJV": ("morphology.mood", "Sub"),
    "COND": ("morphology.mood", "Cnd"),
    "PRS": ("morphology.tense", "Pres"),
    "PST": ("morphology.tense", "Past"),
    "FUT": ("morphology.tense", "Fut"),
    "IPFV": ("morphology.aspect", "Imp"),
    "PFV": ("morphology.aspect", "Perf"),
    "PASS": ("morphology.voice", "Pass"),
    "ACT": ("morphology.voice", "Act"),
    "INF": ("morphology.verb_form", "Inf"),
    "NFIN": ("morphology.verb_form", "Inf"),
    "V.PTCP": ("morphology.verb_form", "Part"),
    "V.CVB": ("morphology.verb_form", "Ger"),
    "N": ("morphology.upos", "NOUN"),
    "V": ("morphology.upos", "VERB"),
    "ADJ": ("morphology.upos", "ADJ"),
    "ADV": ("morphology.upos", "ADV"),
}


def apply_unimorph(
    feats_list: list[str],
    set_door: Callable[..., None],
) -> None:
    """Propaga tratti UniMorph su porte morphology ancora vuote."""
    if not feats_list:
        return
    for bundle in feats_list:
        toks = str(bundle).replace(";", ";").split(";")
        for tok in toks:
            t = tok.strip().upper()
            if not t:
                continue
            # V.PTCP resta intero; altrimenti pezzi
            mapped = _UM_MAP.get(t)
            if mapped is None and t.startswith("V."):
                mapped = _UM_MAP.get(t)
            if mapped is None:
                continue
            fid, val = mapped
            set_door(fid, val, "unimorph_ita", f"UniMorph:{bundle}")


def apply_tpas_derived(
    patterns: list[dict[str, Any]],
    set_door: Callable[..., None],
) -> None:
    """Da pattern T-PAS: transitività, requisiti S/O, min/max valenza."""
    if not patterns:
        return
    has_obj = any(not bool(p.get("no_object")) for p in patterns)
    only_intrans = all(bool(p.get("no_object")) for p in patterns)
    if only_intrans:
        trans = "intransitive"
    elif has_obj and any(bool(p.get("no_object")) for p in patterns):
        trans = "alternating"
    else:
        trans = "transitive"
    set_door(
        "syntax.transitivity",
        trans,
        "tpas_sketch",
        "derivato_da_no_object",
    )
    set_door(
        "syntax.subject_requirement",
        True,
        "tpas_sketch",
        "pattern_assume_soggetto",
    )
    set_door(
        "syntax.object_requirement",
        has_obj and not only_intrans,
        "tpas_sketch",
        "da_pattern_oggetto",
    )
    # valenza grezza: soggetto + oggetto opzionale → 1..2 tipico
    vmax = 2 if has_obj else 1
    set_door(
        "syntax.valency_min_max",
        [1, vmax],
        "tpas_sketch",
        "stima_da_pattern",
    )
    # vincoli selettivi dalle stringhe pattern (Animate, Food, …)
    tags: list[str] = []
    for p in patterns:
        s = str(p.get("pattern_string") or "")
        for chunk in s.replace("]", "[").split("["):
            c = chunk.strip()
            if not c or " " in c or "|" in c:
                continue
            if c and c[0].isupper() and c not in tags:
                tags.append(c)
        for key in ("subject_semtypes", "object_semtypes"):
            for st in p.get(key) or []:
                if st and st not in tags:
                    tags.append(str(st))
    if tags:
        set_door(
            "semantics.selectional_constraints",
            tags[:24],
            "tpas_sketch",
            "tipi_semantici_pattern",
        )
        set_door(
            "semantics.argument_role_types",
            tags[:24],
            "tpas_sketch",
            "tipi_T-PAS_come_ruoli_proxy",
        )
    # Preposizioni / infinitive nei pattern_string (fatti testuali, non inventati)
    preps: list[str] = []
    has_inf = False
    for p in patterns:
        s = str(p.get("pattern_string") or "")
        low = s.casefold()
        if "inf" in low or "infinit" in low:
            has_inf = True
        for prep in (
            " di ",
            " a ",
            " da ",
            " in ",
            " su ",
            " per ",
            " con ",
            " tra ",
            " fra ",
        ):
            if prep in f" {low} ":
                tok = prep.strip()
                if tok not in preps:
                    preps.append(tok)
        # pattern tipo [Human] V [di Verb]
        for marker in ("comp-di", "comp-a", "comp-da", "inf-di", "inf-a"):
            if marker in low and marker.split("-")[-1] not in preps:
                preps.append(marker.split("-")[-1])
    if preps:
        set_door(
            "syntax.preposition_government",
            preps,
            "tpas_sketch",
            "prep_attestate_nei_pattern",
        )
    if has_inf:
        set_door(
            "syntax.infinitive_complement",
            True,
            "tpas_sketch",
            "pattern_menziona_infinito",
        )
    else:
        set_door(
            "syntax.infinitive_complement",
            False,
            "tpas_sketch",
            "nessun_pattern_T-PAS_con_infinito",
        )
