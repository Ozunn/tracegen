"""Verifica una frase con morfologia e schede T-PAS.

FORMAL_UNKNOWN e SEMANTIC_UNKNOWN non sono un via libera.
Il senso largo (tipo Anything) non diventa SEMANTIC_PASS.
Il giudizio di valore resta EDITORIAL_REVIEW: non e certificato qui.
"""
from __future__ import annotations

import re
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any

from studio.services import oracle_porte_tpas as Cards
from studio.services.porte_argument_shape import elided
from studio.services.porte_constituent import closed_circumstance
from studio.services.porte_open_center import d_gap, main_negation
from studio.services.porte_verb_reading import lexical_verb, subject_number

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "Evergreen" / "LMP" / "acquired" / "lmp_sources.sqlite"
_ART_SG = {"il", "lo", "la", "l", "un", "una", "uno", "ogni"}
_ART_PL = {"i", "gli", "le"}
_SKIP = {"non", "sempre", "mai", "ancora"}
_UNITS = {"chilometro", "metro", "chilo", "chilogrammo", "litro", "euro", "grammo"}
_CLITICS = (
    "glielo", "gliela", "glieli", "gliele", "melo", "mela", "telo", "tela",
    "selo", "sela", "mene", "tene", "cene", "vene", "gliene",
    "mi", "ti", "ci", "vi", "lo", "la", "li", "le", "ne", "gli",
)
_BREAK = re.compile(r"[.!?]\s+\S")


def clear_cache() -> None:
    _db.cache_clear()
    _morph.cache_clear()
    _flex.cache_clear()
    Cards.clear_cache()


@lru_cache(maxsize=1)
def _db() -> sqlite3.Connection | None:
    if not DB.is_file():
        return None
    return sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)


def _clean(text: str) -> str:
    return str(text).replace("’", "'").replace("'", "'").strip()


def _tokens(text: str) -> list[str]:
    found = []
    for raw in _clean(text).casefold().split():
        tok = raw.strip(".,:;!?")
        if not tok:
            continue
        parts = elided(tok)
        found.extend(parts or [tok])
    return found


@lru_cache(maxsize=4096)
def _morph(form: str) -> tuple[dict[str, str], ...]:
    con = _db()
    if con is None or not form:
        return tuple()
    rows = con.execute(
        "SELECT lemma, upos, feats FROM morphud_form WHERE form=?",
        (form,),
    ).fetchall()
    return tuple({"lemma": r[0], "upos": r[1], "feats": r[2] or ""} for r in rows)


@lru_cache(maxsize=4096)
def _flex(form: str) -> tuple[dict[str, str], ...]:
    con = _db()
    if con is None or not form:
        return tuple()
    rows = con.execute(
        "SELECT lemma, pos, number FROM flexit_form WHERE form=?",
        (form,),
    ).fetchall()
    return tuple({"lemma": r[0], "pos": r[1] or "", "number": r[2] or ""} for r in rows)


def _feat(feats: str, name: str) -> str:
    for part in feats.split("|"):
        if part.startswith(name + "="):
            return part.split("=", 1)[1]
    return ""


def _noun_number(token: str) -> str:
    for row in _flex(token):
        if "NOUN" in row["pos"].upper() and row["number"] in ("sing", "plur"):
            return {"sing": "sg", "plur": "pl"}[row["number"]]
    for row in _morph(token):
        if row["upos"] == "NOUN":
            number = _feat(row["feats"], "Number")
            if number == "Sing":
                return "sg"
            if number == "Plur":
                return "pl"
    if any(row["upos"] == "NOUN" and not _feat(row["feats"], "Number") for row in _morph(token)):
        if not any(row["upos"] == "NOUN" and _feat(row["feats"], "Number") == "Plur" for row in _morph(token)):
            return "sg"
    return ""


def _phrase_number(text: str) -> str:
    tokens = _tokens(text)
    if not tokens:
        return ""
    article = ""
    if tokens[0] in _ART_SG:
        article = "sg"
    elif tokens[0] in _ART_PL:
        article = "pl"
    if article:
        for token in tokens[1:]:
            head = _noun_number(token)
            if head:
                return head if head == article else ""
        return ""
    for token in tokens:
        head = _noun_number(token)
        if head:
            return head
    return ""


def _infinitive(text: str) -> bool:
    for token in _tokens(text):
        for row in _morph(token):
            if row["upos"] == "VERB" and _feat(row["feats"], "VerbForm") == "Inf":
                return True
    return False


