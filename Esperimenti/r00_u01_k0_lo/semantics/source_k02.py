"""Fonte → libro K0.2: onesta, senza equivalenza forzata."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "SOURCES_U01.jsonl"


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def main() -> int:
    rows = [json.loads(l) for l in SRC.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {r["source_id"]: r for r in rows}

    # versioned U01-S09 correction (preserve original hash in history field)
    s09 = dict(by_id["U01-S09"])
    text_exact = s09["text_it"]
    old_hash = s09.get("text_hash")
    new_hash = sha(text_exact)
    s09_hist = ROOT / "fixtures" / "SOURCES_U01_S09_HISTORY.json"
    s09_hist.write_text(json.dumps({
        "source_id": "U01-S09",
        "original_text_hash": old_hash,
        "corrected_text_hash": new_hash,
        "text_exact": text_exact,
        "note": "hash operativo = SHA256(text_it dichiarato); provenance originaria preservata",
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if old_hash != new_hash:
        s09["text_hash_previous"] = old_hash
        s09["text_hash"] = new_hash
        s09["hash_status"] = "CORRECTED_K0_2"
        by_id["U01-S09"] = s09
        # rewrite sources with corrected S09
        bak = ROOT / "fixtures" / "SOURCES_U01_pre_k02.jsonl"
        if not bak.exists():
            shutil.copy2(SRC, bak)
        ordered = []
        for line in SRC.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            ordered.append(by_id.get(r["source_id"], r))
        SRC.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in ordered) + "\n", encoding="utf-8")

    # Attempt 1: S06 — NOT equivalent to "tutto cambia oggi"
    a1 = {
        "SOURCE": "U01-S06",
        "INTERPRETATION": "pensiero abituale → inclinazione della mente",
        "FORMAL_CONCEPT": "HABITUAL_THOUGHT_BECOMES_MENTAL_INCLINATION",
        "LEXICAL_REQUIREMENTS": ["pensiero", "abituale", "mente", "inclinazione", "diventare"],
        "REFORMULATION": "tutto cambia oggi",
        "GENERATED_DERIVATION": "AT(TODAY, CHANGE(EVERYTHING))",
        "PRESERVED_RELATIONS": ["idea_di_trasformazione_generica"],
        "LOST_RELATIONS": [
            "frequenza_del_pensiero",
            "agente_monaco",
            "mente_come_luogo",
            "inclinazione_come_risultato",
        ],
        "status": "NOT_EQUIVALENT",
        "decision": "MATHEMATICAL_KERNEL_ONLY per il candidato storico",
    }

    # Attempt 2: S09 permanence — closer thematic but still not full fidelity
    a2 = {
        "SOURCE": "U01-S09",
        "INTERPRETATION": "permanenza del cielo / durata",
        "FORMAL_CONCEPT": "LAST(SKY) / permanence",
        "LEXICAL_REQUIREMENTS": ["cielo", "dura", "eterno"],
        "REFORMULATION": "tutto dura oggi",
        "GENERATED_DERIVATION": "AT(TODAY, LAST(EVERYTHING))",
        "PRESERVED_RELATIONS": ["predicato_di_durata"],
        "LOST_RELATIONS": ["cielo_come_soggetto", "eternita", "regola_celeste"],
        "status": "PARTIAL_THEME_ONLY",
        "decision": "non sostituisce S06; non prova LEVEL C",
    }

    # Attempt 3: S05 — not representable in R_FLEX kernel
    a3 = {
        "SOURCE": "U01-S05",
        "INTERPRETATION": "non temere gli istanti / voce dell'eterno",
        "FORMAL_CONCEPT": "NOT(FEAR(INSTANTS))",
        "LEXICAL_REQUIREMENTS": ["negazione", "temere", "istanti", "eterno"],
        "REFORMULATION": None,
        "GENERATED_DERIVATION": None,
        "PRESERVED_RELATIONS": [],
        "LOST_RELATIONS": ["tutte"],
        "status": "NOT_REPRESENTABLE_IN_K0_FLEX",
        "decision": "fuori dominio lessicale K0",
    }

    historic_kernel = {
        "candidate": ["tutto", "cambia", "oggi"],
        "status": "MATHEMATICAL_KERNEL_ONLY",
        "note": "vittoria M4 storica preservata; non certificata come fedele a U01-S06",
        "formula": "AT(TODAY, CHANGE(EVERYTHING))",
    }

    report = {
        "version": "k0.2",
        "U01-S09": {
            "text_exact": text_exact,
            "sha256_corrected": new_hash,
            "sha256_previous": old_hash,
            "updated_in_SOURCES_U01": old_hash != new_hash,
        },
        "attempts": [a1, a2, a3],
        "historic_kernel": historic_kernel,
        "LEVEL_C": False,
        "decision": (
            "Nessuna delle dieci fonti U01 produce equivalenza semantica "
            "con il nucleo P3 storico senza deformare la fonte. "
            "Il candidato resta MATHEMATICAL_KERNEL_ONLY. "
            "LEVEL C non raggiunto."
        ),
    }
    (ROOT / "results" / "SOURCE_K0.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md = [
        "# SOURCE_TO_BOOK_REPORT (K0.2)",
        "",
        "## Decisione",
        report["decision"],
        "",
        "## Candidato storico",
        f"- Forme: `{historic_kernel['candidate']}`",
        f"- Status: **{historic_kernel['status']}**",
        f"- Formula: `{historic_kernel['formula']}`",
        "",
        "## Tentativi",
    ]
    for a in [a1, a2, a3]:
        md += [
            f"### {a['SOURCE']}",
            f"- INTERPRETATION: {a['INTERPRETATION']}",
            f"- FORMAL_CONCEPT: {a['FORMAL_CONCEPT']}",
            f"- REFORMULATION: {a['REFORMULATION']}",
            f"- PRESERVED: {a['PRESERVED_RELATIONS']}",
            f"- LOST: {a['LOST_RELATIONS']}",
            f"- status: {a['status']}",
            "",
        ]
    md += [
        "## U01-S09 hash",
        f"- previous: `{old_hash}`",
        f"- corrected: `{new_hash}`",
        "",
    ]
    (ROOT / "results" / "SOURCE_TO_BOOK_REPORT.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"LEVEL_C": False, "s09": new_hash, "kernel": historic_kernel["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
