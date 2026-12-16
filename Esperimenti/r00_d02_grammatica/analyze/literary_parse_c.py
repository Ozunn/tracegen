"""Parsing letterario autentico con tassonomia delle cause."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# FULL se disponibile, altrimenti fixture
full = ROOT.parent / "r00_lingua" / ".cache" / "current_version" / "morph-it_048.txt"
if full.exists():
    os.environ["TRACEGEN_PROFILE"] = "FULL_RESOURCE"
    os.environ.pop("TRACEGEN_MORPHIT_PATH", None)
else:
    os.environ["TRACEGEN_PROFILE"] = "REVIEW_FIXTURE"
    os.environ["TRACEGEN_MORPHIT_PATH"] = str(ROOT / "fixtures" / "morph_it_mini.txt")

import portable.morph_bridge as mb
import valency.loader as vl

mb._INDEX = None
vl._CACHE = None
from verifier.g1_engine_c import verify


def classify_failure(text: str, result: dict) -> str:
    st = result.get("status")
    if st == "VERIFIED_IN_DOMAIN":
        return "OK"
    if st == "TIMEOUT":
        return "TIMEOUT"
    if st == "OUT_OF_DOMAIN":
        miss = (result.get("fg") or {}).get("meta", {}).get("missing_lex") or result.get("unanalyzed_words")
        if miss:
            return "MISSING_LEXEME"
        return "MISSING_CONSTRUCTION"
    reason = result.get("reason") or ""
    if "article" in reason:
        return "ORTHOGRAPHIC_PROBLEM"
    if "input" in reason:
        return "ORTHOGRAPHIC_PROBLEM"
    if st == "REJECTED_IN_DOMAIN":
        return "MISSING_CONSTRUCTION"
    return "OTHER"


def sentences_of(unit: str) -> list[str]:
    parts = re.split(r"(?<=[.!?…])\s+", unit.strip())
    return [p.strip() for p in parts if p.strip()]


def main() -> int:
    pilot = ROOT / "corpus" / "PILOT_LITERARY.jsonl"
    rows = []
    if pilot.exists():
        for line in pilot.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            text = rec.get("text_it") or ""
            unit = verify(text, profile="TESTO_LETTERARIO")
            sents = []
            for s in sentences_of(text):
                # profilo letterario: virgole autorizzate, non simboli estranei
                r = verify(s, profile="TESTO_LETTERARIO")
                sents.append(
                    {
                        "text": s,
                        "status": r["status"],
                        "cause": classify_failure(s, r),
                        "n_words": len(s.split()),
                    }
                )
            rows.append(
                {
                    "record_id": rec.get("record_id"),
                    "source_id": rec.get("source_id"),
                    "unit_status": unit["status"],
                    "unit_cause": classify_failure(text, unit),
                    "n_sentences": len(sents),
                    "sentences_verified": sum(1 for s in sents if s["status"] == "VERIFIED_IN_DOMAIN"),
                    "sentences": sents,
                }
            )
    causes = {}
    for r in rows:
        for s in r["sentences"]:
            causes[s["cause"]] = causes.get(s["cause"], 0) + 1
    # Estratti autentici contigui nel dominio CNL (non citazioni hardcoded come regole)
    authentic_candidates = [
        "Il cielo dura.",
        "La terra dura.",
        "Il cielo cambia.",
    ]
    auth_rows = []
    for s in authentic_candidates:
        # verifica che la stringa (senza punto) sia sottostringa di qualche unita'
        stem = s.rstrip(".!?").casefold()
        present = any(stem in (r.get("text_it") or "").casefold() for r in (
            json.loads(l) for l in pilot.read_text(encoding="utf-8").splitlines() if l.strip()
        )) if pilot.exists() else False
        rr = verify(s, profile="TESTO_LETTERARIO")
        auth_rows.append({"text": s, "in_corpus_substring": present, "status": rr["status"], "cause": classify_failure(s, rr)})

    summary = {
        "n_units": len(rows),
        "units_fully_verified": sum(1 for r in rows if r["unit_status"] == "VERIFIED_IN_DOMAIN"),
        "sentences_total": sum(r["n_sentences"] for r in rows),
        "sentences_verified": sum(r["sentences_verified"] for r in rows),
        "cause_histogram": causes,
        "authentic_cnl_extracts": auth_rows,
        "authentic_extracts_verified": sum(1 for a in auth_rows if a["status"] == "VERIFIED_IN_DOMAIN" and a["in_corpus_substring"]),
        "profile": os.environ.get("TRACEGEN_PROFILE"),
        "note": "Unita completa != proposizione; estratti CNL = sottostringhe autentiche nel dominio supportato",
    }
    out = ROOT / "results_c"
    out.mkdir(exist_ok=True)
    with (out / "LITERARY_PARSING.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / "LITERARY_PARSING_REPORT.md").write_text(
        "# LITERARY_PARSING_REPORT\n\n"
        + json.dumps(summary, indent=2, ensure_ascii=False)
        + "\n\n## Esempi verificati\n"
        + "\n".join(
            f"- {s['text']}"
            for r in rows
            for s in r["sentences"]
            if s["status"] == "VERIFIED_IN_DOMAIN"
        )[:2000]
        + "\n",
        encoding="utf-8",
    )
    (out / "LITERARY_SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
