"""Blacklist-only: categorie, seed rumore, conflitti downstream."""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

from studio.services.project_store import load_project, save_project

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_MORPH = _LAB / "p3c" / "data" / "morphit_048.sqlite"

_IT_ALPHA = re.compile(r"^[A-Za-zÀàÈèÉéÌìÍíÎîÒòÓóÙùÚú'\-]+$")
_ENGISH = re.compile(r"(tion|ness|ment|ing|ous|ical)$", re.I)
_EMOTICON = re.compile(r"[()_:;=<>^@*~]|T_T|o_O|x_x", re.I)
# Uniche lettere Morph funzionali in IT (prep/cong/art/essere). Il resto = rumore.
_FUNC_SINGLE = frozenset({"a", "e", "i", "o", "è", "é"})

CATEGORIES: list[dict[str, str]] = [
    {"id": "symbols", "label": "Simboli e punteggiatura"},
    {"id": "digits", "label": "Numeri / cifre"},
    {"id": "emoticons", "label": "Emoticon / ASCII art"},
    {"id": "special", "label": "Caratteri speciali misti"},
    {"id": "non_italian", "label": "Grafia non italiana"},
    {"id": "proper_names", "label": "Nomi propri (NPR)"},
    {"id": "english_ish", "label": "Prestiti / finali inglesi"},
]


def classify_form(form: str, tags: list[str] | None = None) -> list[str]:
    f = form or ""
    kinds: list[str] = []
    if not f:
        return ["special"]
    if _EMOTICON.search(f) and not f.isalpha():
        kinds.append("emoticons")
    if any(c.isdigit() for c in f):
        kinds.append("digits")
    if re.fullmatch(r"[\W_]+", f, re.UNICODE) or (len(f) == 1 and not f.isalpha()):
        kinds.append("symbols")
    # Lettere isolate non funzionali (B, C, x…): rumore alfabetico, non parole
    if len(f) == 1 and f.isalpha() and f.casefold() not in _FUNC_SINGLE:
        kinds.append("symbols")
    if any(c.isalpha() for c in f) and not _IT_ALPHA.match(f):
        kinds.append("non_italian")
    if f.isalpha() and _ENGISH.search(f):
        kinds.append("english_ish")
    tags = tags or []
    if any("NPR" in (t or "") for t in tags):
        kinds.append("proper_names")
    if not kinds and re.search(r"[^\wÀ-ú'\-]", f, re.UNICODE):
        kinds.append("special")
    if not kinds:
        kinds.append("italian_word")
    return kinds


def italian_hint(form: str, tags: list[str] | None = None) -> dict[str, Any]:
    kinds = classify_form(form, tags)
    is_it = "italian_word" in kinds and len(kinds) == 1
    return {
        "kinds": kinds,
        "likely_italian": is_it,
        "note": (
            "Morph-it e' un lessico morfologico italiano, ma include NPR, "
            "emoticon, cifre e prestiti."
            if not is_it
            else "Forma alfabetica compatibile con ortografia italiana."
        ),
    }


def _connect() -> sqlite3.Connection | None:
    if not _MORPH.is_file():
        return None
    con = sqlite3.connect(f"file:{_MORPH.as_posix()}?mode=ro", uri=True)
    return con


def forms_for_category(category_id: str, *, limit: int = 50000) -> list[str]:
    """Forme Morph per categoria strutturale.

    Radice: i tag vanno passati a classify_form (senza tag, NPR=0 sempre).
    Scan completo Morph: niente LIMIT sulla query (prima tagliava a ~60k).
    """
    con = _connect()
    if con is None:
        return []
    out: list[str] = []
    seen: set[str] = set()
    lim = max(0, int(limit))
    try:
        if category_id == "proper_names":
            # SQL e' la fonte di verita' NPR; classify con tag conferma
            cur = con.execute(
                "SELECT DISTINCT form, tag FROM morph WHERE tag LIKE '%NPR%'"
            )
            for form, tag in cur:
                f = str(form or "")
                if not f:
                    continue
                ck = f.casefold()
                if ck in seen:
                    continue
                kinds = classify_form(f, [str(tag or "")])
                if "proper_names" not in kinds:
                    continue
                seen.add(ck)
                out.append(f)
                if len(out) >= lim:
                    break
            return out
        cur = con.execute("SELECT DISTINCT form, tag FROM morph")
        for form, tag in cur:
            f = str(form or "")
            if not f:
                continue
            ck = f.casefold()
            if ck in seen:
                continue
            kinds = classify_form(f, [str(tag or "")] if tag else None)
            if category_id in kinds:
                seen.add(ck)
                out.append(f)
                if len(out) >= lim:
                    break
    finally:
        con.close()
    return out


