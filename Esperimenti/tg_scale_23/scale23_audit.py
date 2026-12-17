"""Rilegge le 87 code e i controesempi sul libro 22. Non cancella nulla da quel libro."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_22"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_23"))

from scale17_walk import KIND
from scale17_solve import ROLES
from scale22_common import canon, cause, good
from scale23_guard import hints, label
from studio.services.oracle_porte_verify import _morph, judge

HERE = Path(__file__).resolve().parent
INCOMING = HERE / "_incoming"
EVIDENCE = HERE / "evidence"
BOOK = ROOT / "Esperimenti/tg_scale_22/job/families.json"
PREVIOUS = ROOT / "Esperimenti/tg_scale_21/job/families.json"
SELECTED = ROOT / "Esperimenti/tg_scale_22/evidence/SELECTED.json"


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _banks(families: list) -> dict:
    return {door["letter"]: [[text for text in bank if text] for bank in door["banks"]] for door in families}


def _sense(letter: str, banks: list) -> str:
    return judge(banks[0][0], banks[1][0], banks[2][0], KIND[letter]).get("sense_id") or ""


def _sample(count: int) -> list[int]:
    if count <= 0:
        return []
    return sorted({0, count // 2, count - 1})


def _finite(text: str, role: str) -> bool:
    if role not in {"subject", "object"}:
        return False
    for token in text.replace("'", " ").split():
        for row in _morph(token.strip(".,;:!?").casefold()):
            if row["upos"] == "VERB" and "VerbForm=Fin" in row["feats"]:
                return True
    return False


def _crossings(banks: list, role_index: int, text: str, wide: bool, anchor: list) -> list:
    found = [list(anchor)] if len(anchor) == 3 else []
    if not wide:
        return found
    others = [index for index in range(3) if index != role_index]
    for left in _sample(len(banks[others[0]])):
        for right in _sample(len(banks[others[1]])):
            parts = ["", "", ""]
            parts[role_index] = text
            parts[others[0]] = banks[others[0]][left]
            parts[others[1]] = banks[others[1]][right]
            if parts not in found:
                found.append(parts)
    return found


def _judge_one(parts: list, kind: str, sense: str) -> dict:
    hit = judge(*parts, kind)
    return {"ok": good(hit, sense, kind), "cause": "" if good(hit, sense, kind) else cause(hit, sense), "formal": hit.get("formal"), "semantic": hit.get("semantic")}


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    families = _load(BOOK)
    banks = _banks(families)
    senses = {letter: _sense(letter, rows) for letter, rows in banks.items()}
    selected = {}
    if SELECTED.is_file():
        for row in _load(SELECTED):
            selected[(row["door"], canon(row["text"]))] = row
    audit = _load(INCOMING / "AUDIT_87_CODE.json")
    records = []
    removal = []
    for row in audit["records"]:
        letter, kind = row["door"], KIND[row["door"]]
        wide = row["proposal"] == "REVISIONE_CONTESTUALE"
        crossings = _crossings(banks[letter], row["role_index"], row["text"], wide, row["parts"])
        judged = [_judge_one(parts, kind, senses[letter]) for parts in crossings]
        failed = next((item for item in judged if not item["ok"]), None)
        mark = "FORMAL_FAIL" if failed else label({"formal": "FORMAL_PASS", "semantic": "SEMANTIC_TYPED_PASS", "sense_id": senses[letter], "printable": False, "agreement": "PASS", "editorial": ["EDITORIAL_REVIEW"]}, row["proposal"], senses[letter], kind)
        bound = selected.get((letter, canon(row["text"])), {})
        present = any(canon(text) == canon(row["text"]) for text in banks[letter][row["role_index"]])
        records.append({
            "id": row["id"], "door": letter, "role": row["role"], "text": row["text"],
            "selected_id": bound.get("id", ""), "origin": bound.get("source", ""),
            "proposal": row["proposal"], "reason": row["reason"], "in_book": present,
            "crossings": len(judged), "class": mark,
            "counterexample": failed and crossings[judged.index(failed)],
            "judge_cause": failed["cause"] if failed else "",
        })
        if mark in {"FORMAL_FAIL", "QUARANTINE_PROPOSED"} and present:
            removal.append({"door": letter, "role_index": row["role_index"], "text": row["text"], "reason": row["reason"], "source_id": row["id"], "class": mark})
    controls = _load(INCOMING / "CONTROESEMPI_E_CONTROLLI.json")
    tested = []
    for bucket, rows in (("negative", controls["negative"]), ("positive", controls["positive"])):
        for row in rows:
            letter, kind = row["door"], KIND[row["door"]]
            judged = _judge_one(row["parts"], kind, senses[letter])
            tested.append({"id": row["id"], "bucket": bucket, "door": letter, "expected": row["expected"], "reason": row.get("reason", ""), "judge_pass": judged["ok"], "formal": judged["formal"], "cause": judged["cause"], "printed_as_written": True, "renderer": "render_diagnostic.py scrive il frammento cosi com'e'"})
            if bucket == "negative":
                index = row.get("role_index", 2)
                piece = row["parts"][index]
                if any(canon(text) == canon(piece) for text in banks[letter][index]):
                    removal.append({"door": letter, "role_index": index, "text": piece, "reason": row["reason"], "source_id": row["id"], "class": "QUARANTINE_PROPOSED"})
    previous = _banks(_load(PREVIOUS))
    hint_rows = []
    by_class: dict[str, dict] = {}
    door_sample = []
    seen_door = set()
    for letter, rows in banks.items():
        if letter in {"T", "Z"}:
            continue
        kind = KIND[letter]
        for index, bank in enumerate(rows):
            old = {canon(text) for text in previous[letter][index]}
            role = ROLES[kind][index]
            for text in bank:
                if canon(text) in old:
                    continue
                marks = hints(text, role)
                if _finite(text, role):
                    marks.append("predicato_finito_nominale")
                if marks:
                    item = {"door": letter, "role": role, "text": text, "hints": marks, "status": "INDIZIO_NON_ERRORE_PROVATO"}
                    hint_rows.append(item)
                    for name in marks:
                        by_class.setdefault(name, item)
                if letter not in seen_door and role != "adjunct":
                    parts = [rows[0][0], rows[1][0], rows[2][0]]
                    parts[index] = text
                    door_sample.append({"door": letter, "role": role, "sentence": parts, "text": text})
                    seen_door.add(letter)
    review = [row for row in records if row["class"] == "EDITORIAL_REVIEW"]
    samples = {
        "review_sentences": [{"id": row["id"], "door": row["door"], "sentence": next(item["parts"] for item in audit["records"] if item["id"] == row["id"])} for row in review],
        "one_recovered_fragment_per_open_door": door_sample,
        "one_real_example_per_hint_class": by_class,
        "note": "I campioni sono frasi intere di tessere diverse. Non sono i primi scarti della stessa superficie.",
    }
    unique = {(row["door"], row["role_index"], canon(row["text"])): row for row in removal}
    (EVIDENCE / "AUDIT_87_RISCONTRO.json").write_text(json.dumps({"schema": "tracegen_audit_87_riscontro_v1", "records": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE / "QUARANTENA_PROPOSTA.json").write_text(json.dumps({"schema": "tracegen_quarantena_proposta_v1", "baseline_untouched": True, "items": list(unique.values())}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE / "CAMPIONI_EDITORIALI.json").write_text(json.dumps(samples, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE / "TEST_CONTROESEMPI.json").write_text(json.dumps({"schema": "tracegen_test_controesempi_v1", "rows": tested}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE / "HINT_1215.json").write_text(json.dumps({"schema": "tracegen_hint_1215_v1", "hint_rows": len(hint_rows), "classes": sorted(by_class), "rows": hint_rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("records", len(records), "removal", len(unique), "hints", len(hint_rows), "review", len(review), flush=True)
    return 0 if len(records) == 87 else 2


if __name__ == "__main__":
    raise SystemExit(main())
