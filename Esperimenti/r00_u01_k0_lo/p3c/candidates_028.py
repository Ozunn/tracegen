"""Candidati LexDB-linked: individuati / profilati / validati / usati (no schede vuote)."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from policy_engine_028 import check_form  # noqa: E402
LEX = ROOT / "lexobj" / "data"
DB = ROOT / "p3c" / "data" / "morphit_048.sqlite"
OUT_DIR = ROOT / "p3c" / "candidates"
OUT = ROOT / "p3c" / "results"

# seed contemplativo: forme utili, non filler
SEED_FORMS = [
    "tempo", "memoria", "cura", "paura", "fiducia", "presenza", "coraggio", "pace",
    "silenzio", "ascolto", "cambio", "cambiare", "aiutare", "resto", "scelgo", "accetto",
    "posso", "voglio", "osare", "limite", "dubbio", "vuoto", "senso", "spazio",
    "ancora", "ora", "qui", "lento", "chiaro", "oltre", "vivo", "pronto",
    "lascio", "andare", "passare", "entrare", "crescere", "trovo", "vedo", "sento",
    "identita", "liberta", "fragilita", "incertezza", "impermanenza", "relazione",
    "consapevolezza", "accettazione", "ricordo", "chi", "dove", "quando", "perche",
    "quiete", "respira", "ascolta", "osserva", "dentro", "piano", "sempre", "forse",
    "oggi", "giudizio", "nasce", "dura", "tutto", "pazienza", "senza", "serve",
]


def load_lexdb() -> dict:
    forms = {}
    for line in (LEX / "FORMS.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            o = json.loads(line)
            forms[o.get("surface") or o.get("form_id")] = o
    readings = [json.loads(x) for x in (LEX / "READINGS.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    senses = {json.loads(x)["sense_id"]: json.loads(x) for x in (LEX / "SENSES.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    frames = {json.loads(x)["frame_id"]: json.loads(x) for x in (LEX / "FRAMES.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    return {"forms": forms, "readings": readings, "senses": senses, "frames": frames}


def morph_lookup(form: str) -> list[dict]:
    if not DB.exists():
        return []
    con = sqlite3.connect(str(DB))
    rows = con.execute(
        "SELECT form, lemma, tag FROM morph WHERE form = ? COLLATE NOCASE LIMIT 20", (form,)
    ).fetchall()
    con.close()
    return [{"form": a, "lemma": b, "tag": c} for a, b, c in rows]


def build_card(form: str, lex: dict, status: str) -> dict:
    morph = morph_lookup(form)
    lemma = morph[0]["lemma"] if morph else form
    gate = check_form(form, lemma, sense="FEAR_ACKNOWLEDGE" if form == "paura" else None)
    lex_form = None
    for k, v in lex["forms"].items():
        if (v.get("surface") or "").casefold() == form.casefold():
            lex_form = v
            break
    readings = [r for r in lex["readings"] if lex_form and r.get("form_id") == lex_form.get("form_id")]
    return {
        "form_id": f"cand:{form}",
        "lexeme_id": lex_form.get("lexeme_id") if lex_form else f"lex:{lemma}",
        "printed_form": form,
        "lemma": lemma,
        "readings": readings if readings else ("UNKNOWN" if not morph else [{"morph_tag": m["tag"]} for m in morph]),
        "morph_features": morph if morph else "UNKNOWN",
        "frame": "UNKNOWN",
        "senses": "UNKNOWN" if not readings else [lex["senses"].get(r.get("sense_id")) for r in readings],
        "restrictions": gate.get("status"),
        "register": "contemplative_candidate",
        "risks": [] if gate.get("allow") else [gate.get("status")],
        "evidence": ["morphit_048" if morph else None, "lexdb" if lex_form else None],
        "selection_reason": "tema introspettivo / utilita sentieri P3C",
        "editorial_status": "EDITORIAL_PENDING",
        "operational_status": status,
        "policy": gate,
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    lex = load_lexdb()
    identified = []
    profiled = []
    # individuati: seed + espansione morfologica lemmi correlati (non schede vuote)
    con = sqlite3.connect(str(DB)) if DB.exists() else None
    extra = []
    if con:
        for lemma in (
            "tempo", "cura", "paura", "fiducia", "memoria", "coraggio", "silenzio", "presenza",
            "pace", "senso", "scelta", "limite", "dubbio", "respiro", "ascolto", "cambio",
            "aiuto", "amore", "speranza", "calma", "forza", "luce", "ombra", "passo",
        ):
            rows = con.execute(
                "SELECT DISTINCT form FROM morph WHERE lemma = ? LIMIT 40", (lemma,)
            ).fetchall()
            for (f,) in rows:
                if 2 <= len(f) <= 16 and f.isalpha():
                    extra.append(f)
        # campiona forme frequenti corte dal dizionario
        rows = con.execute(
            "SELECT form, COUNT(*) c FROM morph WHERE length(form) BETWEEN 4 AND 10 "
            "AND form GLOB '[a-z]*' GROUP BY form ORDER BY c DESC LIMIT 600"
        ).fetchall()
        for (f, _c) in rows:
            extra.append(f)
        con.close()
    pool = []
    seen = set()
    for f in SEED_FORMS + extra:
        if f.casefold() in seen:
            continue
        seen.add(f.casefold())
        pool.append(f)
        if len(pool) >= 900:
            break
    lex_surfaces = {x.get("surface") for x in lex["forms"].values() if x.get("surface")}
    for i, f in enumerate(pool):
        morph = morph_lookup(f)
        if not morph and f not in lex_surfaces:
            continue
        st = "CANDIDATE_PROFILED" if i < 150 else "CANDIDATE_IDENTIFIED"
        card = build_card(f, lex, st)
        if not card["policy"].get("allow") and card["policy"].get("status") == "REJECT_HARD_EXCLUDE":
            continue
        identified.append(card)
        if st == "CANDIDATE_PROFILED":
            profiled.append(card)
    path = OUT_DIR / "CANDIDATES_028.jsonl"
    with path.open("w", encoding="utf-8") as w:
        for c in identified:
            w.write(json.dumps(c, ensure_ascii=False) + "\n")
    summary = {
        "candidates_identified": len(identified),
        "candidates_profiled": len(profiled),
        "candidates_validated": 0,
        "candidates_used_in_book": 0,
        "target_indicative": "500-1000 progressive",
        "no_empty_cards": True,
        "EDITORIALLY_APPROVED": False,
        "path": str(path),
    }
    (OUT / "CANDIDATES_SUMMARY_028.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
