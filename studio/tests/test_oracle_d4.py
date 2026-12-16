"""Prove dell'Oracolo D4. Nessuna certificazione, nessun libro corrente."""
from __future__ import annotations

import importlib.util
import itertools
import json
import math
from pathlib import Path

from studio.services import oracle_d4 as D4
from studio.services import oracle_d4_audit as Audit
from studio.services import oracle_d4_lang as Lang
from studio.services import oracle_d4_print as Print
from studio.services.book_service import current_hash
from studio.services.project_store import project_path

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "Esperimenti" / "oracolo_d4" / "pacco_supervisore" / "pilot_15000"


def test_proof_and_direct_read():
    before = current_hash()
    project = project_path().read_bytes()
    done = D4.proof()
    assert done["ok"] is True
    assert done["banks"] == [1500, 1500, 1200]
    assert done["fragments"] == 4200
    assert done["text_words"] == 26220
    assert done["formulations"] == 2_700_000_000
    assert done["intents"]["RIFLESSIONE"] == 2_160_000_000
    assert done["intents"]["CONSIGLIO"] == 540_000_000
    assert done["enumerated"] is False
    assert done["certified"] is False
    got = D4.read_choice([415, 1501, 3538])
    assert got["legal"] is True
    assert got["text"] == (
        "Se il futuro appare incerto, prova a "
        "ridimensionare un’aspettativa con curiosità "
        "anche quando il futuro appare incerto."
    )
    assert "\u2019" in got["text"]
    wrong = D4.read_choice([1501, 1502, 3538])
    assert wrong["ok"] is False
    assert wrong["reason"] == "sezione_sbagliata"
    added = D4.read_choice([415, 1501])
    assert added["reason"] == "malformato"
    heads = D4.brief()["heads"]
    assert heads == ["0153", "1664", "3430"]
    page = D4.choice_page(1, 0, 60)
    assert page["ids"][0] == "0153"
    assert len(page["ids"]) == 60
    sheet = D4.choice_page(1, 0, 300)
    assert len(sheet["ids"]) == 300
    assert sheet["ids"][0] == "0153"
    study = D4.layout_study()
    assert study["adopted_print"] == 300
    assert 316 <= study["dense"]["words_per_dictionary_page"] <= 325
    assert study["larger_numbers"]["keeps_measured_word_band"] is False
    assert current_hash() == before
    assert project_path().read_bytes() == project


def test_duplicate_changes_the_stamp():
    book = D4.load()
    assert D4.integrity(book["rows"])["ok"] is True
    broken = [dict(row) for row in book["rows"]]
    broken[4]["id"] = broken[3]["id"]
    assert D4.integrity(broken)["duplicate_ids"] == [broken[3]["id"]]
    assert Lang.stamp_changes_when_text_changes() is True


def test_language_limits_and_curated_batch():
    found = Lang.echoes()
    assert found["pairs_checked"] == 1500 * 1200
    assert found["echoes"] == 5
    assert found["example"]["start"] == 415
    assert found["example"]["end"] == 3538
    assert found["editorial_closure"] is False
    assert found["universal_compatibility"] == "NON_DIMOSTRATA"
    small = Lang.curated()
    assert small["ok"] is True
    assert small["formulations"] == 80
    assert small["intents"] == {"RIFLESSIONE": 64, "CONSIGLIO": 16}
    assert small["shared_content_words"] == []
    assert small["not_gold"] is True


def test_tracegen_pdf_roundtrip():
    before = current_hash()
    written = Print.write_book()
    assert written["ok"] is True
    assert written["pages"] == 100
    manifest = json.loads(Path(written["manifest"]).read_text(encoding="utf-8"))
    checked = Audit.audit(Path(written["path"]), manifest)
    assert checked["ok"] is True, checked
    assert checked["pages"] == 100
    assert checked["printed"] == 4200
    assert checked["formulations"] == 2_700_000_000
    assert checked["intents"]["RIFLESSIONE"] == 2_160_000_000
    assert 316 <= checked["words_min"] <= checked["words_max"] <= 325
    wide = Print.measure_pages(68)
    assert wide["pages"] == 68
    assert checked["distinct_max"] < 300
    assert checked["philosophical_quality"] == "NON_GIUDICATA"
    assert checked["font_pt"] == 10.25
    assert wide["ok"] is True
    assert wide["font_pt"] == 9.75
    assert current_hash() == before


def test_pilot_stays_on_disk():
    csv_path = PILOT / "combinazioni_15000.csv"
    stamp = csv_path.stat().st_mtime_ns
    spec = importlib.util.spec_from_file_location("pilot_d4_memory", PILOT / "model.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    banks = json.loads((PILOT / "banks.json").read_text(encoding="utf-8"))
    rows, choices = module.build(banks)
    lookup = module.validate(rows, choices)
    assert [len(group) for group in choices] == [20, 25, 30]
    assert math.prod(len(group) for group in choices) == 15000
    seen = set()
    counts = {"RIFLESSIONE": 0, "CONSIGLIO": 0}
    for triple in itertools.product(*choices):
        text = module.decode(triple, lookup, choices)
        seen.add(module.norm(text))
        counts[lookup[triple[0]]["type"]] += 1
    assert len(seen) == 15000
    assert counts == {"RIFLESSIONE": 12000, "CONSIGLIO": 3000}
    assert csv_path.stat().st_mtime_ns == stamp
