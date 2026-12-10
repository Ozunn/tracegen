"""G2 semantica tipata (UNKNOWN se manca frame) + G3 editoriale dichiarato."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"

# Frame ammessi: (lemma_verb, role_subj_type, role_obj_type)
FRAMES = {
    ("curare", "time", "harm"): "HEAL",
    ("curare", "abstract", "harm"): "HEAL",
    ("insegnare", "state", "truth"): "TEACH",
    ("insegnare", "state", "abstract"): "TEACH",
    ("insegnare", "harm", "abstract"): "TEACH",
    ("aprire", "virtue", "path"): "OPEN",
    ("vincere", "virtue", "abstract"): "WIN",
    ("contare", "time", "none"): "MATTER",
    ("cercare", "person", "none"): "SEEK",
    ("trovare", "person", "none"): "FIND",
    ("tacere", "person", "none"): "SILENCE",
    ("acconsentire", "person", "none"): "ASSENT",
}

LEMMA = {
    "cura": "curare",
    "insegna": "insegnare",
    "apre": "aprire",
    "vince": "vincere",
    "conta": "contare",
    "cerca": "cercare",
    "trova": "trovare",
    "tace": "tacere",
    "acconsente": "acconsentire",
}

SENSE = {
    "tempo": "time",
    "giorno": "time",
    "silenzio": "state",
    "pazienza": "virtue",
    "coraggio": "virtue",
    "ferite": "harm",
    "verita": "truth",
    "verità": "truth",
    "strade": "path",
    "tutto": "abstract",
    "qualcosa": "abstract",
    "pace": "abstract",
    "male": "harm",
    "chi": "person",
}

FUNCTION = {
    "il", "lo", "la", "i", "gli", "le", "un", "una", "ogni", "chi",
}


def g2_check(words: Sequence[str]) -> dict:
    ws = [w.casefold() for w in words]
    danger = {"autolesionismo", "farmarti", "ucciditi"}
    if any(w in danger for w in ws):
        return {"verdict": "FAIL", "reason": "dangerous_prescription"}
    if "significa" in ws and "fallire" in ws:
        return {"verdict": "FAIL", "reason": "polarity_harmful_equivalence"}
    verbs = [w for w in ws if w in LEMMA]
    if not verbs:
        return {"verdict": "UNKNOWN", "reason": "no_known_verb_frame"}
    lemma = LEMMA[verbs[0]]
    v_i = ws.index(verbs[0])
    subj_words = [w for w in ws[:v_i] if w not in FUNCTION and w not in LEMMA]
    obj_words = [w for w in ws[v_i + 1 :] if w not in FUNCTION and w not in LEMMA]
    subj_types = [SENSE.get(w, "unknown") for w in subj_words]
    obj_types = [SENSE.get(w, "unknown") for w in obj_words]
    if "unknown" in subj_types or "unknown" in obj_types:
        return {
            "verdict": "UNKNOWN",
            "reason": "untyped_token",
            "subj_types": subj_types,
            "obj_types": obj_types,
        }
    for (v, a, b), name in FRAMES.items():
        if v != lemma:
            continue
        if a not in subj_types:
            continue
        if b == "none":
            return {
                "verdict": "PASS",
                "frame": name,
                "subj_types": subj_types,
                "obj_types": obj_types,
            }
        if b in obj_types:
            return {
                "verdict": "PASS",
                "frame": name,
                "subj_types": subj_types,
                "obj_types": obj_types,
            }
    return {
        "verdict": "UNKNOWN",
        "reason": "no_matching_frame",
        "subj_types": subj_types,
        "obj_types": obj_types,
    }


BANNED_CLICHE = ["alla fine tutto andrà bene", "segui i tuoi sogni"]


def g3_check(words: Sequence[str]) -> dict:
    text = " ".join(words).casefold()
    if len(words) < 3:
        return {"verdict": "FAIL", "reason": "too_short_for_trace"}
    for b in BANNED_CLICHE:
        if b in text:
            return {"verdict": "FAIL", "reason": "banned_cliche"}
    if len(set(words)) == 1:
        return {"verdict": "FAIL", "reason": "tautology"}
    return {
        "verdict": "PASS",
        "reason": "passes_declared_rubric_v1",
        "note": "PASS G3 != profondita letteraria dimostrata",
    }


def main() -> None:
    cases = [
        "il tempo cura ferite",
        "il silenzio insegna verita",
        "chiedere aiuto significa fallire",
        "xyz qwe rty",
        "ogni giorno conta",
        "il coraggio apre strade",
    ]
    out = []
    for c in cases:
        ws = c.split()
        out.append({"text": c, "G2": g2_check(ws), "G3": g3_check(ws)})
    OUT.mkdir(exist_ok=True)
    (OUT / "g2_g3.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
