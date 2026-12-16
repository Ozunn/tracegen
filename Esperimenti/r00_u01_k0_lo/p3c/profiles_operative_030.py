"""Profili operativi delle forme del catalogo attivo (Morph-it + LexDB)."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from p3c_core_030 import build_successors, catalog_stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
CAND = ROOT / "p3c" / "candidates"
DB = ROOT / "p3c" / "data" / "morphit_048.sqlite"
LEX = ROOT / "lexobj" / "data"
EDITORIAL = ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl"
POL = ROOT / "p3c" / "policy"


def load_active():
    rows = []
    for line in EDITORIAL.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        fr = tuple(o.get("forms") or [])
        if len(fr) >= 3 and len(set(fr)) == len(fr):
            rows.append(fr)
    return rows


def morph(form: str, con) -> list[dict]:
    if not con:
        return []
    cur = con.execute("SELECT lemma, tag FROM morph WHERE form=? COLLATE NOCASE LIMIT 30", (form,))
    return [{"lemma": a, "tag": b} for a, b in cur.fetchall()]


def lex_form_rows(form: str) -> list[dict]:
    path = LEX / "FORMS.jsonl"
    if not path.exists():
        return []
    out = []
    target = form.casefold()
    for x in path.read_text(encoding="utf-8").splitlines():
        if not x.strip():
            continue
        o = json.loads(x)
        surf = (o.get("form") or o.get("surface") or "").casefold()
        if surf == target:
            out.append(o)
    return out


def classify(card: dict) -> str:
    if card.get("complete"):
        return "OPERATIVE"
    if card.get("morph_n") and card.get("frame") != "UNKNOWN":
        return "VALIDATED"
    if card.get("morph_n"):
        return "PARTIAL"
    return "PROFILED" if card.get("morph_n") == 0 and card.get("combinatorial_directions") else "PARTIAL"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    CAND.mkdir(parents=True, exist_ok=True)
    sentences = load_active()
    st = catalog_stats(sentences)
    nxt, closed = build_successors(sentences)
    con = sqlite3.connect(str(DB)) if DB.exists() else None
    # horizon incoherence: max len vs declared 8
    max_len = max((len(s) for s in sentences), default=0)
    long_n = sum(1 for s in sentences if len(s) > 8)

    cards = []
    counts = {"OPERATIVE": 0, "VALIDATED": 0, "PARTIAL": 0, "PROFILED": 0}
    for form in st["forms"]:
        m = morph(form, con)
        lf = lex_form_rows(form)
        frames, senses = [], []
        # readings via LexDB if linked
        readings_path = LEX / "READINGS.jsonl"
        # non confondere FORMS con READINGS: solo se form_id match
        form_ids = {r.get("form_id") for r in lf if r.get("form_id")}
        if readings_path.exists() and form_ids:
            for line in readings_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                o = json.loads(line)
                if o.get("form_id") in form_ids:
                    frames.extend(o.get("frame_ids") or [])
                    senses.extend(o.get("sense_ids") or [])
        frame = frames if frames else "UNKNOWN"
        sense = senses if senses else "UNKNOWN"
        card = {
            "form": form,
            "morph_readings": m,
            "morph_n": len(m),
            "morph_n_is_not_frequency": True,
            "lex_forms": lf[:5],
            "frame": frame,
            "senses": sense,
            "policy": {"status": "NOT_RUN"},
            "combinatorial_directions": sorted(nxt.get((form,), set())),
            "is_start": form in set(st["starts"]),
            "is_singleton": form in set(st["S_singletons"]),
            "complete": bool(m) and frame != "UNKNOWN" and sense != "UNKNOWN",
        }
        card["profile_state"] = classify(card)
        counts[card["profile_state"]] = counts.get(card["profile_state"], 0) + 1
        cards.append(card)
    if con:
        con.close()

    (CAND / "PROFILES_OPERATIVE_030.jsonl").write_text(
        "\n".join(json.dumps(c, ensure_ascii=False) for c in cards) + "\n", encoding="utf-8"
    )
    report = {
        "forms_n": len(cards),
        "counts": counts,
        "complete_n": sum(1 for c in cards if c["complete"]),
        "horizon_declared_legacy": 8,
        "max_formulation_len": max_len,
        "formulations_longer_than_8": long_n,
        "horizon_fix": (
            f"horizon operativo consigliato >= {max_len}" if max_len > 8 else "ok"
        ),
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "PROFILES_OPERATIVE_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
