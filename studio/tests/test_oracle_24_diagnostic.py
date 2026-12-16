"""Il PDF diagnostico non nasconde le porte vuote con frasi inventate."""
from __future__ import annotations

import json

import fitz

from studio.services.oracle_24_deficit import write_deficit
from studio.services.oracle_24_diagnostic import _title_lines, diagnostic_pdf


def test_deficit_asks_for_ideas_not_fillers():
    done = write_deficit()
    assert done["ok"] is True
    assert done["rows"] == 72
    assert done["wave"] == 12
    assert done["admitted"] == 0
    assert done["approved"] is False
    rows = [
        json.loads(line)
        for line in open(done["path"], encoding="utf-8")
        if line.strip()
    ]
    assert len(rows) == 72
    assert {row["porta"] for row in rows} == set("ABCDEFGHJKLMNPQRSTUVWXYZ")
    assert all(row["semantic_rule"] == "UNKNOWN" for row in rows if not (row["porta"] == "A" and row["role_index"] == 1))
    door_a_verb = next(row for row in rows if row["porta"] == "A" and row["role_index"] == 1)
    assert door_a_verb["semantic_rule"] == "A-FRAME-1"
    assert door_a_verb["measured_relation_swap_pairs"] == 23625
    assert door_a_verb["current_admitted"] == 0
    assert "confonde" in door_a_verb["negative_examples"][0]
    assert "non il verbo" in door_a_verb["form_deficit"]
    gaps = {
        row["porta"]: row["verb_without_card"]
        for row in rows
        if row.get("verb_without_card")
    }
    assert gaps == {
        "F": "ridimensiona",
        "G": "non legittima",
        "U": "può ridisegnare",
        "Z": "riesamina",
    }
    assert all(row["current_admitted"] == 0 for row in rows if row["porta"] in gaps)
    assert len(door_a_verb["snapshot_hash"]) == 64
    assert all(row["unknown_is_pass"] is False for row in rows)
    assert all(row["current_admitted"] == 0 for row in rows)
    assert all(row["requested_quota"] == 12 for row in rows)


def test_door_titles_break_on_spaces():
    title = "Identità: distinguere ciò che si vede da ciò che si è"
    lines = _title_lines("A", title)
    assert " ".join(lines) == f"A · {title}"
    assert all(not line.endswith(" ") for line in lines)
    assert len(lines) > 1


def test_diagnostic_book_has_no_invented_oracle_lines():
    done = diagnostic_pdf()
    assert done["pages"] == 100
    assert done["invented_fragments"] == 0
    assert done["ready_doors"] == 0
    assert done["approved"] is False
    with fitz.open(done["path"]) as doc:
        assert len(doc) == 100
        opening = doc[0].get_text()
        state = doc[1].get_text()
        choice = doc[4].get_text()
        door_f = doc[9].get_text()
        trace = doc[28].get_text()
        request = doc[3].get_text()
    assert "Non è il libro" in opening
    assert "ridimensiona" in state
    assert "riesamina" in state
    assert "non chiude" in state
    assert "non si sceglie" in state
    assert "1768" in request
    assert "Il massimo è 2/3" in request
    assert "L'altro conteggio fa 275/432" in request
    assert "300" in request
    assert "non è questo libro" in request
    assert "Ondata B" in request
    assert "promessa" in request
    assert "Forma riconosciuta: 7" in request
    assert "Persi: 12" in request
    assert "50%" in request
    assert "due conteggi concordano" in request
    assert "unione non è provata" in request
    assert "Porte intere: nuovi 0" in request
    assert "nuovi 607" in request
    assert "Incroci rifiutati: 607" in request
    assert "Ammessi: 0" in request
    assert "Due: 400" in request
    assert "Tre: 194" in request
    assert "Quattro: 13" in request
    assert "Porte intere: nuovi 0" in request
    assert "L'incrocio libero non è provato" in opening
    assert "NON STAMPABILE" in choice
    assert "incrocio libero" in choice
    assert "ciò che si è" in choice
    assert "ridimensiona" in door_f
    assert "Nessun numero" in choice
    assert "Nessun frammento viene stampato" in trace
    assert "La vocazione" not in trace
    assert "a volte" not in trace
