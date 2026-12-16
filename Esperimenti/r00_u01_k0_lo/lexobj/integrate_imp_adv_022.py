"""Integrazione minima IMP/ADV in LexDB (schema k0.3; non solo DRAFT_BRIDGE)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "lexobj" / "data"
sys.path.insert(0, str(ROOT))


def has_line(path: Path, key: str, value: str) -> bool:
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if json.loads(line).get(key) == value:
            return True
    return False


def append_jsonl(path: Path, obj: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False) + "\n")


def main() -> int:
    added = {"lexemes": 0, "forms": 0, "readings": 0, "rules": 0, "senses": 0, "frames": 0, "evidence": 0}
    lexemes = [
        {"lexeme_id": "V_RESPIRA", "lemma": "respirare", "pos": "V"},
        {"lexeme_id": "V_OSSERVA", "lemma": "osservare", "pos": "V"},
        {"lexeme_id": "ADV_QUI", "lemma": "qui", "pos": "ADV"},
        {"lexeme_id": "ADV_ORA", "lemma": "ora", "pos": "ADV"},
        {"lexeme_id": "ADV_PIANO", "lemma": "piano", "pos": "ADV"},
        {"lexeme_id": "ADV_ANCORA", "lemma": "ancora", "pos": "ADV"},
    ]
    for lx in lexemes:
        if not has_line(DATA / "LEXEMES.jsonl", "lexeme_id", lx["lexeme_id"]):
            append_jsonl(DATA / "LEXEMES.jsonl", lx)
            added["lexemes"] += 1
    forms = [
        ("form:respira", "V_RESPIRA", "respira"),
        ("form:osserva", "V_OSSERVA", "osserva"),
        ("form:qui", "ADV_QUI", "qui"),
        ("form:ora", "ADV_ORA", "ora"),
        ("form:piano", "ADV_PIANO", "piano"),
        ("form:ancora", "ADV_ANCORA", "ancora"),
    ]
    for fid, lid, surf in forms:
        if not has_line(DATA / "FORMS.jsonl", "form_id", fid):
            append_jsonl(DATA / "FORMS.jsonl", {
                "form_id": fid, "lexeme_id": lid, "surface": surf, "normalized_lookup": surf,
            })
            added["forms"] += 1
    senses = [
        {"sense_id": "BREATHE", "predicate": "BREATHE", "result_type": "PROP", "arity": 1, "arg0": "ENTITY"},
        {"sense_id": "OBSERVE", "predicate": "OBSERVE", "result_type": "PROP", "arity": 1, "arg0": "ENTITY"},
        {"sense_id": "HERE", "predicate": "HERE", "result_type": "LOC", "constant": True},
        {"sense_id": "NOW", "predicate": "NOW", "result_type": "TIME", "constant": True},
        {"sense_id": "SOFTLY", "predicate": "SOFTLY", "result_type": "MANNER", "constant": True},
        {"sense_id": "STILL", "predicate": "STILL", "result_type": "TIME", "constant": True},
    ]
    for s in senses:
        if not has_line(DATA / "SENSES.jsonl", "sense_id", s["sense_id"]):
            append_jsonl(DATA / "SENSES.jsonl", s)
            added["senses"] += 1
    frames = [
        {"frame_id": "respirare:F_IMP", "lemma": "respirare", "required_args": [], "valence": "intransitive", "frame_kind": "IMP"},
        {"frame_id": "osservare:F_IMP", "lemma": "osservare", "required_args": [], "valence": "intransitive", "frame_kind": "IMP"},
        {"frame_id": "ascoltare:F_IMP", "lemma": "ascoltare", "required_args": [], "valence": "intransitive", "frame_kind": "IMP"},
        {"frame_id": "qui:F_ADV", "lemma": "qui", "required_args": [], "frame_kind": "ADV"},
        {"frame_id": "ora:F_ADV", "lemma": "ora", "required_args": [], "frame_kind": "ADV"},
        {"frame_id": "piano:F_ADV", "lemma": "piano", "required_args": [], "frame_kind": "ADV"},
    ]
    for fr in frames:
        if not has_line(DATA / "FRAMES.jsonl", "frame_id", fr["frame_id"]):
            append_jsonl(DATA / "FRAMES.jsonl", fr)
            added["frames"] += 1
    for eid, src in (("ev:k022:imp", "Treccani Imperativo"), ("ev:k022:adv", "Treccani Avverbi")):
        if not has_line(DATA / "EVIDENCE_REGISTRY.jsonl", "evidence_id", eid):
            append_jsonl(DATA / "EVIDENCE_REGISTRY.jsonl", {"evidence_id": eid, "source": src, "status": "DOCUMENTED"})
            added["evidence"] += 1
    readings = [
        {"reading_id": "reading:respira:imp", "form_id": "form:respira", "lemma": "respirare", "category": "IMP",
         "features": {"cat": "V", "mood": "IMP", "pers": 2, "num": "Sg"}, "combinatory_type": "S",
         "sense_ids": ["BREATHE"], "frame_ids": ["respirare:F_IMP"], "status": "TESTED_IN_DOMAIN",
         "evidence_ids": ["ev:k022:imp"], "register": "contemplative_invite"},
        {"reading_id": "reading:osserva:imp", "form_id": "form:osserva", "lemma": "osservare", "category": "IMP",
         "features": {"cat": "V", "mood": "IMP", "pers": 2, "num": "Sg"}, "combinatory_type": "S",
         "sense_ids": ["OBSERVE"], "frame_ids": ["osservare:F_IMP"], "status": "TESTED_IN_DOMAIN",
         "evidence_ids": ["ev:k022:imp"], "register": "contemplative_invite"},
        {"reading_id": "reading:ascolta:imp", "form_id": "form:ascolta", "lemma": "ascoltare", "category": "IMP",
         "features": {"cat": "V", "mood": "IMP", "pers": 2, "num": "Sg"}, "combinatory_type": "S",
         "sense_ids": ["ATTEND"], "frame_ids": ["ascoltare:F_IMP"], "status": "TESTED_IN_DOMAIN",
         "evidence_ids": ["ev:k022:imp"], "register": "contemplative_invite"},
        {"reading_id": "reading:qui:adv", "form_id": "form:qui", "lemma": "qui", "category": "ADV",
         "features": {"cat": "ADV", "adv_class": "LOC"}, "combinatory_type": "ADV",
         "sense_ids": ["HERE"], "frame_ids": ["qui:F_ADV"], "status": "TESTED_IN_DOMAIN",
         "evidence_ids": ["ev:k022:adv"]},
        {"reading_id": "reading:ora:adv", "form_id": "form:ora", "lemma": "ora", "category": "ADV",
         "features": {"cat": "ADV", "adv_class": "TEMP"}, "combinatory_type": "ADV",
         "sense_ids": ["NOW"], "frame_ids": ["ora:F_ADV"], "status": "TESTED_IN_DOMAIN",
         "evidence_ids": ["ev:k022:adv"]},
        {"reading_id": "reading:piano:adv", "form_id": "form:piano", "lemma": "piano", "category": "ADV",
         "features": {"cat": "ADV", "adv_class": "MANNER"}, "combinatory_type": "ADV",
         "sense_ids": ["SOFTLY"], "frame_ids": ["piano:F_ADV"], "status": "TESTED_IN_DOMAIN",
         "evidence_ids": ["ev:k022:adv"]},
    ]
    for rd in readings:
        if not has_line(DATA / "READINGS.jsonl", "reading_id", rd["reading_id"]):
            append_jsonl(DATA / "READINGS.jsonl", rd)
            added["readings"] += 1
    rule = {
        "rule_id": "R_IMP_2ADV", "version": "k0.6", "typed_input": ["IMP", "ADV", "ADV"],
        "order": "LICENSED_POSITIONS", "status": "TESTED_IN_DOMAIN", "requires_evidence": True,
        "note": "integrato da probe 019; chiusure complete ancora via expansion/closed_imp fino a wiring G2",
    }
    if not has_line(DATA / "RULES.jsonl", "rule_id", "R_IMP_2ADV"):
        append_jsonl(DATA / "RULES.jsonl", rule)
        added["rules"] += 1
    from lexobj.loader_v3 import load_db
    try:
        db = load_db(DATA)
        report = {"added": added, "loader_ok": True, "n_forms": len(db.forms), "n_readings": len(db.readings)}
    except Exception as e:
        report = {"added": added, "loader_ok": False, "err": str(e)}
    bridge = ROOT / "expansion" / "LEXDB_BRIDGE_IMP.jsonl"
    if bridge.exists() and report.get("loader_ok"):
        lines = []
        for line in bridge.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            o = json.loads(line)
            if o.get("status") == "DRAFT_BRIDGE":
                o["status"] = "INTEGRATED_PARTIAL_022"
                o["note"] = (o.get("note") or "") + " | LexDB letture/frame/sense; closed_imp ancora riferimento chiusure probe"
            lines.append(json.dumps(o, ensure_ascii=False))
        bridge.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "LEXDB_IMP_ADV_022.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report.get("loader_ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
