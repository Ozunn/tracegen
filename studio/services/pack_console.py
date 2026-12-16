"""Pack nella libreria canonica: origine distinta, elenco unico, filtri, pagine."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from studio.services import closed_corpus_parse as PARSE
from studio.services.library_phrase_view import phrase_hide_parts
from studio.services.phrase_screening import _apply_rights, screen_text
from studio.services.project_store import load_project, new_phrase_id, save_project

ROOT = Path(__file__).resolve().parents[2]
_CATALOG = ROOT / "studio" / "data" / "sources" / "catalog.json"
_PACK_ID = re.compile(r"^P\d+")


def _read_catalog() -> dict[str, Any]:
    if not _CATALOG.is_file():
        return {"schema": "tracegen_source_catalog_v1", "sources": []}
    return json.loads(_CATALOG.read_text(encoding="utf-8"))


def _write_catalog(data: dict[str, Any]) -> None:
    _CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def pack_sources() -> list[dict[str, Any]]:
    return [s for s in _read_catalog().get("sources") or [] if s.get("kind") == "symbol_pack"]


def _spec(pack_id: str) -> dict[str, Any] | None:
    sid = (pack_id or "").strip()
    return next((s for s in pack_sources() if s.get("id") == sid), None)


def _black(proj: dict[str, Any]) -> set[str]:
    keys: set[str] = set()
    reg = proj.get("exclusion_registry")
    if isinstance(reg, list):
        for row in reg:
            if row.get("status") == "ACTIVE" and row.get("object_type") == "forma":
                keys.add(str(row.get("key") or "").casefold())
    for form in (proj.get("vocabulary") or {}).get("blacklist") or []:
        keys.add(str(form).casefold())
    return {k for k in keys if k}


def _hidden(proj: dict[str, Any], phrase: dict[str, Any], black: set[str]) -> bool:
    from studio.services import phrase_blacklist as PBL

    black_hide, screen_hide, phrase_hide = phrase_hide_parts(
        phrase, black, set(), PBL.blocked_ids(proj)
    )
    return black_hide or screen_hide or phrase_hide


def _alias(text: str, pack_id: str) -> dict[str, Any]:
    return {
        "alias": text,
        "status": "BOZZA",
        "author": "pack",
        "not_certified": True,
        "locked": False,
        "approved_author": False,
        "identity_status": "IDENTITY_RETAINED_WITH_REASON",
        "reason": "il pack e' gia' la frase, non una riscrittura",
        "pack_id": pack_id,
    }


def _phrase(row: dict[str, Any], pack_id: str, csv_path: Path) -> dict[str, Any]:
    item = {
        "id": new_phrase_id(),
        "text": row["text"],
        "theme": row.get("theme") or "",
        "author": "",
        "source": pack_id,
        "source_path": str(csv_path),
        "source_url": "",
        "provenance": f"pack {pack_id} — candidato, diritti non verificati, non approvato",
        "license": "",
        "rights": "",
        "rights_status": "RIGHTS_UNVERIFIED",
        "rights_verified": False,
        "translator_verified": False,
        "status": "imported",
        "pack_id": pack_id,
        "pack_row_id": row.get("id") or "",
        "pack_role": row.get("role") or "",
        "pack_block": row.get("block_id") or "",
        "pack_symbols": list(row.get("symbols") or []),
        "pack_tokens": list(row.get("tokens") or []),
        "rectangle_experimental": bool(row.get("rectangle_experimental")),
        "approved_author": False,
        "approval": "CANDIDATE_NOT_APPROVED",
    }
    screened = _apply_rights(item, screen_text(item["text"]))
    item["screen"] = {
        "status": screened.get("status"),
        "reasons": screened.get("reasons") or [],
        "ok_mechanical": bool(screened.get("ok_mechanical")),
        "policy": "phrase_screening_reva_v2",
        "rights_effective": (item.get("rights_screen") or {}).get("effective"),
    }
    return item


def list_packs() -> dict[str, Any]:
    proj = load_project()
    phrases = [p for p in proj.get("phrases") or [] if isinstance(p, dict)]
    black = _black(proj)
    rows = []
    for spec in pack_sources():
        sid = str(spec.get("id") or "")
        owned = [p for p in phrases if p.get("pack_id") == sid or p.get("source") == sid]
        hidden_n = sum(1 for p in owned if _hidden(proj, p, black))
        rows.append(
            {
                "id": sid,
                "title": spec.get("title") or sid,
                "in_library": len(owned),
                "hidden": hidden_n,
                "exists": Path(str(spec.get("path") or "")).is_file()
                or (ROOT / str(spec.get("path") or "")).is_file(),
            }
        )
    lines = [
        "I pack stanno nella stessa libreria delle altre frasi.",
        "L'origine resta visibile. I filtri di sempre restano accesi.",
        "Si puo' togliere un pack senza toccare gli altri.",
        "",
    ]
    if not rows:
        lines.append("Nessun pack registrato.")
    for row in rows:
        lines.append(
            f"{row['title']}: {row['in_library']} frasi in elenco, "
            f"di cui {row['hidden']} nascoste dai filtri."
        )
    return {
        "ok": True,
        "packs": rows,
        "focus_id": rows[0]["id"] if rows else "",
        "phrases_total": len(phrases),
        "plain": "\n".join(lines),
    }


def _load_rows(spec: dict[str, Any]) -> dict[str, Any]:
    csv_path = Path(str(spec.get("path") or ""))
    if not csv_path.is_file():
        csv_path = ROOT / str(spec.get("path") or "")
    if not csv_path.is_file():
        return {"ok": False, "reason": "file_mancante", "plain": "Non trovo il file del pack."}
    rows = PARSE.load_csv(csv_path)
    txt_path = Path(str(spec.get("txt") or ""))
    if spec.get("txt") and not txt_path.is_file():
        txt_path = ROOT / str(spec.get("txt") or "")
    txt = PARSE.load_txt_lines(txt_path) if txt_path.is_file() else None
    check = PARSE.validate_rows(rows, txt)
    if not check["ok"]:
        return {
            "ok": False,
            "reason": "pack_non_valido",
            "issues": check["issues"],
            "plain": "Il file non e' un pack leggibile. Controllo: " + ", ".join(check["issues"]),
        }
    return {"ok": True, "rows": rows, "csv": csv_path}


def _invalidate_derived(proj: dict[str, Any]) -> None:
    """Il libro gia' composto non segue piu' un elenco che e' cambiato."""
    proj["snapshot_id"] = ""
    proj["pack_previous_snapshot"] = ""
    pipe = proj.setdefault("pipeline", {})
    pipe["P4"] = "stale"
    pipe["P5"] = "stale"
    pipe["P6"] = "stale"
    proj["tokens_stale"] = True
    proj["CERTIFIED_BOOK"] = False


