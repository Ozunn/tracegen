"""Ricostruisce dati lessicali operativi K0.3 (sensi tipizzati + letture coerenti)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "lexobj" / "data"


def main() -> int:
    forms = [json.loads(l) for l in (DATA / "FORMS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    lexemes = {json.loads(l)["lexeme_id"]: json.loads(l) for l in (DATA / "LEXEMES.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}

    # add dentro if missing
    if "LEX_DENTRO" not in lexemes:
        with (DATA / "LEXEMES.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"lexeme_id": "LEX_DENTRO", "lemma": "dentro", "language": "it", "pos_candidates": ["ADV"], "version": "k0.3", "status": "DERIVED_CANDIDATE"}, ensure_ascii=False) + "\n")
        lexemes["LEX_DENTRO"] = {"lemma": "dentro"}
    if not any(f["surface"] == "dentro" for f in forms):
        with (DATA / "FORMS.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"form_id": "form:dentro", "lexeme_id": "LEX_DENTRO", "surface": "dentro"}, ensure_ascii=False) + "\n")
        forms.append({"form_id": "form:dentro", "lexeme_id": "LEX_DENTRO", "surface": "dentro"})

    readings, frames, senses = [], [], {}

    def sense(sid, pred, rtype, **kw):
        senses[sid] = {"sense_id": sid, "predicate": pred, "result_type": rtype, **kw}

    sense("EVERYTHING", "EVERYTHING", "ENTITY", constant=True)
    sense("TODAY", "TODAY", "TIME", constant=True, scope_required="clausal")
    sense("INSIDE", "INSIDE", "LOC", constant=True, scope_required="clausal")
    sense("QUIET", "QUIET", "ENTITY", constant=True)
    sense("SILENCE", "SILENCE", "ENTITY", constant=True)
    sense("CHANGE", "CHANGE", "PROP", arity=1, arg0="ENTITY")
    sense("ARISE", "ARISE", "PROP", arity=1, arg0="ENTITY")
    sense("LAST", "LAST", "PROP", arity=1, arg0="ENTITY")
    sense("ATTEND", "ATTEND", "PROP", arity=1, arg0="ENTITY")
    sense("CARE_N", "CARE_N", "ENTITY", constant=True)
    sense("CARE_V", "HEAL", "PROP", arity=2)
    sense("DEFINITE", "DEFINITE", "ENTITY", constant=True)

    def add_frame(fid, lemma, kind="V1", args=None, valence="intransitive"):
        frames.append({"frame_id": fid, "lemma": lemma, "required_args": args or [], "frame_kind": kind, "valence": valence, "status": "TESTED_IN_DOMAIN"})

    for f in forms:
        surface, lid, fid = f["surface"], f["lexeme_id"], f["form_id"]
        lemma = lexemes.get(lid, {}).get("lemma", surface)

        if surface == "cura":
            readings += [
                {"reading_id": "reading:cura:n:sg", "form_id": fid, "lemma": "cura", "category": "N", "features": {"cat": "N", "num": "Sg", "pers": 3}, "combinatory_type": "N", "sense_ids": ["CARE_N"], "frame_ids": [], "status": "DERIVED_CANDIDATE", "evidence_ids": ["ev:k0:cura_poly"], "bare_subject_ok": False},
                {"reading_id": "reading:cura:v:ind:3sg", "form_id": fid, "lemma": "curare", "category": "V2", "features": {"cat": "V", "pers": 3, "num": "Sg"}, "combinatory_type": "(S\\NP)/NP", "sense_ids": ["CARE_V"], "frame_ids": ["curare:F_V2"], "status": "DERIVED_CANDIDATE", "evidence_ids": ["ev:k0:cura_poly"]},
            ]
            add_frame("curare:F_V2", "curare", "V2", ["OBJ"], "transitive")
            continue
        if surface == "cambia":
            readings += [
                {"reading_id": "reading:cambia:v1", "form_id": fid, "lemma": "cambiare", "category": "V1", "features": {"cat": "V", "pers": 3, "num": "Sg", "mood": "IND"}, "combinatory_type": "S\\NP", "sense_ids": ["CHANGE"], "frame_ids": ["cambiare:F_V1"], "status": "TESTED_IN_DOMAIN", "evidence_ids": ["ev:u01:V_CAMBIA"], "order_capabilities": ["SV", "VS"], "declarative": True, "unaccusative": False},
                {"reading_id": "reading:cambia:v2", "form_id": fid, "lemma": "cambiare", "category": "V2", "features": {"cat": "V", "pers": 3, "num": "Sg"}, "combinatory_type": "(S\\NP)/NP", "sense_ids": ["CHANGE"], "frame_ids": ["cambiare:F_V2"], "status": "DERIVED_CANDIDATE", "evidence_ids": ["ev:u01:V_CAMBIA"]},
            ]
            add_frame("cambiare:F_V1", "cambiare", "V1", [], "intransitive")
            add_frame("cambiare:F_V2", "cambiare", "V2", ["OBJ"], "transitive")
            continue
        if surface in {"nasce", "dura", "ascolta"} and lid.startswith("V_"):
            sense_map = {"nasce": "ARISE", "dura": "LAST", "ascolta": "ATTEND"}
            unacc = surface == "nasce"
            readings.append({
                "reading_id": f"reading:{surface}:v1", "form_id": fid, "lemma": lemma, "category": "V1",
                "features": {"cat": "V", "pers": 3, "num": "Sg", "mood": "IND"},
                "combinatory_type": "S\\NP", "sense_ids": [sense_map[surface]], "frame_ids": [f"{lemma}:F_V1"],
                "status": "TESTED_IN_DOMAIN", "evidence_ids": [f"ev:u01:{lid}"],
                "order_capabilities": ["SV", "VS"], "declarative": True, "unaccusative": unacc,
            })
            add_frame(f"{lemma}:F_V1", lemma, "V1" if not unacc else "unaccusative", [], "unaccusative" if unacc else "intransitive")
            continue
        if surface == "tutto":
            readings.append({
                "reading_id": "reading:tutto:indef", "form_id": fid, "lemma": "tutto", "category": "INDEF",
                "features": {"cat": "PRON", "num": "Sg", "pers": 3}, "combinatory_type": "NP",
                "sense_ids": ["EVERYTHING"], "frame_ids": [], "status": "TESTED_IN_DOMAIN",
                "evidence_ids": ["ev:k0:flex"], "subject_ok": True,
            })
            continue
        if surface == "oggi":
            readings.append({
                "reading_id": "reading:oggi:adv", "form_id": fid, "lemma": "oggi", "category": "ADV",
                "features": {"cat": "ADV", "adv_type": "TEMPORAL"}, "combinatory_type": "S\\S",
                "sense_ids": ["TODAY"], "frame_ids": [], "status": "TESTED_IN_DOMAIN",
                "evidence_ids": ["ev:k0:flex"], "scope": "clausal",
            })
            continue
        if surface == "dentro":
            readings.append({
                "reading_id": "reading:dentro:adv", "form_id": fid, "lemma": "dentro", "category": "ADV",
                "features": {"cat": "ADV", "adv_type": "LOCATIVE"}, "combinatory_type": "S\\S",
                "sense_ids": ["INSIDE"], "frame_ids": [], "status": "TESTED_IN_DOMAIN",
                "evidence_ids": ["ev:k0:s08"], "scope": "clausal", "role_hint": "LOC_ADV",
                "loc_domain": "mental_interior",
            })
            continue
        if surface == "quiete":
            readings.append({
                "reading_id": "reading:quiete:n:bare", "form_id": fid, "lemma": "quiete", "category": "N",
                "features": {"cat": "N", "num": "Sg", "pers": 3, "gen": "F"}, "combinatory_type": "NP",
                "sense_ids": ["QUIET"], "frame_ids": [], "status": "TESTED_IN_DOMAIN",
                "evidence_ids": ["ev:k0:s08"], "subject_ok": True, "bare_subject_ok": True,
                "register": "contemplative_bare_n", "note": "nome astratto bare NP in registro contemplativo K0",
            })
            continue
        if surface == "silenzio":
            readings.append({
                "reading_id": "reading:silenzio:n:bare", "form_id": fid, "lemma": "silenzio", "category": "N",
                "features": {"cat": "N", "num": "Sg", "pers": 3}, "combinatory_type": "NP",
                "sense_ids": ["SILENCE"], "frame_ids": [], "status": "DERIVED_CANDIDATE",
                "evidence_ids": ["ev:k0:s08"], "subject_ok": True, "bare_subject_ok": True,
                "register": "contemplative_bare_n",
            })
            continue
        cats = lexemes.get(lid, {}).get("pos_candidates", ["X"])
        cat0 = cats[0]
        ctype = {"DET": "NP/N", "N": "N", "A": "N\\N", "NEG": "S/S", "COP": "(S\\NP)/A", "V2": "(S\\NP)/NP", "V1": "S\\NP"}.get(cat0)
        readings.append({
            "reading_id": f"reading:{surface}:0", "form_id": fid, "lemma": lemma, "category": cat0,
            "features": {"cat": cat0}, "combinatory_type": ctype, "sense_ids": [], "frame_ids": [],
            "status": "DERIVED_CANDIDATE", "evidence_ids": [],
        })

    # ensure evidence ids exist
    ev = [
        {"evidence_id": "ev:k0:flex", "kind": "domain"},
        {"evidence_id": "ev:k0:cura_poly", "kind": "polysemy"},
        {"evidence_id": "ev:k0:s08", "kind": "source", "source_id": "U01-S08"},
        {"evidence_id": "ev:u01:V_CAMBIA", "kind": "vocab"},
        {"evidence_id": "ev:u01:V_NASCE", "kind": "vocab"},
        {"evidence_id": "ev:u01:V_DURA", "kind": "vocab"},
        {"evidence_id": "ev:u01:V_ASCOLTA", "kind": "vocab"},
        {"evidence_id": "ev:u01:V_CURA", "kind": "vocab"},
    ]
    rules = [
        {"rule_id": "R_FLEX_INDEF_V1_ADV", "version": "k0.3", "typed_input": ["INDEF", "V1", "ADV"], "order": "LICENSED_PERMS", "status": "TESTED_IN_DOMAIN"},
        {"rule_id": "R_LOC_UNACC_N", "version": "k0.3", "typed_input": ["LOC_ADV", "V1", "N"], "order": "LICENSED_PERMS", "status": "TESTED_IN_DOMAIN", "source_link": "U01-S08", "note": "nascere inaccusativo + nome astratto bare + locativo interno"},
    ]

    (DATA / "READINGS.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in readings) + "\n", encoding="utf-8")
    fmap = {f["frame_id"]: f for f in frames}
    (DATA / "FRAMES.jsonl").write_text("\n".join(json.dumps(f, ensure_ascii=False) for f in fmap.values()) + "\n", encoding="utf-8")
    (DATA / "SENSES.jsonl").write_text("\n".join(json.dumps(s, ensure_ascii=False) for s in senses.values()) + "\n", encoding="utf-8")
    (DATA / "EVIDENCE_REGISTRY.jsonl").write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in ev) + "\n", encoding="utf-8")
    (DATA / "RULES.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rules) + "\n", encoding="utf-8")
    print(json.dumps({"readings": len(readings), "frames": len(fmap), "senses": len(senses), "has_dentro": any(r.get("lemma") == "dentro" for r in readings), "has_quiete": any(r.get("lemma") == "quiete" for r in readings)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
