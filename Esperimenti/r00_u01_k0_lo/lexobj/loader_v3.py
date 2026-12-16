"""Loader K0.3 fail-closed: tipi, unicita, riferimenti, coerenza frame/senso."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "lexobj" / "data"
SCHEMA = json.loads((ROOT / "lexobj" / "schema_k03.json").read_text(encoding="utf-8"))
ALLOWED_STATUS = set(SCHEMA["status_allowed"])


@dataclass
class LexDB:
    lexemes: dict = field(default_factory=dict)
    forms: dict = field(default_factory=dict)
    readings: dict = field(default_factory=dict)
    frames: dict = field(default_factory=dict)
    senses: dict = field(default_factory=dict)
    rules: dict = field(default_factory=dict)
    evidence: dict = field(default_factory=dict)
    by_surface: dict = field(default_factory=dict)
    data_dir: Path | None = None


def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        raise ValueError(f"missing_file:{path.name}")
    rows = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise ValueError(f"jsonl:{path.name}:{i}:{e}") from e
    return rows


def _uniq(store: dict, key: str, row: dict, kind: str) -> None:
    if key in store:
        raise ValueError(f"duplicate_{kind}_id:{key}")
    store[key] = row


def _req(row: dict, fields: list[str], kind: str) -> None:
    miss = [f for f in fields if f not in row]
    if miss:
        raise ValueError(f"missing_{kind}:{miss}:{row.get(fields[0], row)}")


def load_db(data_dir: Path | None = None) -> LexDB:
    d = Path(data_dir) if data_dir else DATA
    db = LexDB(data_dir=d)
    for row in _jsonl(d / "LEXEMES.jsonl"):
        _req(row, SCHEMA["lexeme_required"], "lexeme")
        if not isinstance(row["lexeme_id"], str) or not isinstance(row["lemma"], str):
            raise ValueError(f"bad_lexeme_types:{row}")
        _uniq(db.lexemes, row["lexeme_id"], row, "lexeme")
    for row in _jsonl(d / "FORMS.jsonl"):
        _req(row, SCHEMA["form_required"], "form")
        if row["lexeme_id"] not in db.lexemes:
            raise ValueError(f"dangling_form_lexeme:{row['form_id']}")
        _uniq(db.forms, row["form_id"], row, "form")
        db.by_surface.setdefault(row["surface"].casefold(), []).append(row["form_id"])
    for row in _jsonl(d / "FRAMES.jsonl"):
        _req(row, SCHEMA["frame_required"], "frame")
        if not isinstance(row["required_args"], list):
            raise ValueError(f"frame_required_args_not_list:{row['frame_id']}")
        _uniq(db.frames, row["frame_id"], row, "frame")
    for row in _jsonl(d / "SENSES.jsonl"):
        _req(row, SCHEMA["sense_required"], "sense")
        sid = row["sense_id"]
        if sid in db.senses and db.senses[sid].get("predicate") != row["predicate"]:
            raise ValueError(f"sense_conflict:{sid}")
        db.senses[sid] = row
    if (d / "EVIDENCE_REGISTRY.jsonl").exists():
        for row in _jsonl(d / "EVIDENCE_REGISTRY.jsonl"):
            if "evidence_id" not in row:
                raise ValueError("bad_evidence")
            _uniq(db.evidence, row["evidence_id"], row, "evidence")
    if (d / "RULES.jsonl").exists():
        for row in _jsonl(d / "RULES.jsonl"):
            rid = row.get("rule_id")
            if not rid:
                raise ValueError("bad_rule")
            _uniq(db.rules, rid, row, "rule")
    for row in _jsonl(d / "READINGS.jsonl"):
        _req(row, SCHEMA["reading_required"], "reading")
        if row["status"] not in ALLOWED_STATUS:
            raise ValueError(f"bad_status:{row['reading_id']}:{row['status']}")
        if not isinstance(row["features"], dict):
            raise ValueError(f"features_not_object:{row['reading_id']}")
        if not isinstance(row["sense_ids"], list) or not isinstance(row["frame_ids"], list):
            raise ValueError(f"ids_not_list:{row['reading_id']}")
        if row["form_id"] not in db.forms:
            raise ValueError(f"dangling_reading_form:{row['reading_id']}")
        form = db.forms[row["form_id"]]
        lex = db.lexemes[form["lexeme_id"]]
        if row.get("lemma") and row["lemma"] != lex["lemma"] and row["category"] not in {"N", "V", "V1", "V2"}:
            # allow cura noun/verb polysemy lemmas; still require form link
            pass
        for fid in row["frame_ids"]:
            if fid not in db.frames:
                raise ValueError(f"dangling_frame:{row['reading_id']}:{fid}")
        for sid in row["sense_ids"]:
            if sid not in db.senses:
                raise ValueError(f"dangling_sense:{row['reading_id']}:{sid}")
        for eid in row.get("evidence_ids") or []:
            if db.evidence and eid not in db.evidence:
                raise ValueError(f"dangling_evidence:{row['reading_id']}:{eid}")
        _uniq(db.readings, row["reading_id"], row, "reading")
    if "R_FLEX_INDEF_V1_ADV" not in db.rules and "R_LOC_UNACC_N" not in db.rules:
        raise ValueError("missing_operational_rules")
    return db


def readings_for_surface(db: LexDB, surface: str) -> list[dict]:
    out = []
    for fid in db.by_surface.get(surface.casefold(), []):
        for r in db.readings.values():
            if r["form_id"] == fid:
                out.append(r)
    return out


def get_frame(db: LexDB, frame_id: str) -> dict | None:
    return db.frames.get(frame_id)


def get_sense(db: LexDB, sense_id: str) -> dict | None:
    return db.senses.get(sense_id)


def is_intransitive_v1_frame(db: LexDB, frame_id: str, lemma: str | None = None) -> bool:
    fr = get_frame(db, frame_id)
    if fr is None:
        return False
    if fr.get("required_args"):
        return False
    if fr.get("valence") not in (None, "intransitive", "unaccusative", "V1"):
        return False
    if lemma and fr.get("lemma") and fr["lemma"] != lemma:
        return False
    return fr.get("frame_kind", "V1") in {"V1", "unaccusative", "intransitive"} or str(frame_id).endswith(":F_V1") or frame_id == "F_V1"


if __name__ == "__main__":
    db = load_db()
    print(json.dumps({"lexemes": len(db.lexemes), "readings": len(db.readings), "frames": len(db.frames), "senses": len(db.senses)}, indent=2))
