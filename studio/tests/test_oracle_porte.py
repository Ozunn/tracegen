"""REV.C: una frase, tre porte, temi nascosti, fixture del supervisore."""
from __future__ import annotations

import json
from pathlib import Path

from studio.services import oracle_porte as P
from studio.services import oracle_porte_print as PrintP
from studio.services.book_service import current_hash
from studio.services.project_store import project_path


def test_one_sentence_and_fixtures():
    before = current_hash()
    project = project_path().read_bytes()
    done = P.proof()
    assert done["ok"] is True
    assert done["readings"] == 160
    assert done["intents"]["RIFLESSIONE"] == 128
    assert done["intents"]["CONSIGLIO"] == 32
    assert done["advice_share"] == 0.2
    assert done["fixtures"]["ok"] is True
    assert done["semantic_auto"] is False
    assert done["philosophy_certified"] is False
    assert done["family_rule_adopted"] is False
    assert done["tpas_unknown"] == 0
    reading = P.read_local("A", 1, 1, 1)
    assert reading["text"] == "La pazienza rivela un limite."
    assert "\n" not in reading["text"]
    assert "tema" not in P.choice_page("A")["plain"].casefold()
    assert P.choice_page("F")["authored"] is False
    assert P.choice_page("I")["ok"] is False
    assert done["diversity"]["target_300_forms"] is False
    assert done["diversity"]["max_words_on_text_page"] < 300
    assert done["worst"]
    assert current_hash() == before
    assert project_path().read_bytes() == project


def test_pdf_hides_theme_and_keeps_empty_doors():
    before = current_hash()
    written = PrintP.write_book()
    assert written["ok"] is True
    assert written["pages"] == 100
    manifest = json.loads(Path(written["manifest"]).read_text(encoding="utf-8"))
    assert [item["kind"] for item in manifest].count("choice") == 24
    assert [item["kind"] for item in manifest].count("text") == 72
    assert sum(1 for item in manifest if item["kind"] == "choice" and item["authored"]) == 3
    assert all("theme" not in item for item in manifest)
    text = [item for item in manifest if item["kind"] == "text" and item["letter"] == "A"]
    assert [item["ids"] for item in text] == [[1, 2, 3, 4], [1, 2, 3, 4], [1, 2, 3, 4]]
    assert current_hash() == before
