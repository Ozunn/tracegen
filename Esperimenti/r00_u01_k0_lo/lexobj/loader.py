"""Loader fail-closed dei Lexical Objects (schema validato)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "lexobj" / "data"

REQUIRED_READING = {
    "reading_id", "form_id", "category", "features", "combinatory_type",
    "sense_ids", "frame_ids", "status", "evidence_ids",
}


@dataclass
class LexDB:
    lexemes: dict = field(default_factory=dict)
    forms: dict = field(default_factory=dict)
    readings: dict = field(default_factory=dict)
    frames: dict = field(default_factory=dict)
    senses: dict = field(default_factory=dict)
    rules: list = field(default_factory=list)
    evidence: dict = field(default_factory=dict)
    by_surface: dict = field(default_factory=dict)


def _load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        raise ValueError(f"missing_file:{path}")
    rows = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise ValueError(f"jsonl_error:{path.name}:{i}:{e}") from e
    return rows


def load_db(data_dir: Path | None = None) -> LexDB:
    d = data_dir or DATA
    db = LexDB()
    for row in _load_jsonl(d / "LEXEMES.jsonl"):
        if "lexeme_id" not in row or "lemma" not in row:
            raise ValueError(f"bad_lexeme:{row}")
        db.lexemes[row["lexeme_id"]] = row
    for row in _load_jsonl(d / "FORMS.jsonl"):
        for k in ("form_id", "lexeme_id", "surface"):
            if k not in row:
                raise ValueError(f"bad_form:{row}")
        if row["lexeme_id"] not in db.lexemes:
            raise ValueError(f"dangling_form_lexeme:{row['form_id']}")
        db.forms[row["form_id"]] = row
        db.by_surface.setdefault(row["surface"].casefold(), []).append(row["form_id"])
    for row in _load_jsonl(d / "READINGS.jsonl"):
        missing = REQUIRED_READING - set(row)
        if missing:
            raise ValueError(f"bad_reading_missing:{missing}:{row.get('reading_id')}")
        if row["form_id"] not in db.forms:
            raise ValueError(f"dangling_reading_form:{row['reading_id']}")
        db.readings[row["reading_id"]] = row
    for row in _load_jsonl(d / "FRAMES.jsonl"):
        db.frames[row["frame_id"]] = row
    for row in _load_jsonl(d / "SENSES.jsonl"):
        sid = row["sense_id"]
        # sense_id puo' essere condiviso: conserva lista
        db.senses.setdefault(sid, []).append(row)
    if (d / "RULES.jsonl").exists():
        db.rules = _load_jsonl(d / "RULES.jsonl")
    if (d / "EVIDENCE_REGISTRY.jsonl").exists():
        for row in _load_jsonl(d / "EVIDENCE_REGISTRY.jsonl"):
            db.evidence[row["evidence_id"]] = row
    return db


def readings_for_surface(db: LexDB, surface: str) -> list[dict]:
    out = []
    for fid in db.by_surface.get(surface.casefold(), []):
        for r in db.readings.values():
            if r["form_id"] == fid:
                out.append(r)
    return out


def has_intransitive_frame(frames: list) -> bool:
    return any(f == "F_V1" or str(f).endswith(":F_V1") for f in (frames or []))


def flex_category(reading: dict) -> str | None:
    """Categoria usata da R_FLEX: solo se lettura coerente."""
    cat = reading.get("category")
    ctype = reading.get("combinatory_type")
    frames = reading.get("frame_ids") or []
    if cat == "INDEF" and ctype == "NP":
        return "INDEF"
    if cat == "ADV" and ctype in {"S\\S", "S/S"}:
        return "ADV"
    if cat == "V1" and ctype == "S\\NP" and has_intransitive_frame(frames):
        return "V1"
    # V1 con tipo transitivo e' inconsistente → non usabile come V1 flex
    if cat == "V1" and ctype == "(S\\NP)/NP":
        return None
    return None


if __name__ == "__main__":
    db = load_db()
    print(json_dumps := __import__("json").dumps({
        "lexemes": len(db.lexemes),
        "forms": len(db.forms),
        "readings": len(db.readings),
        "tutto": readings_for_surface(db, "tutto"),
        "cambia": readings_for_surface(db, "cambia"),
    }, indent=2, ensure_ascii=False))