def _verb(text: str, mood: str, number_hint: str = "") -> dict[str, str] | None:
    for token in _tokens(text):
        if token in _SKIP:
            continue
        readings = [row for row in _morph(token) if row["upos"] == "VERB"]
        surface = token
        if not readings:
            for clitic in _CLITICS:
                if token.endswith(clitic) and len(token) - len(clitic) >= 4:
                    stem = token[: -len(clitic)]
                    readings = [row for row in _morph(stem) if row["upos"] == "VERB"]
                    if readings:
                        surface = stem
                        break
        if mood == "Imp":
            readings = [row for row in readings if _feat(row["feats"], "Mood") == "Imp"]
        elif mood == "Fin":
            readings = [
                row for row in readings
                if _feat(row["feats"], "Mood") == "Ind" and _feat(row["feats"], "VerbForm") == "Fin"
            ]
        if readings:
            if number_hint:
                matched = [
                    row for row in readings
                    if {"Sing": "sg", "Plur": "pl"}.get(_feat(row["feats"], "Number"), "") == number_hint
                ]
                if matched:
                    readings = matched
            lemmas = {row["lemma"] for row in readings}
            if len(lemmas) > 1:
                return {
                    "token": surface, "lemma": "", "number": "", "person": "",
                    "mood": "", "form": "", "ambiguous": "1",
                }
            row = readings[0]
            number = _feat(row["feats"], "Number")
            return {
                "token": surface,
                "lemma": row["lemma"],
                "number": {"Sing": "sg", "Plur": "pl"}.get(number, ""),
                "person": _feat(row["feats"], "Person"),
                "mood": _feat(row["feats"], "Mood"),
                "form": _feat(row["feats"], "VerbForm"),
            }
    return None


def _imperative_only(text: str) -> bool:
    for token in _tokens(text):
        if token in _SKIP:
            continue
        readings = [row for row in _morph(token) if row["upos"] == "VERB"]
        if not readings:
            continue
        return not any(_feat(row["feats"], "Mood") == "Ind" for row in readings)
    return False


def _head_lemma(text: str) -> str:
    for token in reversed(_tokens(text)):
        for row in _flex(token):
            if "NOUN" in row["pos"].upper():
                return row["lemma"]
    return ""


def _slot_fits(slot: dict[str, Any], text: str) -> bool:
    from studio.services.porte_argument_shape import slot_fits
    return slot_fits(slot, _tokens(text), _morph, _flex)


def _reflexive(pattern: str, lemma: str) -> bool:
    stem = lemma[:-1] if lemma.endswith("e") else lemma
    return f"{stem}si" in pattern


def _government(lemma: str, complement: str, surface: str) -> dict[str, Any]:
    from studio.services.porte_argument_shape import government
    return government(Cards.verb_card(lemma), _tokens(complement), surface, lemma, _morph, _flex, _reflexive)


def _semantic(complement: str, types: list[str]) -> str:
    if _infinitive(complement):
        return "SEMANTIC_UNKNOWN"
    specific = [name for name in types if name and name not in {"Anything"}]
    if not specific:
        return "SEMANTIC_UNKNOWN"
    head = ""
    known: set[str] | None = None
    for token in reversed(_tokens(complement)):
        known = Cards.word_types(token)
        if known is not None:
            head = token
            break
    if not head or known is None:
        return "SEMANTIC_UNKNOWN"
    if known.intersection(specific):
        return "SEMANTIC_PASS"
    if known.isdisjoint(specific):
        return "SEMANTIC_FAIL"
    return "SEMANTIC_UNKNOWN"


