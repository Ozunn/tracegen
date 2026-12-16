"""I semi entrano in elenco come pensieri interi, non come materiale già valido."""
from __future__ import annotations

import json

from studio.services.oracle_24_library import stage_seeds


def test_seventy_two_seeds_are_listed_and_not_approved():
    done = stage_seeds()
    assert done["ok"] is True
    assert done["records"] == 72
    assert done["broken_joins"] == 0
    assert done["reflections"] == 57
    assert done["advice"] == 15
    assert done["approved"] is False
    assert done["book_ready"] is False
    assert done["into_project"] is False
    rows = [json.loads(line) for line in open(done["path"], encoding="utf-8") if line.strip()]
    assert len(rows) == 72
    assert all(row["approved"] is False for row in rows)
    assert all(row["book_ready"] is False for row in rows)
    assert all(row["parent_ids"] == [] for row in rows)
    assert all(row["source_sentence"] is None for row in rows)
    assert all(row["record_kind"] == "SEED_WHOLE" for row in rows)
    assert rows[0]["text"] == "La reputazione non coincide con la nostra storia."
    assert done["cards_ready"] is True
    assert done["card_present"] == 42
    assert done["card_absent"] == 4
    assert done["middle_not_predicate"] == 26
    assert done["semantic_pass"] == 0
    assert done["card_is_pass"] is False
    assert done["object_untyped"] == 27
    assert done["type_not_covering"] == 9
    assert done["type_name_shared"] == 6
    assert done["semantic_pass"] == 0
    assert done["anything_is_pass"] is False
    assert done["approved"] is False
    assert len(done["type_examples"]) == 3
    assert done["verbs_without_card"] == [
        "ridimensiona",
        "non legittima",
        "può ridisegnare",
        "riesamina",
    ]
