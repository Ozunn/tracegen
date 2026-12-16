"""Collegamento fonte autentica → nucleo K0 (LO-03)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
U01_SOURCES = ROOT / "fixtures" / "SOURCES_U01.jsonl"
if not U01_SOURCES.exists():
    U01_SOURCES = ROOT.parent / "r00_u01_microuniverso" / "data" / "SOURCES_U01.jsonl"


def main() -> int:
    sources = []
    if U01_SOURCES.exists():
        for line in U01_SOURCES.read_text(encoding="utf-8").splitlines():
            if line.strip():
                sources.append(json.loads(line))

    # Fix U01-S09 hash: hash del testo esatto usato
    s09 = next((s for s in sources if s.get("source_id") == "U01-S09"), None)
    text_s09 = "il cielo dura eterno"
    hash_s09 = hashlib.sha256(text_s09.encode("utf-8")).hexdigest()
    extract = "il cielo dura"
    hash_extract = hashlib.sha256(extract.encode("utf-8")).hexdigest()

    concept = {
        "concept_id": "K0-C01",
        "source_id": "U01-S06",
        "source_text": next((s["text_it"] for s in sources if s["source_id"] == "U01-S06"), ""),
        "interpretation_id": "K0-I01",
        "formal_representation": "CHANGE(EVERYTHING)",
        "natural_language_explanation": "Cio che e' abituale nella mente diventa inclinazione: tutto cambia (nel tempo presente).",
        "reformulation": "tutto cambia oggi",
        "preserved": ["trasformazione", "totalita_del_cambiamento"],
        "not_preserved": ["frequenza_del_pensiero", "monaco", "mente_esplicita"],
        "status": "PARTIAL_INTERPRETATION",
        "kernel_link": "R_FLEX multiset {tutto,cambia,oggi}",
        "pipeline_level_claim": "B_KERNEL_PASS candidate; C_SOURCE_PIPELINE_PASS = PARTIAL (perdite semantiche dichiarate)",
    }

    # alternate: Tagore impermanence U01-S05
    concept2 = {
        "concept_id": "K0-C02",
        "source_id": "U01-S05",
        "formal_representation": "NOT(FEAR(INSTANT))",
        "reformulation_attempt": "NOT_REPRESENTABLE_IN_K0_FLEX",
        "missing": ["negazione", "paura", "istante", "voce_eterno"],
        "status": "NOT_REPRESENTABLE_IN_K0",
    }

    report = {
        "U01-S09_hash_correction": {
            "text_exact": text_s09,
            "sha256_text": hash_s09,
            "previous_file_hash_note": "hash precedente riferiva al capitolo OCR intero; qui hash del testo esatto dell'estratto dichiarato",
            "extract_used": extract,
            "sha256_extract": hash_extract,
            "status": "CORRECTED_RECORD",
        },
        "primary": concept,
        "secondary": concept2,
        "sources_preserved_count": len(sources),
        "note": "K0 non risolve tutti e dieci i concetti U01",
    }
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "CONCEPT_LIBRARY_K0.jsonl").write_text(
        json.dumps(concept, ensure_ascii=False) + "\n" + json.dumps(concept2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (ROOT / "results" / "SOURCE_TO_BOOK_REPORT.md").write_text(
        "# SOURCE_TO_BOOK_REPORT\n\n"
        f"Fonte primaria: {concept['source_id']}\n\n"
        f"Formula: `{concept['formal_representation']}`\n\n"
        f"Riformulazione nucleo: **{concept['reformulation']}**\n\n"
        f"Preservati: {concept['preserved']}\n\n"
        f"Non preservati: {concept['not_preserved']}\n\n"
        f"Status: {concept['status']}\n\n"
        f"U01-S09 hash testo: `{hash_s09}`\n",
        encoding="utf-8",
    )
    (ROOT / "results" / "SOURCE_K0.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"primary": concept["reformulation"], "s09_hash": hash_s09}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