def judge(square: str, triangle: str, circle: str, structure: str) -> dict[str, Any]:
    reasons: list[str] = []
    unknown: list[str] = []
    cards = {"patterns": 0, "lemma": "", "morph": False}
    structure = str(structure or "")
    from studio.services.porte_traits import judge_special
    special = judge_special(structure, square, triangle, circle, _tokens, _morph, _flex)
    if special is not None:
        return special
    if structure in ("N", "P", "I"):
        subject_n = subject_number(
            square, _tokens, _morph, _feat, _phrase_number, _ART_SG, _ART_PL, _SKIP,
        )
        verb = lexical_verb(triangle, _verb(triangle, "Fin", subject_n), _tokens, _morph, _feat)
    elif structure in ("T", "L"):
        verb = _verb(circle, "Fin")
        subject_n = _phrase_number(triangle)
        if not str(square).rstrip().endswith(",") or not closed_circumstance(_tokens(square), _morph):
            reasons.append("circostanza")
    elif structure == "D":
        verb = _verb(triangle, "Imp")
        subject_n = ""
        if not str(square).rstrip().endswith(",") or not closed_circumstance(_tokens(square), _morph):
            reasons.append("circostanza")
        gap = d_gap(verb, triangle)
        if gap: reasons.append(gap)
    elif structure == "Q":
        verb = _verb(triangle, "Inf")
        subject_n = ""
        if not _tokens(square) or _tokens(square)[0] != "quanto":
            reasons.append("domanda")
        if verb is None or verb["form"] != "Inf":
            reasons.append("infinito")
        if not str(circle).rstrip().endswith("?"):
            reasons.append("chiusura")
    else:
        verb = None
        subject_n = ""
        reasons.append("struttura")
    if structure == "P" and not main_negation(_tokens(triangle)):
        reasons.append("negazione")
    if _BREAK.search(square) or _BREAK.search(triangle) or _BREAK.search(circle):
        reasons.append("frase")
    if verb is not None and not verb.get("lemma"):
        unknown.append("accezione")
        verb = None
    elif verb is None and structure in ("N", "P", "I", "T", "L"):
        if _imperative_only(triangle if structure in ("N", "P", "I") else circle):
            reasons.append("indicativo")
        elif structure in ("N", "P", "I"):
            from studio.services.porte_traits import function_only
            if function_only(_tokens(triangle)):
                reasons.append("predicato")
            else:
                unknown.append("verbo")
        else:
            unknown.append("verbo")
    elif verb is not None and structure in ("N", "P", "I", "T", "L", "D", "Q"):
        cards["lemma"] = verb["lemma"]
        cards["morph"] = True
        if structure in ("N", "P", "I"):
            from studio.services.porte_traits import note_nominal
            note_nominal(reasons, unknown, square, triangle, circle, verb, _tokens, _morph, _flex)
        if structure in ("N", "P", "I", "T", "L") and verb["number"] and subject_n and verb["number"] != subject_n:
            reasons.append("accordo")
        elif structure in ("N", "P", "I", "T", "L") and verb["number"] and not subject_n:
            unknown.append("accordo")
        complement = circle
        if structure in ("T", "L"):
            rest = [tok for tok in _tokens(circle) if tok != verb["token"] and tok not in _SKIP]
            complement = " ".join(rest)
        governed = _government(verb["lemma"], complement, verb["token"])
        cards["patterns"] = int(governed["patterns"])
        if governed["state"] == "UNKNOWN":
            unknown.append("scheda_o_reggenza")
        elif not _tokens(complement) and governed["state"] != "PASS":
            reasons.append("incompleto" if governed["state"] == "CLAUSE" else "oggetto")
        elif governed["state"] in {"PREP", "FAIL"}:
            reasons.append("reggenza")
        elif governed["state"] == "CLAUSE":
            reasons.append("incompleto")
        elif governed["state"] == "NONE":
            reasons.append("reggenza")
        semantic = _semantic(circle, list(governed["types"]))
        from studio.services.porte_traits import adjust_semantic
        semantic = adjust_semantic(semantic, verb["lemma"], square, circle, list(governed.get("subject_types") or []), _tokens)
    else:
        semantic = "SEMANTIC_UNKNOWN"
    if "semantic" not in locals():
        semantic = "SEMANTIC_UNKNOWN"
    if reasons:
        formal = "FORMAL_FAIL"
    elif unknown:
        formal = "FORMAL_UNKNOWN"
    else:
        formal = "FORMAL_PASS"
    editorial = ["EDITORIAL_REVIEW"]
    if structure == "D" and "sempre" in _tokens(triangle) and _tokens(circle)[:1] == ["qualsiasi"]:
        editorial.append("assoluto")
    if _head_lemma(circle) in _UNITS:
        editorial.append("unita_di_misura")
        if semantic == "SEMANTIC_PASS":
            semantic = "SEMANTIC_UNKNOWN"
    result = {
        "formal": formal,
        "formal_reasons": reasons,
        "unknown_reasons": unknown,
        "semantic": "SEMANTIC_TYPED_PASS" if semantic == "SEMANTIC_PASS" else semantic,
        "semantic_reason": "" if semantic == "SEMANTIC_PASS" else ("HEAD_UNTYPED" if semantic == "SEMANTIC_UNKNOWN" else "FRAME_MISMATCH"),
        "typed": semantic == "SEMANTIC_PASS",
        "editorial": editorial,
        "mood": "" if verb is None else verb["mood"],
        "tpas_patterns": cards["patterns"],
        "lemma": cards["lemma"],
        "morph_used": cards["morph"],
        "printable": False,
        "semantic_scope": "testa_del_complemento",
        "government": (locals().get("governed") or {}).get("state", ""),
    }
    from studio.services.porte_contract import finish_contract
    return finish_contract(result, structure, square, triangle, circle)


def audit_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    ids: set[str] = set()
    coords: set[tuple[str, str, int]] = set()
    dup_id = []
    dup_coord = []
    bad_end = []
    for row in rows:
        ident = str(row.get("id") or "")
        if ident in ids:
            dup_id.append(ident)
        ids.add(ident)
        coord = (str(row.get("letter") or ""), str(row.get("role") or ""), int(row.get("number") or 0))
        if coord in coords:
            dup_coord.append(ident)
        coords.add(coord)
        text = str(row.get("text") or "").rstrip()
        if not text or text[-1] not in ".,:;!?":
            bad_end.append(ident)
    letters = {str(row.get("letter") or "") for row in rows}
    empty = []
    for letter in letters:
        for role in ("SQUARE", "TRIANGLE", "CIRCLE"):
            if not any(row.get("letter") == letter and row.get("role") == role for row in rows):
                empty.append(f"{letter}:{role}")
    return {
        "ok": not dup_id and not dup_coord and not bad_end and not empty,
        "duplicate_ids": dup_id,
        "duplicate_coordinates": dup_coord,
        "bad_punctuation": bad_end,
        "empty_domains": empty,
    }