def ingest_rows(pack_id: str, rows: list[dict[str, Any]], csv_path: Path) -> dict[str, Any]:
    """Aggiunge all'elenco unico. Non approva e non certifica."""
    proj = load_project()
    phrases = proj.setdefault("phrases", [])
    aliases = proj.setdefault("aliases", {})
    if not isinstance(phrases, list) or not isinstance(aliases, dict):
        return {"ok": False, "reason": "progetto_illeggibile", "plain": "La libreria non e' leggibile."}
    have_row = {
        str(p.get("pack_row_id") or ""): str(p.get("text") or "")
        for p in phrases
        if isinstance(p, dict) and p.get("pack_id") == pack_id and p.get("pack_row_id")
    }
    have_text = {str(p.get("text") or "").casefold() for p in phrases if isinstance(p, dict)}
    conflicts = [
        str(row.get("id") or "")
        for row in rows
        if str(row.get("id") or "") in have_row
        and have_row[str(row.get("id") or "")].casefold() != str(row.get("text") or "").casefold()
    ]
    if conflicts:
        return {
            "ok": False,
            "reason": "conflitto_id",
            "conflicts": conflicts[:12],
            "plain": "Lo stesso identificativo torna con un testo diverso. Non ho sovrascritto nulla.",
        }
    added = dup = skipped = hidden = 0
    for row in rows:
        rid = str(row.get("id") or "")
        if rid and rid in have_row:
            skipped += 1
            continue
        if str(row.get("text") or "").casefold() in have_text:
            dup += 1
            continue
        item = _phrase(row, pack_id, csv_path)
        phrases.append(item)
        aliases[item["id"]] = _alias(item["text"], pack_id)
        have_text.add(item["text"].casefold())
        if rid:
            have_row[rid] = item["text"]
        added += 1
        if _hidden(proj, item, _black(proj)):
            hidden += 1
    for i, phrase in enumerate(phrases, 1):
        if isinstance(phrase, dict):
            phrase["n"] = i
    proj.setdefault("pipeline", {})["P1"] = "ready" if phrases else "empty"
    proj["experimental"] = True
    proj["CERTIFIED_BOOK"] = False
    if added:
        _invalidate_derived(proj)
    save_project(proj)
    plain = (
        f"Pack {pack_id}: aggiunte {added} frasi all'elenco unico. "
        f"Gia' presenti e non duplicate: {dup}. Gia' importate da questo pack: {skipped}. "
        f"Nascoste dai filtri attuali: {hidden}. "
        "Non e' un'approvazione e il libro non e' certificato."
    )
    return {
        "ok": True,
        "pack_id": pack_id,
        "added": added,
        "duplicates": dup,
        "skipped": skipped,
        "hidden_by_filters": hidden,
        "total": len(phrases),
        "focus_id": pack_id,
        "plain": plain,
        "certified": False,
    }


