"""Lo scambio di un pensiero non conserva gli incroci. Il totale non basta."""
import json
from pathlib import Path

from studio.services.oracle_24_shuffle import apply_allowed, exchange_proof, shuffle_report


def test_exchange_keeps_the_count_and_loses_thoughts():
    done = exchange_proof()
    assert done["initial"] == 16
    assert done["final"] == 16
    assert done["preserved"] == 4
    assert done["introduced"] == 12
    assert done["unreachable"] == 12
    assert done["same_total"] is True
    assert done["heritage_kept"] is False
    assert done["path_count_adopted"] is False
    assert done["book_ready"] is False


def test_whole_thoughts_keep_text_and_do_not_open(tmp_path: Path):
    store = tmp_path / "mescolamento.json"
    before = shuffle_report("show", path=store)
    assert before["moved"] == 0
    assert before["release"]["preserved"] == 72
    assert before["release"]["introduced"] > 0
    assert before["release"]["unreachable"] == 0
    assert before["release_accepted"] is False
    mixed = shuffle_report("mix", intensity=1, seed=7, path=store)
    other = tmp_path / "altra.json"
    again = shuffle_report("mix", intensity=1, seed=7, path=other)
    assert mixed["moved"] == 1
    assert mixed["before"]["introduced"] > 0
    assert mixed["after"]["introduced"] != mixed["before"]["introduced"]
    assert mixed["distinct_texts"] == 72
    assert again["samples"] == mixed["samples"]
    sample = mixed["samples"][0]
    assert sample["physical"] != sample["editorial"]
    assert sample["compatibility"] == "SCONOSCIUTO"
    assert len(sample["coordinates"]) == 3
    assert sample["coordinates"][0]["door"] == sample["physical"]
    assert sample["id"]
    assert sample["text"]
    assert len(sample["fragments"]) == 3
    undone = shuffle_report("undo", path=store)
    assert undone["moved"] == 0
    shuffle_report("mix", intensity=3, seed=7, path=store)
    restored = shuffle_report("restore", path=store)
    assert restored["moved"] == 0
    assert restored["approved"] is False
    official = shuffle_report("official", path=tmp_path / "ufficiale.json")
    assert official["moved"] == 72
    doors = {row["letter"]: row for row in official["doors"]}
    assert len(doors) == 24
    assert sum(row["count"] for row in official["doors"]) == 72
    assert all(row["ready"] is False and row["state"] == "diagnostica" for row in official["doors"])
    assert "C" in doors["B"]["origins"] and "R" in doors["B"]["origins"]
    assert before["doors"][0]["origins"] == ["A", "A", "A"]
    assert before["doors"][1]["ids"] == before["doors"][1]["before_ids"]
    assert doors["B"]["ids"] != doors["B"]["before_ids"]
    assert len(doors["B"]["before_ids"]) == 3
    assert len(doors["B"]["ids"]) == 5
    assert "Q" in doors["B"]["origins"]
    short = [row["letter"] for row in official["doors"] if row["count"] == 2]
    wide = [row["letter"] for row in official["doors"] if row["count"] > 3]
    assert short == ["N", "R", "W"]
    assert wide == ["B", "J", "L", "T"]
    assert doors["P"]["count"] == 1
    assert short[0] in official["size_note"]
    assert "P" in official["size_note"] and "B" in official["size_note"]
    assert "stessi pensieri" in before["size_note"]
    assert official["intensity"] == 100
    assert official["stale"] is False
    assert official["balance"][1].startswith("Proposta: spostati 72")
    assert any(line.startswith("Pezzo ripetuto") for line in official["balance"])
    kept = shuffle_report("show", path=tmp_path / "ufficiale.json")
    assert kept["moved"] == 72
    back = shuffle_report("undo", path=tmp_path / "ufficiale.json")
    assert back["moved"] == 0
    assert back["balance"][1].startswith("Proposta: spostati 72")
    assert "stessi pensieri" in back["size_note"]
    saved = json.loads((tmp_path / "ufficiale.json").read_text(encoding="utf-8"))
    saved["fingerprint"] = "cambiato"
    saved["placement"] = {key: "Z" for key in saved["placement"]}
    (tmp_path / "ufficiale.json").write_text(json.dumps(saved), encoding="utf-8")
    rejected = shuffle_report("show", path=tmp_path / "ufficiale.json")
    assert rejected["stale"] is True
    assert rejected["moved"] == 0
    assert official["rights_blocked"] is False
    assert official["thoughts_removed"] == 0
    assert "diritti" in official["stamp_note"]
    assert official["pdf_replaced"] is False
    assert "100 pagine" in official["pdf_note"]
    assert back["pdf_replaced"] is False
    assert "non è stato sostituito" in back["pdf_note"]


def test_cancel_and_restart_leave_the_pdf_unchanged(tmp_path: Path):
    from studio.services.oracle_24_mixpub import publication

    pdf = tmp_path / "libro.pdf"
    pdf.write_bytes(b"%PDF-1.4\n" + b"0" * 40)
    original = pdf.read_bytes()
    cancelled = publication("undo", False, pdf)
    restarted = publication("official", True, pdf)
    again = publication("official", True, pdf)
    assert pdf.read_bytes() == original
    assert cancelled["pdf_replaced"] is False
    assert restarted["pdf_replaced"] is False
    assert again["pdf_replaced"] is False
    assert "non è stato sostituito" in cancelled["note"]


def test_changed_rights_stop_the_move_and_keep_the_thought(tmp_path: Path, monkeypatch):
    from studio.services import oracle_24_shuffle as shuffle

    kept = [{"id": "a", "text": "t", "rights": "REVIEW_REQUIRED", "lock": ""}]
    blocked = [{"id": "a", "text": "t", "rights": "RIGHTS_BLOCK", "lock": ""}]
    locked = [{"id": "a", "text": "t", "rights": "REVIEW_REQUIRED", "lock": "LOCK"}]
    assert apply_allowed(kept) is True
    assert apply_allowed(blocked) is False
    assert apply_allowed([{"id": "a", "text": "t", "rights": "RIGHTS_UNKNOWN", "lock": ""}]) is False
    assert apply_allowed(locked) is False
    assert shuffle._fingerprint(kept) != shuffle._fingerprint(blocked)
    real = shuffle._thoughts()
    monkeypatch.setattr(shuffle, "_thoughts", lambda: [dict(item, rights="RIGHTS_BLOCK") for item in real])
    refused = shuffle_report("official", path=tmp_path / "blocco.json")
    assert refused["rights_blocked"] is True
    assert refused["moved"] == 0
    assert refused["thoughts"] == 72
    assert refused["thoughts_removed"] == 0
    assert refused["distinct_texts"] == 72
