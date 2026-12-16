"""Importa VOCABULARY_U01 in Lexical Objects (letture separate, no flatten)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
U01 = ROOT / "fixtures" / "VOCABULARY_U01.jsonl"
if not U01.exists():
    U01 = ROOT.parent / "r00_u01_microuniverso" / "data" / "VOCABULARY_U01.jsonl"


def main() -> int:
    lexemes, forms, readings, frames, senses, evidence = [], [], [], [], [], []
    if not U01.exists():
        raise SystemExit(f"missing {U01}")
    for line in U01.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        lid = row["lexeme_id"]
        lemma = row["lemma"]
        lexemes.append({
            "lexeme_id": lid,
            "lemma": lemma,
            "language": "it",
            "pos_candidates": row.get("syntactic_categories", []),
            "version": "k0.1",
            "status": "DERIVED_CANDIDATE",
            "source": "VOCABULARY_U01",
        })
        for surface in row.get("printed_forms", []):
            fid = f"form:{surface}"
            forms.append({
                "form_id": fid,
                "lexeme_id": lid,
                "surface": surface,
                "normalized_lookup": surface.casefold(),
            })
            for i, morph in enumerate(row.get("morphological_analyses", [{}])):
                rid = f"reading:{surface}:{i}"
                cats = row.get("syntactic_categories", [])
                # una lettura per analisi; non mischiare feature di letture diverse
                comb = None
                if "DET" in cats:
                    comb = "NP/N"
                elif "N" in cats:
                    comb = "N"
                elif "V1" in cats and "V2" not in cats:
                    comb = "S\\NP"
                elif "V2" in cats:
                    comb = "(S\\NP)/NP"
                elif "A" in cats:
                    comb = "N\\N"
                elif "NEG" in cats:
                    comb = "S/S"
                elif "COP" in cats:
                    comb = "(S\\NP)/A"
                elif "PREP_ART" in cats or "PREP" in cats:
                    comb = "(NP\\NP)/NP" if "PREP" in cats else "PP/N"
                readings.append({
                    "reading_id": rid,
                    "form_id": fid,
                    "category": cats[0] if cats else "UNKNOWN",
                    "features": morph,
                    "combinatory_type": comb,
                    "sense_ids": row.get("semantic_senses", []),
                    "frame_ids": row.get("supported_frames", []),
                    "status": "DERIVED_CANDIDATE",
                    "evidence_ids": [f"ev:u01:{lid}"],
                })
        for fr in row.get("supported_frames", []):
            frames.append({
                "frame_id": f"{lemma}:{fr}",
                "lemma": lemma,
                "required_args": [] if fr == "F_V1" else ["OBJ"] if fr in {"F_V2", "F_BECOME"} else ["PRED"],
                "status": "DERIVED_CANDIDATE",
            })
        for s in row.get("semantic_senses", []):
            senses.append({"sense_id": s, "lexeme_id": lid, "status": "DERIVED_CANDIDATE"})
        evidence.append({
            "evidence_id": f"ev:u01:{lid}",
            "source": str(U01.as_posix()),
            "method": "import_vocabulary_u01",
            "license": "internal_derived",
            "status": "IMPORTED",
        })

    # K0 flex family extras
    extras = [
        ("LEX_TUTTO", "tutto", ["tutto"], [{"cat": "PRON"}], ["INDEF"], "NP", "EVERYTHING"),
        ("LEX_OGGI", "oggi", ["oggi"], [{"cat": "ADV"}], ["ADV"], "S\\S", "TODAY"),
    ]
    for lid, lemma, surfs, morphs, cats, comb, sense in extras:
        lexemes.append({"lexeme_id": lid, "lemma": lemma, "language": "it", "pos_candidates": cats, "version": "k0.1", "status": "DERIVED_CANDIDATE"})
        for surface in surfs:
            fid = f"form:{surface}"
            forms.append({"form_id": fid, "lexeme_id": lid, "surface": surface, "normalized_lookup": surface})
            readings.append({
                "reading_id": f"reading:{surface}:0",
                "form_id": fid,
                "category": cats[0],
                "features": morphs[0],
                "combinatory_type": comb,
                "sense_ids": [sense],
                "frame_ids": [],
                "status": "DERIVED_CANDIDATE",
                "evidence_ids": ["ev:k0:flex"],
            })
        senses.append({"sense_id": sense, "lexeme_id": lid, "status": "DERIVED_CANDIDATE"})
    evidence.append({"evidence_id": "ev:k0:flex", "source": "K0_flex_hypothesis", "method": "editorial_candidate", "status": "DERIVED_CANDIDATE"})

    out = ROOT / "lexobj" / "data"
    out.mkdir(exist_ok=True)
    for name, rows in [
        ("LEXEMES.jsonl", lexemes),
        ("FORMS.jsonl", forms),
        ("READINGS.jsonl", readings),
        ("FRAMES.jsonl", frames),
        ("SENSES.jsonl", senses),
        ("EVIDENCE_REGISTRY.jsonl", evidence),
    ]:
        (out / name).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")

    # cura multifunction explicit
    cura = {
        "form_id": "form:cura",
        "surface": "cura",
        "readings_demo": [
            {"id": "cura:n:sg", "lemma": "cura", "pos": "N", "features": {"gender": "F", "number": "SG"}, "type": "N", "status": "DERIVED_CANDIDATE"},
            {"id": "curare:v:ind:3sg", "lemma": "curare", "pos": "V", "features": {"person": 3, "number": "SG"}, "type": "(S\\NP)/NP", "status": "DERIVED_CANDIDATE"},
            {"id": "curare:v:imp:2sg", "lemma": "curare", "pos": "V", "features": {"person": 2, "mood": "IMP"}, "type": None, "status": "UNKNOWN"},
        ],
    }
    (out / "CURA_POLYSEMY.json").write_text(json.dumps(cura, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"lexemes": len(lexemes), "forms": len(forms), "readings": len(readings)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
