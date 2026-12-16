"""Pagine del libro a partire dai pack gia' in libreria. Non certifica."""
from __future__ import annotations

from typing import Any

from studio.services.pack_console import _black, _hidden
from studio.services.project_store import load_project, save_project, write_snapshot


def _pages_for(phrases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, ...], list[dict[str, Any]]] = {}
    for phrase in phrases:
        sig = tuple(phrase.get("pack_symbols") or [])
        if sig and phrase.get("pack_tokens"):
            groups.setdefault(sig, []).append(phrase)
    pages = []
    for sig, rows in sorted(groups.items(), key=lambda kv: (len(kv[0]), kv[0])):
        family = "pack_" + "_".join(sig)
        for i, sym in enumerate(sig):
            forms = sorted(
                {str(row["pack_tokens"][i]) for row in rows if i < len(row["pack_tokens"])}
            )
            pages.append(
                {
                    "page_id": f"{family}_s{i}",
                    "family_id": family,
                    "symbol": sym,
                    "path": list(sig),
                    "forms": forms,
                    "set_index": 0,
                    "occurrence_id": family,
                    "experimental": True,
                    "rectangle_experimental": sym == "rectangle",
                }
            )
    return pages


def fill_pages(pack_id: str = "") -> dict[str, Any]:
    from studio.services.split_service import rebuild_tokens

    sid = (pack_id or "").strip()
    if sid in {"", "*"}:
        sid = ""
    split = rebuild_tokens(only_approved=False, experimental_drafts=False)
    proj = load_project()
    black = _black(proj)
    chosen = []
    hidden = 0
    hidden_ids = set()
    for phrase in proj.get("phrases") or []:
        if not isinstance(phrase, dict) or not phrase.get("pack_id"):
            continue
        if sid and phrase.get("pack_id") != sid and phrase.get("source") != sid:
            continue
        if _hidden(proj, phrase, black):
            hidden += 1
            hidden_ids.add(phrase.get("id"))
            continue
        chosen.append(phrase)
    proj["tokens"] = [
        t for t in (proj.get("tokens") or []) if t.get("phrase_id") not in hidden_ids
    ]
    pages = _pages_for(chosen)
    if not pages:
        save_project(proj)
        return {
            "ok": False,
            "reason": "nessuna_pagina",
            "hidden": hidden,
            "plain": "Nessuna parola del pack supera i filtri, quindi le pagine restano vuote.",
        }
    previous = proj.get("snapshot_id")
    if previous and not proj.get("pack_previous_snapshot"):
        proj["pack_previous_snapshot"] = previous
    counts = [len(p["forms"]) for p in pages]
    snap = write_snapshot(
        {
            "kind": "pack_pages",
            "pages": pages,
            "pack_id": sid or "tutti",
            "experimental": True,
            "CERTIFIED": False,
            "touches_current": False,
            "book_valid": False,
            "status": "PACK_PAGES_NOT_CERTIFIED",
            "note": (
                "Pagine riempite con le parole dei pack che passano i filtri. "
                "Non sono 300 forme a pagina e il libro non e' certificato."
            ),
        }
    )
    proj["snapshot_id"] = snap["snapshot_id"]
    proj["CERTIFIED_BOOK"] = False
    proj["experimental"] = True
    proj.setdefault("pipeline", {})["P6"] = "experimental"
    save_project(proj)
    widest = max(counts) if counts else 0
    plain = (
        f"Pagine riempite: {len(pages)}. "
        f"La pagina piu' piena ha {widest} parole, non 300. "
        f"Frasi del pack tenute fuori dai filtri: {hidden}. "
        "Le parole in lista nera non sono stampate. "
        "Una combinazione nuova puo' ancora formarsi sfogliando: "
        "la grammatica registra il ruolo della parola e non cancella da sola la frase estranea. "
        "Il rettangolo, se presente, resta sperimentale. Nessuna certificazione."
    )
    return {
        "ok": True,
        "pages_n": len(pages),
        "widest": widest,
        "hidden": hidden,
        "snapshot_id": snap["snapshot_id"],
        "split_tokens": (split or {}).get("n_tokens") if isinstance(split, dict) else None,
        "focus_id": sid,
        "plain": plain,
        "certified": False,
    }


def restore_previous() -> dict[str, Any]:
    proj = load_project()
    prev = proj.get("pack_previous_snapshot")
    if not prev:
        return {
            "ok": False,
            "reason": "nessun_libro_precedente",
            "plain": "Non c'e' un libro precedente da ripristinare.",
        }
    proj["snapshot_id"] = prev
    proj["CERTIFIED_BOOK"] = False
    save_project(proj)
    return {
        "ok": True,
        "snapshot_id": prev,
        "plain": "Ripristinato il libro che c'era prima delle pagine del pack.",
    }
