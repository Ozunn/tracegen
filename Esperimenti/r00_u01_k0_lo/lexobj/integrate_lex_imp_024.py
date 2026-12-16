"""Integrazione IMP/ADV in LexDB: solo aggiunte sicure, mai overwrite di letture K0."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "lexobj" / "data"
sys.path.insert(0, str(ROOT))


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def has(rows: list[dict], key: str, value: str) -> bool:
    return any(r.get(key) == value for r in rows)


def main() -> int:
    forms = load_jsonl(DATA / "FORMS.jsonl")
    readings = load_jsonl(DATA / "READINGS.jsonl")
    lexemes = load_jsonl(DATA / "LEXEMES.jsonl")
    senses = load_jsonl(DATA / "SENSES.jsonl")
    frames = load_jsonl(DATA / "FRAMES.jsonl")
    evidence = load_jsonl(DATA / "EVIDENCE_REGISTRY.jsonl")
    added = {"forms": 0, "readings": 0, "lexemes": 0, "senses": 0, "frames": 0, "evidence": 0}

    # Proteggi form:dentro e reading:dentro:adv (K0)
    protected_forms = {"form:dentro"}
    protected_readings = {"reading:dentro:adv", "reading:nasce:v1", "reading:quiete:n:bare"}

    def add_lex(lid, lemma, pos):
        if has(lexemes, "lexeme_id", lid):
            return
        lexemes.append({"lexeme_id": lid, "lemma": lemma, "pos": pos})
        added["lexemes"] += 1

    def add_form(fid, lid, surf):
        if fid in protected_forms or has(forms, "form_id", fid) or any(f.get("surface") == surf for f in forms):
            return
        forms.append({"form_id": fid, "lexeme_id": lid, "surface": surf, "normalized_lookup": surf})
        added["forms"] += 1

    def add_sense(sid, pred, rtype, **kw):
        if has(senses, "sense_id", sid):
            return
        senses.append({"sense_id": sid, "predicate": pred, "result_type": rtype, **kw})
        added["senses"] += 1

    def add_frame(fid, lemma, kind):
        if has(frames, "frame_id", fid):
            return
        frames.append({"frame_id": fid, "lemma": lemma, "required_args": [], "frame_kind": kind})
        added["frames"] += 1

    def add_reading(obj):
        if obj["reading_id"] in protected_readings or has(readings, "reading_id", obj["reading_id"]):
            return
        readings.append(obj)
        added["readings"] += 1

    if not has(evidence, "evidence_id", "ev:k024:imp"):
        evidence.append({"evidence_id": "ev:k024:imp", "source": "Treccani Imperativo + probe 019", "status": "DOCUMENTED"})
        added["evidence"] += 1
    if not has(evidence, "evidence_id", "ev:k024:adv"):
        evidence.append({"evidence_id": "ev:k024:adv", "source": "Treccani Avverbi + probe 019", "status": "DOCUMENTED"})
        added["evidence"] += 1

    # Enrich existing ADV readings with adv_class WITHOUT replacing K0 combinatory_type
    for r in readings:
        if r.get("reading_id") == "reading:dentro:adv":
            feats = dict(r.get("features") or {})
            if "adv_class" not in feats:
                feats["adv_class"] = "LOC"
                r["features"] = feats
        if r.get("category") == "ADV" and (r.get("features") or {}).get("adv_type") == "LOCATIVE":
            feats = dict(r.get("features") or {})
            feats.setdefault("adv_class", "LOC")
            r["features"] = feats

    news = [
        ("V_RESPIRA", "respirare", "V", "form:respira", "respira", "IMP", "BREATHE", None),
        ("V_OSSERVA", "osservare", "V", "form:osserva", "osserva", "IMP", "OBSERVE", None),
        ("ADV_QUI", "qui", "ADV", "form:qui", "qui", "ADV", "HERE", "LOC"),
        ("ADV_ORA", "ora", "ADV", "form:ora", "ora", "ADV", "NOW", "TEMP"),
        ("ADV_PIANO", "piano", "ADV", "form:piano", "piano", "ADV", "SOFTLY", "MANNER"),
        ("ADV_ANCORA", "ancora", "ADV", "form:ancora", "ancora", "ADV", "STILL", "TEMP"),
    ]
    for lid, lemma, pos, fid, surf, cat, sense, advc in news:
        add_lex(lid, lemma, pos)
        add_form(fid, lid, surf)
        add_sense(sense, sense, "PROP" if cat == "IMP" else ("LOC" if advc == "LOC" else ("TIME" if advc == "TEMP" else "MANNER")),
                  arity=1 if cat == "IMP" else 0, constant=(cat != "IMP"))
        fr = f"{lemma}:F_{cat}"
        add_frame(fr, lemma, cat)
        feats = {"cat": "V", "mood": "IMP", "pers": 2, "num": "Sg"} if cat == "IMP" else {"cat": "ADV", "adv_class": advc}
        # form_id may already exist under another id — resolve by surface
        existing = next((f for f in forms if f.get("surface") == surf), None)
        use_fid = existing["form_id"] if existing else fid
        add_reading({
            "reading_id": f"reading:{surf}:{'imp' if cat=='IMP' else 'adv'}:k024",
            "form_id": use_fid,
            "lemma": lemma,
            "category": cat,
            "features": feats,
            "combinatory_type": "S" if cat == "IMP" else "ADV",
            "sense_ids": [sense],
            "frame_ids": [fr],
            "status": "TESTED_IN_DOMAIN",
            "evidence_ids": ["ev:k024:imp" if cat == "IMP" else "ev:k024:adv"],
            "register": "contemplative",
        })

    # IMP reading for ascolta/cambia se manca (senza togliere V1 K0)
    for surf, lemma, sense in (("ascolta", "ascoltare", "ATTEND"), ("cambia", "cambiare", "CHANGE")):
        existing = next((f for f in forms if f.get("surface") == surf), None)
        if not existing:
            continue
        rid = f"reading:{surf}:imp:k024"
        add_sense(sense, sense, "PROP", arity=1, arg0="ENTITY")
        add_frame(f"{lemma}:F_IMP", lemma, "IMP")
        add_reading({
            "reading_id": rid,
            "form_id": existing["form_id"],
            "lemma": lemma,
            "category": "IMP",
            "features": {"cat": "V", "mood": "IMP", "pers": 2, "num": "Sg"},
            "combinatory_type": "S",
            "sense_ids": [sense],
            "frame_ids": [f"{lemma}:F_IMP"],
            "status": "TESTED_IN_DOMAIN",
            "evidence_ids": ["ev:k024:imp"],
        })

    # oggi ADV class enrich if present
    for r in readings:
        if r.get("lemma") == "oggi" and r.get("category") in {"ADV", "TEMP"}:
            feats = dict(r.get("features") or {})
            feats.setdefault("adv_class", "TEMP")
            r["features"] = feats

    write_jsonl(DATA / "LEXEMES.jsonl", lexemes)
    write_jsonl(DATA / "FORMS.jsonl", forms)
    write_jsonl(DATA / "READINGS.jsonl", readings)
    write_jsonl(DATA / "SENSES.jsonl", senses)
    write_jsonl(DATA / "FRAMES.jsonl", frames)
    write_jsonl(DATA / "EVIDENCE_REGISTRY.jsonl", evidence)

    from compose.closed_k03 import closed_fn
    from compose.closed_lex_imp import ablation
    from lexobj.loader_v3 import load_db
    from mcheck.three_valued import TRUE

    db = load_db()
    k0_ok = closed_fn(["dentro", "nasce", "quiete"]) == TRUE
    ab = ablation(db)
    report = {
        "added": added,
        "k0_s08_preserved": k0_ok,
        "ablation": ab,
        "G0_G3_FORMALLY_VALIDATED": False,
        "EDITORIALLY_APPROVED": False,
        "note": "non overwrite K0; non dichiara 552 come G0_G3",
    }
    (ROOT / "results" / "LEXDB_IMP_ADV_024.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"added": added, "k0_ok": k0_ok, "lex_closed": ab["closed_with_adv_class"]}, indent=2))
    return 0 if k0_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
