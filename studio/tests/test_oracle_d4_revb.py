"""Pilota Rev.B. La famiglia non è adottata. D4 resta intero."""
from __future__ import annotations

import json
from pathlib import Path

from studio.services import oracle_d4_revb as B
from studio.services import oracle_d4_revb_cards as Cards
from studio.services import oracle_d4_revb_print as PrintB
from studio.services.book_service import current_hash
from studio.services.project_store import project_path


def test_local_product_and_cross_not_banned():
    before = current_hash()
    project = project_path().read_bytes()
    done = B.proof()
    assert done["ok"] is True
    assert done["fragments"] == 75
    assert done["local_choices"] == 625
    assert done["intents"] == {"RIFLESSIONE": 500, "CONSIGLIO": 125}
    assert done["global_paths_same_budget"] == 15625
    assert done["cross_family_paths"] == 15000
    assert done["distinct_words"] < 2000
    assert done["shell_count"] == 5
    assert done["family_rule_adopted"] is False
    assert any(row.get("status") == "CORRECTED_GRAMMAR" for row in B.load()["rows"])
    assert all("non presuppone" not in row["text"] for row in B.load()["rows"])
    fixed = B.read_local("B", 1, 5, 1)
    assert fixed["legal"] is True and "non obbliga a" in fixed["text"]
    got = B.read_local("A", 1, 1, 1)
    assert got["legal"] is True
    assert got["text"].startswith("L")
    assert B.read_local("F", 1, 1, 1)["reason"] == "non_scritta"
    page = B.choice_page("A")
    assert page["authored"] is True
    assert sorted(int(item) for item in page["zones"][0]["ids"]) == [1, 2, 3, 4, 5]
    assert B.choice_page("F")["authored"] is False
    plan = B.page_plan()
    assert plan["pages"] == 100 and plan["sum_ok"] is True
    assert len(plan["letters"]) == 24 and "I" not in plan["letters"] and "O" not in plan["letters"]
    cost = B.consultation()
    assert cost["preventive"]["page_turns"] == 4
    assert cost["sequential"]["page_turns"] == 6
    assert cost["annotation_required"] is False
    cross = B.cross_examples()
    assert cross["all_cross_declared_invalid"] is False
    assert current_hash() == before
    assert project_path().read_bytes() == project


def test_diversity_gap_and_cards():
    found = B.diversity_against_d4()
    assert found["goal_reached"] is False
    assert found["pilot_forms"] < found["d4_forms"]
    assert found["pilot_mattr50"] is not None
    cards = Cards.summarize()
    assert cards["forms"] > 40
    assert cards["philosophy"] == "NON_CERTIFICATA"
    assert cards["observed"] + cards["unknown"] == cards["forms"]


def test_map_pdf_and_geometry():
    before = current_hash()
    written = PrintB.write_book()
    assert written["ok"] is True
    assert written["pages"] == 100
    manifest = json.loads(Path(written["manifest"]).read_text(encoding="utf-8"))
    assert [item["kind"] for item in manifest].count("choice") == 24
    assert [item["kind"] for item in manifest].count("text") == 72
    choice_a = next(item for item in manifest if item["kind"] == "choice" and item["letter"] == "A")
    assert sorted(choice_a["ids"]["SQUARE"]) == [1, 2, 3, 4, 5]
    text_a = next(item for item in manifest if item["kind"] == "text" and item["letter"] == "A" and item["role"] == "SQUARE")
    assert text_a["ids"] == [1, 2, 3, 4, 5]
    assert text_a["words"] < 300
    empty = next(item for item in manifest if item["kind"] == "text" and item["letter"] == "F")
    assert empty["words"] == 0
    sizes = written["geometry"]["sizes"]
    assert [row["font_pt"] for row in sizes] == [10.5, 10.0, 9.5]
    assert all(row["diagnostic_only"] for row in sizes)
    assert current_hash() == before
