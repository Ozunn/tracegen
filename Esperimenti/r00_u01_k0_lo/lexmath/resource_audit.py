"""Audit risorse linguistiche realmente usate (non solo citate)."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT.parents[1]


def _exists(p: Path) -> bool:
    return p.exists()


def audit_resources() -> dict:
    morph_db = ROOT / "p3c" / "data" / "morphit_048.sqlite"
    morph_man = ROOT / "p3c" / "data" / "MORPHIT_MANIFEST.json"
    lex = ROOT / "lexobj" / "data"
    gf_pgf = TRACE / "Esperimenti" / "r00_d02_grammatica" / "gf" / "TracegenGram.pgf"
    gf_ita = TRACE / "Esperimenti" / "r00_d02_grammatica" / "gf" / "TracegenGramIta.gf"
    gf_rgl = TRACE / "Esperimenti" / "r00_lingua" / "gf" / "rgl" / "gf-rgl-20260403"
    tpas_frames = ROOT / "data" / "tpas" / "tpas_s00_frames.json"
    tpas_hits = list(TRACE.glob("**/tpas*/**"))[:3] + list(TRACE.glob("**/T-PAS*/**"))[:3]

    morph_n = 0
    if morph_db.exists():
        con = sqlite3.connect(str(morph_db))
        morph_n = con.execute("SELECT COUNT(DISTINCT form) FROM morph").fetchone()[0]
        con.close()

    lex_counts = {}
    for name in ("FORMS.jsonl", "READINGS.jsonl", "SENSES.jsonl", "FRAMES.jsonl", "LEXEMES.jsonl"):
        p = lex / name
        lex_counts[name] = sum(1 for x in p.read_text(encoding="utf-8").splitlines() if x.strip()) if p.exists() else 0

    return {
        "Morph-it!": {
            "integrated": _exists(morph_db),
            "files": [str(morph_db.relative_to(TRACE)) if morph_db.exists() else None,
                      str(morph_man.relative_to(TRACE)) if morph_man.exists() else None],
            "properties_imported": ["form", "lemma", "tag (letture multiple)"],
            "modules": ["lexmath/linguistic_profiles.py", "lexmath/integral_profile.py"],
            "integration_tests": ["lexmath/tests_integral_addendum.py"],
            "limits": "morfologia; non semantica completa",
            "license": "CC BY-SA 2.0 / note LGPL (vedi MORPHIT_MANIFEST)",
            "distinct_forms": morph_n,
        },
        "LexDB": {
            "integrated": (lex / "FORMS.jsonl").exists(),
            "files": [f"Esperimenti/r00_u01_k0_lo/lexobj/data/{k}" for k, v in lex_counts.items() if v],
            "properties_imported": ["form_id", "readings", "senses", "frames", "features"],
            "modules": ["lexmath/integral_profile.py", "app/adapters/data_access.py"],
            "integration_tests": ["lexmath/tests_integral_addendum.py"],
            "limits": f"copertura LexDB piccola: forms={lex_counts.get('FORMS.jsonl')}",
            "license": "progetto Tracegen",
            "counts": lex_counts,
        },
        "GF_RGL": {
            "integrated": _exists(gf_pgf) and _exists(gf_ita),
            "files": [
                str(gf_pgf.relative_to(TRACE)) if gf_pgf.exists() else None,
                str(gf_ita.relative_to(TRACE)) if gf_ita.exists() else None,
                str(gf_rgl.relative_to(TRACE)) if gf_rgl.exists() else None,
            ],
            "properties_imported": [
                "evidenza costruzione grammatica (linearize/parse D02)",
                "non runtime GF nel motore pagine 030",
            ],
            "modules": ["lexmath/bidirectional.py", "lexmath/resource_audit.py"],
            "integration_tests": ["lexmath/tests_integral_addendum.py::test_gf_evidence_declared"],
            "limits": "PGF D02 presente; non usato come oracolo di fattibilita libro",
            "license": "GF/RGL (vedi docs D02)",
            "runtime_in_page_solver": False,
        },
        "T-PAS": {
            "integrated": tpas_frames.exists(),
            "files": [str(tpas_frames)] if tpas_frames.exists() else [],
            "properties_imported": [
                "pattern_string",
                "object_semtypes",
                "allows_nominal_object",
            ],
            "modules": [
                "symbolic/tpas_valence.py",
                "symbolic/fetch_tpas_https.py",
                "symbolic/verify_trace.py",
            ],
            "integration_tests": ["symbolic/tests_s00.py::test_tpas_https_subset_loaded"],
            "limits": "subset 3 lemmi S00; non ontologia completa; no LOCK",
            "license": "CC BY 3.0",
            "secure_download": (
                "https://tpas.sketchengine.eu/tpas.cgi/download_archive?corpname=tpas"
            ),
            "NOTE": "ENGINE_CONNECTED subset S00 via HTTPS Sketch Engine",
            "local_hits_n": len(tpas_hits),
        },
    }


def write_audit(out: Path) -> dict:
    data = audit_resources()
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return data
