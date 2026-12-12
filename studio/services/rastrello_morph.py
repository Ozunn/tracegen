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


@lru_cache(maxsize=1)
def _truncated_forms_cached() -> tuple[str, ...]:
    """Troncamento/apocope Morph: forma senza vocale finale se esiste forma+vocale stesso lemma.

    Esempio: abbondan ↔ abbondano (stesso lemma). Non sono pezzi di parola inventati:
    Morph-it le elenca come varianti tronche (Treccani: troncamento).
    Anglisismi tipo film/sport non matchano (nessun film+a stesso lemma).
    """
    from collections import defaultdict

    con = _connect()
    if con is None:
        return tuple()
    vow = set("aeiouàèéìòóùy")
    lem_forms: dict[str, set[str]] = defaultdict(set)
    cands: list[tuple[str, str, str]] = []
    try:
        for form, lemma in con.execute("SELECT form, lemma FROM morph"):
            f = str(form or "")
            lem = str(lemma or "").casefold()
            if not f or not lem:
                continue
            fc = f.casefold()
            lem_forms[lem].add(fc)
            if len(fc) < 4:
                continue
            if "'" in fc or "-" in fc:
                continue
            if fc[-1] not in vow:
                cands.append((f, lem, fc))
    finally:
        con.close()
    out: list[str] = []
    seen: set[str] = set()
    for orig, lem, fc in cands:
        if fc in seen:
            continue
        forms = lem_forms.get(lem) or set()
        if any((fc + v) in forms for v in "aeiou"):
            seen.add(fc)
            out.append(orig)
    return tuple(out)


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
    inc = list(meta.get("tag_include") or [])
    exc = list(meta.get("tag_exclude") or [])
    if inc:
        return forms_matching_tag(
            include_substrings=inc,
            exclude_substrings=exc,
            limit=int(meta.get("limit") or 25000),
        )
    return []
