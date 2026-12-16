"""Motori Morph/lista per filtri rastrello (tag, suffissi, oscenita)."""
from __future__ import annotations

import re
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_MORPH = _LAB / "p3c" / "data" / "morphit_048.sqlite"
_TRACE = Path(__file__).resolve().parents[2]
_OBS = _TRACE / "Evergreen" / "LMP" / "data" / "ldnoobw_it.txt"

# Suffissi valutativi IT (vezzeggiativo / dispregiativo / spregiativo)
_EVAL_SUFFIX = re.compile(
    r"(accio|accia|uccio|uccia|uzzo|uzza|astro|astra|onzolo|ucolo|"
    r"attolo|iciattolo|accio|accio)$",
    re.I,
)


def _connect() -> sqlite3.Connection | None:
    if not _MORPH.is_file():
        return None
    return sqlite3.connect(f"file:{_MORPH.as_posix()}?mode=ro", uri=True)


def forms_matching_tag(
    *,
    include_substrings: list[str],
    exclude_substrings: list[str] | None = None,
    limit: int = 25000,
) -> list[str]:
    """Forme distinte il cui tag contiene include e non exclude."""
    con = _connect()
    if con is None or not include_substrings:
        return []
    excl = exclude_substrings or []
    out: list[str] = []
    seen: set[str] = set()
    try:
        # Ampia rete: OR sugli include; filtro exclude in Python
        clauses = " OR ".join(["tag LIKE ?"] * len(include_substrings))
        params = [f"%{s}%" for s in include_substrings] + [max(limit * 4, limit)]
        rows = con.execute(
            f"SELECT DISTINCT form, tag FROM morph WHERE ({clauses}) LIMIT ?",
            params,
        ).fetchall()
    finally:
        con.close()
    for form, tag in rows:
        t = str(tag or "")
        if any(x in t for x in excl):
            continue
        if not any(x in t for x in include_substrings):
            continue
        # Evita impr vs impf: se include impr, scarta impf
        if "impr" in include_substrings and "impf" in t and "impr" not in t:
            continue
        ck = str(form).casefold()
        if ck in seen:
            continue
        seen.add(ck)
        out.append(str(form))
        if len(out) >= limit:
            break
    return out


@lru_cache(maxsize=1)
def load_obscenity_forms() -> tuple[str, ...]:
    if not _OBS.is_file():
        return tuple()
    forms: list[str] = []
    for ln in _OBS.read_text(encoding="utf-8").splitlines():
        w = (ln or "").strip()
        if not w or w.startswith("#") or " " in w:
            # Frasi multi-token: prendi anche token singoli utili
            if w and not w.startswith("#"):
                for tok in re.findall(r"[A-Za-zÀ-öø-ÿ']+", w):
                    if len(tok) >= 3:
                        forms.append(tok)
            continue
        forms.append(w)
    # dedupe casefold
    seen: set[str] = set()
    out: list[str] = []
    for f in forms:
        ck = f.casefold()
        if ck in seen:
            continue
        seen.add(ck)
        out.append(f)
    return tuple(out)


def forms_obscenity(*, limit: int = 5000) -> list[str]:
    return list(load_obscenity_forms()[: max(0, int(limit))])


def forms_evaluative(*, limit: int = 15000) -> list[str]:
    """Vezzeggiativi / dispregiativi: tag dim + suffissi tipici."""
    tagged = forms_matching_tag(
        include_substrings=["dim+", "ADJ:dim", ":dim+"],
        limit=limit,
    )
    con = _connect()
    if con is None:
        return tagged[:limit]
    seen = {x.casefold() for x in tagged}
    out = list(tagged)
    try:
        rows = con.execute(
            "SELECT DISTINCT form FROM morph "
            "WHERE lower(form) GLOB '*accio' OR lower(form) GLOB '*accia' "
            "OR lower(form) GLOB '*uccio' OR lower(form) GLOB '*uccia' "
            "OR lower(form) GLOB '*uzzo' OR lower(form) GLOB '*uzza' "
            "OR lower(form) GLOB '*astro' OR lower(form) GLOB '*astra' "
            "OR lower(form) GLOB '*onzolo' OR lower(form) GLOB '*ucolo' "
            "OR lower(form) GLOB '*attolo' "
            "LIMIT ?",
            (max(limit * 2, limit),),
        ).fetchall()
    finally:
        con.close()
    for (form,) in rows:
        f = str(form or "")
        if not _EVAL_SUFFIX.search(f):
            continue
        ck = f.casefold()
        if ck in seen:
            continue
        seen.add(ck)
        out.append(f)
        if len(out) >= limit:
            break
    return out[:limit]


def _ok_trunc_extension(short: str, longer: str) -> bool:
    """Estensione ammissibile: solo vocali, o +no/+ne (futuro mangeran→mangeranno)."""
    if not longer.startswith(short) or len(longer) <= len(short):
        return False
    ext = longer[len(short) :]
    if not ext or len(ext) > 2:
        return False
    if all(ch in "aeiou" for ch in ext):
        return True
    return ext in {"no", "ne"}


