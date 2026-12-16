"""P1 — ingest librerie frasi italiane + provenienza."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

from studio.services.project_store import load_project, new_phrase_id, save_project

_RE_WS = re.compile(r"\s+")
_RE_SENT = re.compile(r"(?<=[.!?…])\s+")


def _norm(text: str) -> str:
    return _RE_WS.sub(" ", (text or "").strip())


def _row_text(row: dict[str, Any]) -> str:
    return _norm(
        str(
            row.get("text")
            or row.get("text_it")
            or row.get("frase")
            or row.get("original")
            or ""
        )
    )


def _split_sentences(text: str) -> list[str]:
    parts = _RE_SENT.split(text) if text else []
    out: list[str] = []
    for p in parts:
        s = _norm(p)
        wc = len(s.split())
        if 3 <= wc <= 28 and len(s) <= 220:
            out.append(s)
    return out or ([text] if text else [])


def _read_lines_txt(path: Path) -> list[str]:
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    return [
        ln.strip()
        for ln in raw.splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    out = []
    for i, ln in enumerate(
        path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1
    ):
        if not ln.strip():
            continue
        try:
            obj = json.loads(ln)
        except json.JSONDecodeError as e:
            out.append({"_error": f"riga {i}: {e}"})
            continue
        if isinstance(obj, str):
            out.append({"text": obj})
        elif isinstance(obj, dict):
            out.append(obj)
        else:
            out.append({"_error": f"riga {i}: tipo non supportato"})
    return out


def _read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(2048)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        if reader.fieldnames:
            return [dict(r) for r in reader]
        f.seek(0)
        rows = list(csv.reader(f, dialect=dialect))
        return [{"text": r[0]} for r in rows if r and r[0].strip()]


def parse_file(path: Path) -> dict[str, Any]:
    suf = path.suffix.lower()
    errors: list[str] = []
    rows: list[dict[str, Any]] = []
    if suf in {".txt", ".md"}:
        rows = [{"text": t} for t in _read_lines_txt(path)]
    elif suf == ".jsonl":
        for obj in _read_jsonl(path):
            if obj.get("_error"):
                errors.append(obj["_error"])
            else:
                rows.append(obj)
    elif suf == ".csv":
        rows = _read_csv(path)
    elif suf == ".json":
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(data, list):
            rows = [x if isinstance(x, dict) else {"text": str(x)} for x in data]
        elif isinstance(data, dict) and "phrases" in data:
            rows = list(data["phrases"])
        else:
            errors.append("JSON non riconosciuto")
    else:
        return {"ok": False, "errors": [f"estensione non supportata: {suf}"]}
    return {"ok": True, "rows": rows, "errors": errors, "source": str(path)}


def import_paths(
    paths: list[str],
    *,
    rights: str = "author_owned",
    provenance: str = "",
    source_url: str = "",
    split_sentences: bool = False,
    sanify: bool = True,
) -> dict[str, Any]:
    """Import GUI. Con sanify=True: RAW conservato; AUTO_SAFE applicato;
    PROPOSE/NEEDS restano sul testo grezzo + metadati sanify_* (niente silenzio)."""
    from studio.services.sanify_service import propose_sanify

    proj = load_project()
    existing = {_norm(p.get("text") or "").lower() for p in proj["phrases"]}
    added = 0
    dup = 0
    skipped = 0
    sanify_propose_n = 0
    sanify_auto_n = 0
    sanify_needs_n = 0
    errors: list[str] = []
    preview: list[dict] = []
    for ps in paths:
        path = Path(ps)
        if not path.is_file():
            errors.append(f"manca: {ps}")
            continue
        parsed = parse_file(path)
        if not parsed.get("ok"):
            errors.extend(parsed.get("errors") or ["parse fail"])
            continue
        errors.extend(parsed.get("errors") or [])
        for row in parsed.get("rows") or []:
            raw = _row_text(row)
            if not raw:
                skipped += 1
                continue
            chunks = _split_sentences(raw) if split_sentences else [raw]
            for text in chunks:
                key = text.lower()
                if key in existing:
                    dup += 1
                    continue
                existing.add(key)
                n = len(proj["phrases"]) + 1
                deposit = text
                san_meta: dict[str, Any] = {}
                if sanify:
                    prop = propose_sanify(text, unit_id=f"import_{n}")
                    san_meta = {
                        "sanify_action": prop.get("action"),
                        "sanify_proposed": prop.get("proposed_text"),
                        "sanify_reasons": prop.get("reasons") or [],
                        "sanify_confidence": prop.get("confidence"),
                        "text_raw": text,
                    }
                    act = prop.get("action")
                    if act == "AUTO_SAFE":
                        deposit = str(prop.get("proposed_text") or text)
                        sanify_auto_n += 1
                    elif act == "NEEDS_CONTEXT":
                        sanify_needs_n += 1
                    elif act in ("PROPOSE_REPAIR", "UNKNOWN"):
                        sanify_propose_n += 1
                item = {
                    "id": new_phrase_id(),
                    "n": n,
                    "text": deposit,
                    "theme": row.get("theme") or row.get("collection_id") or "",
                    "author": str(row.get("author") or ""),
                    "source": path.name,
                    "source_path": str(path.resolve()),
                    "source_url": str(
                        row.get("source_url") or source_url or ""
                    ),
                    "provenance": str(
                        row.get("provenance")
                        or provenance
                        or row.get("source_id")
                        or path.name
                    ),
                    "license": str(row.get("license_id") or row.get("license") or ""),
                    "rights": str(
                        row.get("rights_status") or row.get("rights") or rights
                    ),
                    "rights_verified": bool(row.get("rights_verified")),
                    "translator_verified": bool(row.get("translator_verified")),
                    "status": "imported",
                    **san_meta,
                }
                proj["phrases"].append(item)
                preview.append(
                    {
                        "id": item["id"],
                        "n": n,
                        "text": deposit[:80],
                        "sanify_action": san_meta.get("sanify_action"),
                    }
                )
                added += 1
    for i, p in enumerate(proj["phrases"], 1):
        p["n"] = i
    proj["pipeline"]["P1"] = "ready" if proj["phrases"] else "empty"
    save_project(proj)
    return {
        "ok": True,
        "added": added,
        "duplicates": dup,
        "skipped": skipped,
        "errors": errors[:40],
        "total": len(proj["phrases"]),
        "preview": preview[:20],
        "sanify": {
            "enabled": sanify,
            "auto_safe_applied": sanify_auto_n,
            "propose_pending": sanify_propose_n,
            "needs_context": sanify_needs_n,
        },
        "experimental": True,
    }


def list_phrases(query: str = "") -> list[dict[str, Any]]:
    proj = load_project()
    q = (query or "").strip().lower()
    rows = proj["phrases"]
    if q:
        rows = [
            p
            for p in rows
            if q in (p.get("text") or "").lower()
            or q in (p.get("provenance") or "").lower()
            or q in (p.get("source") or "").lower()
        ]
    return rows


def remove_phrase(phrase_id: str) -> dict[str, Any]:
    proj = load_project()
    before = len(proj["phrases"])
    proj["phrases"] = [p for p in proj["phrases"] if p.get("id") != phrase_id]
    proj["aliases"].pop(phrase_id, None)
    for i, p in enumerate(proj["phrases"], 1):
        p["n"] = i
    proj["pipeline"]["P1"] = "ready" if proj["phrases"] else "empty"
    save_project(proj)
    return {
        "ok": True,
        "removed": before - len(proj["phrases"]),
        "total": len(proj["phrases"]),
    }