def ingest(pack_id: str) -> dict[str, Any]:
    spec = _spec(pack_id)
    if not spec:
        return {"ok": False, "reason": "pack_sconosciuto", "plain": "Questo pack non e' nel catalogo."}
    loaded = _load_rows(spec)
    if not loaded.get("ok"):
        return loaded
    return ingest_rows(pack_id, loaded["rows"], loaded["csv"])


def remove(pack_id: str) -> dict[str, Any]:
    sid = (pack_id or "").strip()
    proj = load_project()
    phrases = [p for p in proj.get("phrases") or [] if isinstance(p, dict)]
    aliases = proj.get("aliases") if isinstance(proj.get("aliases"), dict) else {}
    kept = []
    removed = 0
    for phrase in phrases:
        if phrase.get("pack_id") == sid or phrase.get("source") == sid:
            aliases.pop(phrase.get("id"), None)
            removed += 1
            continue
        kept.append(phrase)
    for i, phrase in enumerate(kept, 1):
        phrase["n"] = i
    proj["phrases"] = kept
    proj["aliases"] = aliases
    tokens = proj.get("tokens") if isinstance(proj.get("tokens"), list) else []
    gone = {p.get("id") for p in phrases if p.get("pack_id") == sid or p.get("source") == sid}
    proj["tokens"] = [t for t in tokens if t.get("phrase_id") not in gone]
    proj["CERTIFIED_BOOK"] = False
    if removed:
        _invalidate_derived(proj)
    save_project(proj)
    return {
        "ok": True,
        "pack_id": sid,
        "removed": removed,
        "total": len(kept),
        "focus_id": sid,
        "plain": f"Tolte {removed} frasi del pack {sid}. Le altre frasi sono rimaste.",
        "certified": False,
    }


def register_csv(csv_path: str, pack_id: str = "", title: str = "") -> dict[str, Any]:
    path = Path(csv_path)
    if not path.is_file():
        return {"ok": False, "reason": "file_mancante", "plain": "File non trovato."}
    sid = (pack_id or "").strip() or (_PACK_ID.match(path.stem).group(0) if _PACK_ID.match(path.stem) else path.stem)
    txt = path.with_suffix(".txt")
    fields = {
        "id": sid,
        "title": title or f"{sid} — pack",
        "path": str(path),
        "txt": str(txt) if txt.is_file() else "",
        "rights": "RIGHTS_UNVERIFIED",
        "validated": False,
        "kind": "symbol_pack",
        "provenance": f"pack {sid}, candidato, diritti non verificati",
        "source_url": "",
        "split_sentences": False,
        "description": "Pack candidato. Diritti non verificati. Stessa libreria, origine distinta, filtri accesi.",
    }
    loaded = _load_rows(fields)
    if not loaded.get("ok"):
        return loaded
    data = _read_catalog()
    sources = data.setdefault("sources", [])
    row = next((s for s in sources if s.get("id") == sid), None)
    if row:
        row.update(fields)
    else:
        sources.append(fields)
    _write_catalog(data)
    result = ingest_rows(sid, loaded["rows"], loaded["csv"])
    result["registered"] = True
    return result