def apply_category(
    category_id: str,
    *,
    enable: bool,
    project: dict[str, Any] | None = None,
    persist: bool = True,
) -> dict[str, Any]:
    ids = {c["id"] for c in CATEGORIES}
    if category_id not in ids:
        return {"ok": False, "reason": "unknown_category", "allowed": sorted(ids)}
    forms = forms_for_category(category_id)
    if enable:
        from studio.services import exclusion_registry as EX

        bulk = EX.add_exclusions_bulk(
            forms,
            reason_code="structural_category_" + category_id,
            reason_text="Setaccio categoria " + category_id,
            origin="POLICY",
            rule="vocab_blacklist.apply_category",
            project=project,
            persist=persist,
        )
        return {
            "ok": True,
            "category": category_id,
            "enable": True,
            "changed": int(bulk.get("added_blacklist") or 0),
            "blacklist_n": int(bulk.get("blacklist_n") or 0),
            "category_forms_est": len(forms),
            "registry_added": int(bulk.get("added_registry") or 0),
        }
    proj = load_project()
    vocab = proj.get("vocabulary") if isinstance(proj.get("vocabulary"), dict) else {}
    bl = [str(x) for x in (vocab.get("blacklist") or [])]
    remove = {f.lower() for f in forms}
    before = len(bl)
    bl = [x for x in bl if x.lower() not in remove]
    changed = before - len(bl)
    proj["vocabulary"] = {"blacklist": bl, "whitelist": []}
    save_project(proj)
    return {
        "ok": True,
        "category": category_id,
        "enable": False,
        "changed": changed,
        "blacklist_n": len(bl),
        "category_forms_est": len(forms),
    }


def forms_for_morph_markers(markers: list[str], *, limit: int = 20000) -> list[str]:
    con = _connect()
    if con is None:
        return []
    out: list[str] = []
    seen: set[str] = set()
    try:
        for m in markers:
            cur = con.execute(
                "SELECT DISTINCT form FROM morph WHERE upper(tag) LIKE ? LIMIT ?",
                ("%" + m.upper() + "%", limit),
            )
            for (form,) in cur:
                key = str(form).lower()
                if key in seen:
                    continue
                seen.add(key)
                out.append(str(form))
                if len(out) >= limit:
                    return out
    finally:
        con.close()
    return out


def seed_book_noise() -> dict[str, Any]:
    """Precarica rumore inutile al libro (simboli, cifre, NPR, prestiti, tag Morph)."""
    total = 0
    details = []
    for cid in (
        "symbols",
        "digits",
        "emoticons",
        "special",
        "non_italian",
        "english_ish",
        "proper_names",
    ):
        r = apply_category(cid, enable=True)
        total += int(r.get("changed") or 0)
        details.append({"id": cid, "changed": r.get("changed")})
    from studio.services import exclusion_registry as EX

    tag_forms = forms_for_morph_markers(
        ["ABL", "PON", "SYM", "SENT", "SMI"], limit=20000
    )
    bulk = EX.add_exclusions_bulk(
        tag_forms,
        reason_code="structural_morph_tags",
        reason_text="Etichette Morph rumore (ABL/PON/SYM/SENT/SMI)",
        origin="POLICY",
        rule="vocab_blacklist.seed_book_noise",
    )
    tag_n = int(bulk.get("added_blacklist") or 0)
    total += tag_n
    details.append({"id": "morph_tags_noise", "changed": tag_n})
    return {
        "ok": True,
        "added": total,
        "details": details,
        "seeded_noise": True,
        "policy": "setaccio_fase1_completo",
    }


def conflict_in_pages(pages: list[dict[str, Any]]) -> dict[str, Any]:
    from studio.services import exclusion_registry as EX

    bl = EX.active_form_keys()
    hits: list[dict[str, Any]] = []
    for p in pages or []:
        for form in p.get("forms") or []:
            if str(form).lower() in bl:
                hits.append(
                    {
                        "page_id": p.get("page_id"),
                        "form": form,
                        "symbol": p.get("symbol"),
                    }
                )
    return {
        "ok": len(hits) == 0,
        "conflict": len(hits) > 0,
        "hits": hits[:40],
        "n_hits": len(hits),
        "message": (
            f"Conflitto blacklist: {len(hits)} forme escluse presenti nel libro."
            if hits
            else "Nessun conflitto blacklist."
        ),
    }
