"""Profilazione integrale: TUTTE le candidate, letture multiple, stati espliciti."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "p3c"))

from lexmath.catalog_load import candidate_formulations, editorial_library  # noqa: E402
from lexmath.math_profiles import profiles_for_catalog  # noqa: E402
from lexmath.property_status import (  # noqa: E402
    KNOWN, UNKNOWN, NOT_APPLICABLE, VALIDATED, prop, card_validation,
)

DB = ROOT / "p3c" / "data" / "morphit_048.sqlite"
LEX = ROOT / "lexobj" / "data"
CAND = ROOT / "p3c" / "candidates"
CURA = LEX / "CURA_POLYSEMY.json"

# proprieta' linguistiche obbligatorie per uso operativo all-start
REQUIRED_OPS = [
    "form", "lemma", "letture", "policy_allow", "is_valid_start_catalog",
]


def load_lex_indexes() -> dict:
    forms = {}
    for line in (LEX / "FORMS.jsonl").read_text(encoding="utf-8").splitlines() if (LEX / "FORMS.jsonl").exists() else []:
        if not line.strip():
            continue
        o = json.loads(line)
        forms[(o.get("surface") or "").casefold()] = o
    readings = [json.loads(x) for x in (LEX / "READINGS.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] if (LEX / "READINGS.jsonl").exists() else []
    senses = {json.loads(x)["sense_id"]: json.loads(x) for x in (LEX / "SENSES.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()} if (LEX / "SENSES.jsonl").exists() else {}
    frames = {json.loads(x)["frame_id"]: json.loads(x) for x in (LEX / "FRAMES.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()} if (LEX / "FRAMES.jsonl").exists() else {}
    return {"forms": forms, "readings": readings, "senses": senses, "frames": frames}


def morph_all_readings(form: str, con) -> list[dict]:
    if not con:
        return []
    rows = con.execute(
        "SELECT lemma, tag FROM morph WHERE form=? COLLATE NOCASE LIMIT 40", (form,)
    ).fetchall()
    out = []
    seen = set()
    for lemma, tag in rows:
        key = (lemma, tag)
        if key in seen:
            continue
        seen.add(key)
        out.append({
            "lemma": lemma,
            "tag": tag,
            "category_hint": _tag_category(tag),
            "source": "morphit_048",
            "status": KNOWN,
        })
    return out


def _tag_category(tag: str) -> str:
    t = (tag or "").upper()
    if t.startswith("NOUN") or t.startswith("VER:IMP") or "VER:" in t:
        if "VER:IMPR" in t or "IMPR+" in t:
            return "VERBO_IMPERATIVO"
        if t.startswith("VER:"):
            return "VERBO"
        if t.startswith("NOUN"):
            return "SOSTANTIVO"
    if t.startswith("ADJ"):
        return "AGGETTIVO"
    if t.startswith("ADV"):
        return "AVVERBIO"
    if t.startswith("PRE") or t.startswith("DET") or t.startswith("PRO"):
        return "CHIUSO"
    return "ALTRO"


def candidate_pool() -> list[str]:
    """Patrimonio B: candidati 028 + forme catalogo editoriale (non solo frasi)."""
    seen = set()
    out = []
    path = CAND / "CANDIDATES_028.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            o = json.loads(line)
            f = (o.get("printed_form") or o.get("form") or "").strip()
            if f and f.casefold() not in seen:
                seen.add(f.casefold())
                out.append(f)
    for s in candidate_formulations(True):
        for w in s:
            if w.casefold() not in seen:
                seen.add(w.casefold())
                out.append(w)
    for th in editorial_library():
        for w in (th.get("forms") or []):
            if w.casefold() not in seen:
                seen.add(w.casefold())
                out.append(w)
    return out


def profile_one(form: str, con, lex: dict, math_card: dict | None, starts: set[str]) -> dict:
    from policy_engine_028 import check_form  # noqa: WPS433

    morph = morph_all_readings(form, con)
    # LexDB letture multiple se presenti
    lf = lex["forms"].get(form.casefold())
    lex_readings = []
    if lf:
        lex_readings = [r for r in lex["readings"] if r.get("form_id") == lf.get("form_id")]
    # demo polisemia cura se disponibile
    if form.casefold() == "cura" and CURA.exists():
        demo = json.loads(CURA.read_text(encoding="utf-8")).get("readings_demo") or []
        for d in demo:
            morph.append({
                "lemma": d.get("lemma"),
                "tag": d.get("pos"),
                "category_hint": d.get("pos"),
                "features": d.get("features"),
                "source": "CURA_POLYSEMY.json",
                "status": d.get("status") if d.get("status") in {KNOWN, UNKNOWN, VALIDATED} else KNOWN,
                "demo_id": d.get("id"),
            })
    lemma = morph[0]["lemma"] if morph else None
    gate = check_form(form, lemma)
    sense_ids = []
    frame_ids = []
    for r in lex_readings:
        sense_ids.extend(r.get("sense_ids") or [])
        frame_ids.extend(r.get("frame_ids") or [])
    senses = [lex["senses"].get(sid) for sid in sense_ids if lex["senses"].get(sid)]
    frames = [lex["frames"].get(fid) for fid in frame_ids if lex["frames"].get(fid)]

    # unire letture: Morph-it + LexDB (non ridurre a una)
    letture = []
    for m in morph:
        letture.append({"kind": "morph", **m})
    for r in lex_readings:
        letture.append({"kind": "lexdb", **r, "status": KNOWN})

    card = {
        "form": prop(form, validated=True),
        "lemma": prop(lemma),
        "letture": prop(letture if letture else None),
        "n_letture": len(letture),
        "morfologia_tags": prop([m.get("tag") for m in morph] if morph else None),
        "accordi": prop(None),  # non inventare
        "frame_pertinenti": prop(frames if frames else None),
        "sensi_pertinenti": prop(senses if senses else None),
        "restrizioni": prop(gate.get("status")),
        "registro": prop("UNKNOWN"),
        "lunghezza_tipografica": prop(len(form), validated=True),
        "familiarita": prop(None),
        "policy_allow": prop(bool(gate.get("allow")), validated=True),
        "policy_detail": gate,
        "is_valid_start_catalog": prop(form in starts, validated=True),
        "math_catalog": math_card or None,
        "evidenze": [x for x in [
            "morphit_048" if morph else None,
            "lexdb" if lf else None,
            "CURA_POLYSEMY" if form.casefold() == "cura" and CURA.exists() else None,
        ] if x],
        "invented": False,
        "tpas": prop(None, na=True),
        "gf_runtime": prop(None, na=True),
    }
    val = card_validation(REQUIRED_OPS, {
        "form": card["form"],
        "lemma": card["lemma"],
        "letture": card["letture"],
        "policy_allow": card["policy_allow"],
        "is_valid_start_catalog": card["is_valid_start_catalog"],
    })
    # VALIDATED solo se policy ok + lemma KNOWN + almeno 1 lettura + complete
    validated = (
        val["complete_for_validation"]
        and card["lemma"]["status"] == KNOWN
        and card["letture"]["status"] == KNOWN
        and card["policy_allow"]["value"] is True
    )
    card["validation"] = val
    card["validated_word"] = validated
    card["profile_status"] = VALIDATED if validated else (KNOWN if letture else UNKNOWN)
    return card


def profile_all_candidates() -> dict:
    pool = candidate_pool()
    sentences = candidate_formulations(True)
    math = profiles_for_catalog(sentences)
    starts = set(math["starts"])
    lex = load_lex_indexes()
    con = sqlite3.connect(str(DB)) if DB.exists() else None
    cards = {}
    for form in pool:
        cards[form] = profile_one(form, con, lex, math["cards"].get(form), starts)
    if con:
        con.close()
    validated_n = sum(1 for c in cards.values() if c.get("validated_word"))
    unknown_props = 0
    readings_n = 0
    frames_n = 0
    senses_n = 0
    for c in cards.values():
        readings_n += c.get("n_letture") or 0
        for key in c:
            cell = c[key]
            if isinstance(cell, dict) and cell.get("status") == UNKNOWN:
                unknown_props += 1
        fr = c.get("frame_pertinenti") or {}
        se = c.get("sensi_pertinenti") or {}
        if fr.get("status") == KNOWN and isinstance(fr.get("value"), list):
            frames_n += len(fr["value"])
        if se.get("status") == KNOWN and isinstance(se.get("value"), list):
            senses_n += len(se["value"])
    dict_forms = 0
    if DB.exists():
        con = sqlite3.connect(str(DB))
        dict_forms = con.execute("SELECT COUNT(DISTINCT form) FROM morph").fetchone()[0]
        con.close()
    return {
        "candidates_n": len(pool),
        "profiled_n": len(cards),
        "validated_n": validated_n,
        "dictionary_forms_n": dict_forms,
        "readings_n": readings_n,
        "frames_pertinenti_n": frames_n,
        "senses_n": senses_n,
        "unknown_properties_n": unknown_props,
        "operative_words_n": sum(
            1 for c in cards.values()
            if c.get("validated_word") and (c.get("is_valid_start_catalog") or {}).get("value")
        ),
        "cards": cards,
        "REQUIRED_OPS": REQUIRED_OPS,
        "NOTE": "100% candidate hanno scheda; VALIDATED solo se proprieta obbligatorie note",
        "ALL_START_REQUIREMENT": True,
    }
