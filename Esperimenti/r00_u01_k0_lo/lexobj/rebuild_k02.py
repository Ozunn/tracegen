"""Ricostruisce letture coerenti K0.2 (cura polisemia; cambia V1/V2 distinti)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "lexobj" / "data"


def main() -> int:
    forms = [json.loads(l) for l in (DATA / "FORMS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    lexemes = {json.loads(l)["lexeme_id"]: json.loads(l) for l in (DATA / "LEXEMES.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    # rebuild from forms with coherent readings
    readings = []
    frames = []
    senses = []
    sense_seen = set()

    def add_sense(sid, lid):
        if (sid, lid) in sense_seen:
            return
        sense_seen.add((sid, lid))
        senses.append({"sense_id": sid, "lexeme_id": lid, "status": "DERIVED_CANDIDATE", "identity_rule": "shared_ok_if_same_id"})

    for f in forms:
        surface = f["surface"]
        lid = f["lexeme_id"]
        lemma = lexemes.get(lid, {}).get("lemma", surface)
        fid = f["form_id"]

        if surface == "cura":
            readings.append({
                "reading_id": "reading:cura:n:sg", "form_id": fid, "lemma": "cura", "category": "N",
                "features": {"cat": "N", "gen": "F", "num": "Sg"}, "combinatory_type": "N",
                "sense_ids": ["CARE_N"], "frame_ids": [], "status": "DERIVED_CANDIDATE",
                "evidence_ids": ["ev:u01:V_CURA", "ev:k0:cura_poly"],
            })
            readings.append({
                "reading_id": "reading:cura:v:ind:3sg", "form_id": fid, "lemma": "curare", "category": "V2",
                "features": {"cat": "V", "pers": 3, "num": "Sg", "mood": "IND", "tense": "Pres"},
                "combinatory_type": "(S\\NP)/NP", "sense_ids": ["CARE_V"], "frame_ids": ["curare:F_V2"],
                "status": "DERIVED_CANDIDATE", "evidence_ids": ["ev:u01:V_CURA", "ev:k0:cura_poly"],
            })
            readings.append({
                "reading_id": "reading:cura:v:imp:2sg", "form_id": fid, "lemma": "curare", "category": "V",
                "features": {"cat": "V", "pers": 2, "num": "Sg", "mood": "IMP"},
                "combinatory_type": None, "sense_ids": ["CARE_V"], "frame_ids": [],
                "status": "UNKNOWN", "evidence_ids": ["ev:k0:cura_poly"],
            })
            frames.append({"frame_id": "curare:F_V2", "lemma": "curare", "required_args": ["OBJ"], "status": "DERIVED_CANDIDATE"})
            add_sense("CARE_N", lid)
            add_sense("CARE_V", lid)
            continue

        if surface == "cambia":
            readings.append({
                "reading_id": "reading:cambia:v1", "form_id": fid, "lemma": "cambiare", "category": "V1",
                "features": {"cat": "V", "pers": 3, "num": "Sg", "mood": "IND", "tense": "Pres"},
                "combinatory_type": "S\\NP", "sense_ids": ["CHANGE"], "frame_ids": ["cambiare:F_V1"],
                "status": "TESTED_IN_DOMAIN", "evidence_ids": ["ev:u01:V_CAMBIA"],
                "order_capabilities": ["SV", "VS"], "declarative": True,
            })
            readings.append({
                "reading_id": "reading:cambia:v2", "form_id": fid, "lemma": "cambiare", "category": "V2",
                "features": {"cat": "V", "pers": 3, "num": "Sg", "mood": "IND", "tense": "Pres"},
                "combinatory_type": "(S\\NP)/NP", "sense_ids": ["CHANGE"], "frame_ids": ["cambiare:F_V2"],
                "status": "DERIVED_CANDIDATE", "evidence_ids": ["ev:u01:V_CAMBIA"],
            })
            frames.append({"frame_id": "cambiare:F_V1", "lemma": "cambiare", "required_args": [], "status": "TESTED_IN_DOMAIN"})
            frames.append({"frame_id": "cambiare:F_V2", "lemma": "cambiare", "required_args": ["OBJ"], "status": "DERIVED_CANDIDATE"})
            add_sense("CHANGE", lid)
            continue

        if surface in {"nasce", "dura", "ascolta"} and lid.startswith("V_"):
            sense = {"nasce": "ARISE", "dura": "LAST", "ascolta": "ATTEND"}[surface]
            readings.append({
                "reading_id": f"reading:{surface}:v1", "form_id": fid, "lemma": lemma, "category": "V1",
                "features": {"cat": "V", "pers": 3, "num": "Sg", "mood": "IND", "tense": "Pres"},
                "combinatory_type": "S\\NP", "sense_ids": [sense], "frame_ids": [f"{lemma}:F_V1"],
                "status": "TESTED_IN_DOMAIN" if surface in {"nasce", "dura"} else "DERIVED_CANDIDATE",
                "evidence_ids": [f"ev:u01:{lid}"],
                "order_capabilities": ["SV", "VS"], "declarative": True,
            })
            frames.append({"frame_id": f"{lemma}:F_V1", "lemma": lemma, "required_args": [], "status": "TESTED_IN_DOMAIN"})
            add_sense(sense, lid)
            continue

        if surface == "tutto":
            readings.append({
                "reading_id": "reading:tutto:indef", "form_id": fid, "lemma": "tutto", "category": "INDEF",
                "features": {"cat": "PRON", "num": "Sg", "pers": 3}, "combinatory_type": "NP",
                "sense_ids": ["EVERYTHING"], "frame_ids": [], "status": "TESTED_IN_DOMAIN",
                "evidence_ids": ["ev:k0:flex"], "subject_ok": True,
            })
            add_sense("EVERYTHING", lid)
            continue

        if surface == "oggi":
            readings.append({
                "reading_id": "reading:oggi:adv", "form_id": fid, "lemma": "oggi", "category": "ADV",
                "features": {"cat": "ADV", "adv_type": "TEMPORAL"}, "combinatory_type": "S\\S",
                "sense_ids": ["TODAY"], "frame_ids": [], "status": "TESTED_IN_DOMAIN",
                "evidence_ids": ["ev:k0:flex"], "scope": "clausal",
            })
            add_sense("TODAY", lid)
            continue

        # generic from previous category heuristics
        cats = lexemes.get(lid, {}).get("pos_candidates", ["X"])
        cat0 = cats[0]
        ctype = None
        if cat0 == "DET":
            ctype = "NP/N"
        elif cat0 == "N":
            ctype = "N"
        elif cat0 == "A":
            ctype = "N\\N"
        elif cat0 == "NEG":
            ctype = "S/S"
        elif cat0 == "COP":
            ctype = "(S\\NP)/A"
        elif cat0 == "V2":
            ctype = "(S\\NP)/NP"
        elif cat0 == "V1":
            ctype = "S\\NP"
        readings.append({
            "reading_id": f"reading:{surface}:0", "form_id": fid, "lemma": lemma, "category": cat0,
            "features": {"cat": cat0}, "combinatory_type": ctype, "sense_ids": [], "frame_ids": [],
            "status": "DERIVED_CANDIDATE", "evidence_ids": [f"ev:u01:{lid}"],
        })

    # DEFINITE shared sense identity
    for det in ("DET_IL", "DET_LO", "DET_LA"):
        add_sense("DEFINITE", det)

    (DATA / "READINGS.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in readings) + "\n", encoding="utf-8")
    # merge frames unique
    fmap = {f["frame_id"]: f for f in frames}
    (DATA / "FRAMES.jsonl").write_text("\n".join(json.dumps(f, ensure_ascii=False) for f in fmap.values()) + "\n", encoding="utf-8")
    (DATA / "SENSES.jsonl").write_text("\n".join(json.dumps(s, ensure_ascii=False) for s in senses) + "\n", encoding="utf-8")
    print(json.dumps({"readings": len(readings), "cura": sum(1 for r in readings if r["form_id"] == "form:cura"), "cambia": sum(1 for r in readings if "cambia" in r["reading_id"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
