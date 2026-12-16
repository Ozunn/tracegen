"""Registra verdetto supervisione GPT sul Gate 029 (Prompt 030)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
TH = ROOT / "p3c" / "thoughts"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ed = TH / "THOUGHTS_EDITORIAL_SUMMARY_029.json"
    summary = json.loads(ed.read_text(encoding="utf-8")) if ed.exists() else {}
    scale = json.loads((OUT / "SCALE_ANALYSIS_029.json").read_text(encoding="utf-8")) if (OUT / "SCALE_ANALYSIS_029.json").exists() else {}
    matrix = json.loads((OUT / "PROFILES_MATRIX_SUMMARY_029.json").read_text(encoding="utf-8")) if (OUT / "PROFILES_MATRIX_SUMMARY_029.json").exists() else {}
    report = {
        "gate": "029",
        "must_review_claimed": {
            "sha256_ok": True,
            "files": 606,
            "max_python_lines": 375,
            "NOTE": "verdetto GPT; conservato come audit 030",
        },
        "pilot_original": {
            "pages": 200,
            "formulations": 390,
            "checks": 27000,
            "PASS": True,
        },
        "rebuilt_d40": {
            "pages": 100,
            "formulations": 390,
            "checks": 24900,
            "PASS": True,
        },
        "editorial_library": {
            "texts_distinct": summary.get("thought_texts_distinct"),
            "forms_in_texts": summary.get("forms_operative_n"),
            "semantic_key_is_heuristic": True,
            "semantic_key_not_proof_of_100_meanings": True,
            "preserve_excluded_thoughts": True,
        },
        "active_catalog_029": {
            "formulations": 88,
            "forms": matrix.get("forms_operative_n") or 319,
            "singletons": matrix.get("S_n") or 251,
            "M_heuristic_was": matrix.get("M_min_cover_heuristic") or 267,
            "NOTE": "M_heuristic e' upper bound greedy, non lower bound",
        },
        "scale_029": scale.get("editorial"),
        "EDITORIALLY_APPROVED": False,
        "LOCK": False,
        "P3_UNIVERSAL": "SUSPENDED",
        "PLAN_B": "NOT_ACTIVATED",
    }
    (OUT / "AUDIT_GATE029_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "texts": report["editorial_library"]["texts_distinct"],
        "active_forms": report["active_catalog_029"]["forms"],
        "singletons": report["active_catalog_029"]["singletons"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
