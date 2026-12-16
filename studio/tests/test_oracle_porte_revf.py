"""REV.F: ogni incrocio della porta A, non una prova sintetica."""
from __future__ import annotations

import json
from pathlib import Path

from studio.services.oracle_porte_context import analyze
from studio.services.oracle_porte_revf_check import verify


def test_the_noun_group_is_not_a_predicate():
    ricordo = analyze("Il ricordo")
    volto = analyze("Il volto")
    assert ricordo["function"] == "nominal"
    assert volto["function"] == "nominal"
    assert "ricordo" in ricordo["blocked_verbs"]
    assert "volto" in volto["blocked_verbs"]
    bare = analyze("ricordo")
    assert bare["function"] == "ambiguous"


def test_every_crossing_of_the_frozen_snapshot():
    done = verify()
    assert done["ok"], done
    assert done["distinct_equals_product"] is True
    assert done["formal"]["FORMAL_FAIL"] == 0
    assert done["formal"]["FORMAL_UNKNOWN"] == 0
    assert done["semantic"]["SEMANTIC_FAIL"] == 0
    assert done["admitted"] == done["product"]
    assert done["product"] == 42 * 18 * 29
    assert all(size <= 100 for size in done["sizes"])
    assert done["approved"] is False
    assert done["philosophy_certified"] is False
    assert done["pdf_extracted"] is False
    assert done["diversity"]["target_300_words"] is False
    assert done["morph"]["forms"] > 0
    blocked = {row["text"] for row in done["counterexamples"]}
    assert "Un dubbio sincero Il volto le nostre priorità." in blocked


def test_pdf_prints_that_same_snapshot():
    import fitz

    from studio.services.oracle_porte_revd_print import write_book
    from studio.services.oracle_porte_revf import bank

    written = write_book()
    assert written["pages"] == 100
    manifest = json.loads(Path("Esperimenti/oracolo_porte/stampa/revf_page_manifest.json").read_text(encoding="utf-8"))
    pages = {
        (row["letter"], row["role"]): int(row["page"])
        for row in manifest
        if row.get("kind") == "text"
    }
    doc = fitz.open(written["path"])
    try:
        square = doc[pages[("A", "SQUARE")] - 1].get_text()
        triangle = doc[pages[("A", "TRIANGLE")] - 1].get_text()
        circle = doc[pages[("A", "CIRCLE")] - 1].get_text()
    finally:
        doc.close()
    assert "Il volto" in square
    assert "Il ricordo" in square
    assert "Il volto" not in triangle
    assert "Il ricordo" not in triangle
    for row in bank("TRIANGLE"):
        assert row["text"] in triangle
    for row in bank("CIRCLE"):
        assert row["text"] in circle
    for row in bank("SQUARE"):
        assert row["text"] in square