@lru_cache(maxsize=1)
def _truncated_forms_cached() -> tuple[str, ...]:
    """Troncamenti Morph per il libro-oracolo.

    1) VER: forma senza apostrofo/trattino che finisce in consonante
       (Morph-it: mangiar, mangeran, consumeron…).
    2) NOUN/ADJ: stessa cella lemma+tag; +vocale o estensione no|ne/vocali.
       Evita falsi film↔films.
    3) DET/ADV/PRO e ADJ con lemma=forma: sonorante finale + completa
       (+a/e/i/o) presente in Morph (alcun→alcuno, ancor→ancora).
    """
    from collections import defaultdict

    con = _connect()
    if con is None:
        return tuple()
    vow = set("aeiouàèéìòóùy")
    son = set("lrnm")
    by: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    surface: dict[str, str] = {}
    all_forms: set[str] = set()
    closed: list[tuple[str, str, str]] = []
    out: list[str] = []
    seen: set[str] = set()
    try:
        for form, lemma, tag in con.execute("SELECT form, lemma, tag FROM morph"):
            f = str(form or "")
            lem = str(lemma or "").casefold()
            tg = str(tag or "")
            if not f or not lem or not tg:
                continue
            fc = f.casefold()
            if "'" in fc or "-" in fc:
                continue
            all_forms.add(fc)
            surface.setdefault(fc, f)
            if len(fc) >= 4 and fc[-1] not in vow and tg.startswith("VER:"):
                if fc not in seen:
                    seen.add(fc)
                    out.append(f)
                continue
            if tg.startswith("NOUN") or tg.startswith("ADJ:"):
                by[lem][tg].add(fc)
            if fc[-1] in son and len(fc) >= 4 and fc[-1] not in vow:
                if (
                    tg.startswith("DET")
                    or tg.startswith("ADV")
                    or tg.startswith("PRO")
                    or (tg.startswith("ADJ:") and lem == fc)
                ):
                    closed.append((f, fc, tg))
    finally:
        con.close()
    for _lem, tags in by.items():
        for _tg, forms in tags.items():
            ordered = sorted(forms, key=len)
            for i, short in enumerate(ordered):
                if len(short) < 4 or short[-1] in vow or short in seen:
                    continue
                hit = any((short + v) in forms for v in "aeiou")
                if not hit:
                    for longer in ordered[i + 1 :]:
                        if _ok_trunc_extension(short, longer):
                            hit = True
                            break
                if hit:
                    seen.add(short)
                    out.append(surface.get(short) or short)
    for f, fc, _tg in closed:
        if fc in seen:
            continue
        if any((fc + v) in all_forms for v in "aeiou"):
            seen.add(fc)
            out.append(f)
    return tuple(out)


def forms_adj_esco(*, limit: int = 20000) -> list[str]:
    """Aggettivi di relazione in -esco (andreottesco) e gradi (-eschissima…)."""
    con = _connect()
    if con is None:
        return []
    out: list[str] = []
    seen: set[str] = set()
    try:
        rows = con.execute(
            "SELECT DISTINCT form, tag FROM morph "
            "WHERE tag LIKE 'ADJ:%' AND ("
            "lower(form) GLOB '*esco' OR lower(form) GLOB '*eschi' "
            "OR lower(form) GLOB '*esca' OR lower(form) GLOB '*esche' "
            "OR lower(form) GLOB '*eschissim*'"
            ") LIMIT ?",
            (max(limit * 3, limit),),
        ).fetchall()
    finally:
        con.close()
    for form, tag in rows:
        t = str(tag or "")
        if not t.startswith("ADJ:"):
            continue
        f = str(form or "")
        ck = f.casefold()
        if ck in seen:
            continue
        seen.add(ck)
        out.append(f)
        if len(out) >= limit:
            break
    return out


def forms_truncated(*, limit: int = 50000) -> list[str]:
    return list(_truncated_forms_cached()[: max(0, int(limit))])


def forms_for_meta(meta: dict[str, Any]) -> list[str]:
    """Dispatch da campi JSON del filtro."""
    kind = str(meta.get("morph_kind") or "")
    if kind == "obscenity":
        return forms_obscenity()
    if kind == "evaluative":
        return forms_evaluative()
    if kind == "truncated":
        return forms_truncated(limit=int(meta.get("limit") or 50000))
    if kind == "adj_esco":
        return forms_adj_esco(limit=int(meta.get("limit") or 20000))
    inc = list(meta.get("tag_include") or [])
    exc = list(meta.get("tag_exclude") or [])
    if inc:
        return forms_matching_tag(
            include_substrings=inc,
            exclude_substrings=exc,
            limit=int(meta.get("limit") or 25000),
        )
    return []
