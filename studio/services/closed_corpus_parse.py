"""Lettura P001 (csv + txt) e catalogo cumulativo. Non scrive la libreria viva."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

_WORD = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+")

ROOT = Path(__file__).resolve().parents[2]
INPUT_DIR = ROOT / "Esperimenti" / "p001_corpus_chiuso" / "input"

# Il rombo nel programma si chiama rhombus. Nel csv il supervisore ha scritto diamond.
_SYMBOL = {
    "square": "square",
    "triangle": "triangle",
    "diamond": "rhombus",
    "rhombus": "rhombus",
    "circle": "circle",
    "rectangle": "rectangle",
}


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text or "")


def text_sha256(text: str) -> str:
    return hashlib.sha256(_nfc(text).encode("utf-8")).hexdigest()


def text_tokens(text: str) -> list[str]:
    """Parole del testo, senza punteggiatura. Devono coincidere con la colonna parole."""
    return [m.group(0).casefold() for m in _WORD.finditer(_nfc(text))]


def load_csv(path: Path | None = None) -> list[dict[str, Any]]:
    src = path or (INPUT_DIR / "P001_symboli.csv")
    rows: list[dict[str, Any]] = []
    with src.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        for raw in reader:
            text = _nfc(str(raw.get("testo") or "").strip())
            tokens = [t.strip().casefold() for t in str(raw.get("parole") or "").split("|")]
            tokens = [t for t in tokens if t]
            symbols_csv = [s.strip().casefold() for s in str(raw.get("simboli") or "").split()]
            symbols = [_SYMBOL.get(s, s) for s in symbols_csv]
            rows.append(
                {
                    "id": str(raw.get("id") or "").strip(),
                    "text": text,
                    "role": str(raw.get("tipo") or "").strip(),
                    "theme": str(raw.get("tema") or "").strip(),
                    "block_id": str(raw.get("blocco") or "").strip(),
                    "length": int(raw.get("lunghezza") or 0),
                    "symbols_csv": symbols_csv,
                    "symbols": symbols,
                    "tokens": tokens,
                    "text_sha256": text_sha256(text),
                    "rights_status": "RIGHTS_UNVERIFIED",
                    "approval": "CANDIDATE_NOT_APPROVED",
                    "pack_id": "P001",
                    "rectangle_experimental": "rectangle" in symbols,
                    "productive": False,
                }
            )
    return rows


def load_txt_lines(path: Path | None = None) -> list[str]:
    src = path or (INPUT_DIR / "P001.txt")
    out = []
    for line in src.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            out.append(_nfc(line.strip()))
    return out


def validate_rows(rows: list[dict[str, Any]], txt_lines: list[str] | None = None) -> dict[str, Any]:
    issues: list[str] = []
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        issues.append("id_duplicati")
    if any(not i for i in ids):
        issues.append("id_vuoto")
    roles: dict[str, int] = {}
    for r in rows:
        roles[r["role"]] = roles.get(r["role"], 0) + 1
        if r["role"] not in ("RIFLESSIONE", "CONSIGLIO_DIRETTO"):
            issues.append(f"ruolo:{r['id']}")
        if len(r["tokens"]) != r["length"] or len(r["symbols"]) != r["length"]:
            issues.append(f"lunghezza:{r['id']}")
        if any(s not in _SYMBOL.values() for s in r["symbols"]):
            issues.append(f"simbolo:{r['id']}")
        syms = r["symbols"]
        legal = (
            3 <= len(syms) <= 5
            and syms[0] == "square"
            and syms[-1] == "circle"
            and len(set(syms)) == len(syms)
        )
        if not legal:
            issues.append(f"firma:{r['id']}")
        if r["tokens"] != text_tokens(r["text"]):
            issues.append(f"testo_diverso_da_parole:{r['id']}")
        if r["text_sha256"] != text_sha256(r["text"]):
            issues.append(f"hash:{r['id']}")
    if txt_lines is not None:
        if len(txt_lines) != len(rows):
            issues.append(f"txt_n:{len(txt_lines)}!=csv_n:{len(rows)}")
        else:
            for i, (line, row) in enumerate(zip(txt_lines, rows)):
                if line != row["text"]:
                    issues.append(f"txt_diverso:{row['id']}:{i}")
                    break
    return {
        "ok": not issues,
        "n": len(rows),
        "roles": roles,
        "issues": issues[:12],
        "issues_n": len(issues),
    }


def write_jsonl(rows: list[dict[str, Any]], path: Path) -> dict[str, Any]:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, ensure_ascii=False) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"ok": True, "path": str(path), "n": len(rows)}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def merge_catalog(base: list[dict[str, Any]], extra: list[dict[str, Any]]) -> dict[str, Any]:
    """Unione logica dei pack: stesso id+hash si salta; hash diverso = conflitto, non sovrascrive."""
    by_id: dict[str, dict[str, Any]] = {}
    order: list[str] = []
    for row in base:
        by_id[row["id"]] = row
        order.append(row["id"])
    added = 0
    skipped = 0
    conflicts: list[str] = []
    for row in extra:
        old = by_id.get(row["id"])
        if old is None:
            by_id[row["id"]] = row
            order.append(row["id"])
            added += 1
        elif old.get("text_sha256") == row.get("text_sha256"):
            skipped += 1
        else:
            conflicts.append(row["id"])
    return {
        "ok": not conflicts,
        "rows": [by_id[i] for i in order],
        "added": added,
        "skipped_same": skipped,
        "conflicts": conflicts,
    }
