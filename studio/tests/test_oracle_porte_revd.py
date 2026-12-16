"""REV.D: le schede decidono. UNKNOWN non e un via libera."""
from __future__ import annotations

from studio.services import oracle_porte_tpas as Cards
from studio.services import oracle_porte_verify as V

_PASS = [
    ("La pazienza", "rivela", "possibilità inattese.", "N"),
    ("Ogni rinuncia", "modifica", "le nostre priorità.", "N"),
    ("Accettare un limite", "richiede", "consapevolezza.", "I"),
    ("Nel silenzio,", "il pensiero", "ritrova spazio.", "T"),
    ("La prudenza", "non esclude", "il coraggio.", "P"),
    ("Davanti al dubbio,", "ascolta", "altre prospettive.", "D"),
    ("Prima di giudicare,", "considera", "le circostanze.", "D"),
    ("Quanto è difficile", "riconoscere", "i propri limiti?", "Q"),
]


def test_formal_counterexamples_use_the_cards():
    Cards.clear_cache()
    V.clear_cache()
    for square, triangle, circle, kind in _PASS:
        got = V.judge(square, triangle, circle, kind)
        assert got["formal"] == "FORMAL_PASS", (square, triangle, circle, got)
        assert got["semantic"] != "SEMANTIC_PASS"
        assert got["printable"] is False
        assert got["editorial"] == ["EDITORIAL_REVIEW"]
    agreement = V.judge("I ricordi", "custodisce", "esperienze.", "N")
    assert agreement["formal"] == "FORMAL_FAIL"
    assert "accordo" in agreement["formal_reasons"]
    assert agreement["tpas_patterns"] == 0
    plural = V.judge("La memoria", "conservano", "tracce.", "N")
    assert plural["formal"] == "FORMAL_FAIL"
    assert "accordo" in plural["formal_reasons"]
    assert plural["tpas_patterns"] > 0
    depends = V.judge("Il coraggio", "dipende", "la volontà.", "N")
    assert depends["formal"] == "FORMAL_FAIL"
    assert "reggenza" in depends["formal_reasons"]
    assert depends["lemma"] == "dipendere"
    assert depends["tpas_patterns"] == 3
    gives_up = V.judge("La pazienza", "rinuncia", "nuove possibilità.", "N")
    assert gives_up["formal"] == "FORMAL_FAIL"
    assert "reggenza" in gives_up["formal_reasons"]
    modal = V.judge("La curiosità", "può", "una prospettiva.", "N")
    assert modal["formal"] == "FORMAL_FAIL"
    assert "incompleto" in modal["formal_reasons"]
    assert modal["lemma"] == "potere"
    measure = V.judge("Il rimorso", "misura", "tre chilometri.", "N")
    assert measure["formal"] == "FORMAL_UNKNOWN"
    assert measure["semantic"] == "SEMANTIC_UNKNOWN"
    assert measure["tpas_patterns"] == 0
    assert measure["printable"] is False
    blame = V.judge("Chi soffre", "merita", "il proprio dolore.", "N")
    assert blame["semantic"] != "SEMANTIC_PASS"
    assert blame["printable"] is False
    harsh = V.judge("Davanti alle difficoltà,", "rifiuta sempre", "qualsiasi aiuto.", "D")
    assert "assoluto" in harsh["editorial"]
    assert harsh["printable"] is False


def test_new_counterexamples():
    bare = V.judge("Ricordi", "custodisce", "esperienze.", "N")
    assert bare["formal"] == "FORMAL_FAIL"
    assert "accordo" in bare["formal_reasons"]
    missing = V.judge("La pazienza", "rivela", ".", "N")
    assert missing["formal"] == "FORMAL_FAIL"
    assert "oggetto" in missing["formal_reasons"]
    two = V.judge("La pazienza", "rivela", "il problema. Un altro pensiero.", "N")
    assert two["formal"] == "FORMAL_FAIL"
    assert "frase" in two["formal_reasons"]
    modal = V.judge("Nel silenzio,", "il pensiero", "può.", "T")
    assert modal["formal"] == "FORMAL_FAIL"
    assert "incompleto" in modal["formal_reasons"]
    measure = V.judge("La cura", "richiede", "tre chilometri.", "N")
    assert measure["semantic"] != "SEMANTIC_PASS"
    assert "unita_di_misura" in measure["editorial"]
    ambiguous = V.judge("La cura", "ascolta", "un limite.", "N")
    assert ambiguous["mood"] == "Ind"
    assert ambiguous["printable"] is False
    assert ambiguous["semantic"] == "SEMANTIC_FAIL"


def test_without_the_card_the_preposition_is_not_invented(monkeypatch):
    def missing(_lemma: str) -> dict:
        return {"found": False, "patterns": [], "lemma": _lemma}
    monkeypatch.setattr(Cards, "verb_card", missing)
    got = V.judge("Il coraggio", "dipende", "la volontà.", "N")
    assert got["formal"] == "FORMAL_UNKNOWN"
    assert "reggenza" not in got["formal_reasons"]
    assert got["tpas_patterns"] == 0


def test_one_bad_triple_cannot_keep_every_fragment():
    from studio.services.oracle_porte_select import cover_failures
    banks = []
    for role in ("SQUARE", "TRIANGLE", "CIRCLE"):
        banks.append([
            {"id": role + "1", "role": role, "text": role + "1"},
            {"id": role + "2", "role": role, "text": role + "2"},
        ])

    def judge(square: str, triangle: str, circle: str, _letter: str) -> dict:
        fail = square.endswith("1") and triangle.endswith("1") and circle.endswith("1")
        return {"formal": "FORMAL_FAIL" if fail else "FORMAL_PASS"}

    done = cover_failures(banks, judge, "Z")
    kept = {row["id"] for bank in done["banks"] for row in bank}
    assert done["fail"] == 0
    assert done["clean"] is True
    assert done["universal"] is False
    assert len(kept) < 6
    assert not {"SQUARE1", "TRIANGLE1", "CIRCLE1"} <= kept


def test_door_b_requires_the_object():
    from studio.services import oracle_porte_revd as R
    bare = R.judge_door("Nel silenzio,", "il pensiero", "rivela.", "B")
    assert bare["formal"] == "FORMAL_FAIL"
    assert "oggetto" in bare["formal_reasons"]
    full = R.judge_door("Nel silenzio,", "il pensiero", "ritrova spazio.", "B")
    assert full["formal"] == "FORMAL_PASS"


def test_candidate_domains_keep_only_what_the_cards_can_hold():
    from pathlib import Path
    from studio.services import oracle_porte_revd as R
    imported = R.import_zip()
    assert imported["ok"] is True
    assert imported["fragments"] == 180
    report = R.fragment_report()
    assert report["fail"] == 0
    assert report["approved"] is False
    assert report["unverified"]
    assert report["universal"] is False
    assert report["kept"] < report["candidates"]
    base = Path("Esperimenti/oracolo_porte/frammenti.jsonl")
    assert len([line for line in base.read_text(encoding="utf-8").splitlines() if line.strip()]) == 34


def test_grown_door_is_measured_not_approved():
    import json
    from pathlib import Path
    report = json.loads(Path("Esperimenti/oracolo_porte/serbatoio/porta_A_60.json").read_text(encoding="utf-8"))["report"]
    assert report["sizes"] == [60, 60, 60]
    assert report["fail"] == 0
    assert report["unknown"] == 0
    assert report["passed"] == 216000
    assert report["approved"] is False


def test_candidate_sentence_and_dense_page():
    from studio.services import oracle_porte_revd as R
    from studio.services import oracle_porte_revd_print as PrintD
    from studio.services import oracle_porte_revf as RevF
    reading = R.read_local("A", 1, 1, 1)
    banks = [RevF.bank(role) for role in RevF.ROLES]
    assert reading["legal"] is True
    assert reading["text"] == " ".join(row["text"] for row in (banks[0][0], banks[1][0], banks[2][0]))
    assert reading["semantic"] != "SEMANTIC_PASS" or reading["philosophy_certified"] is False
    aside = RevF.judge_texts("Un dubbio sincero", "Il volto", "le nostre priorità.")
    assert aside["formal"] != "FORMAL_PASS"
    report = PrintD.write_book()
    zones = R.choice_page("A")["zones"]
    assert [zone["page"] for zone in zones] == [29, 30, 31]
    assert any(zone["ids"] != sorted(zone["ids"], key=int) for zone in zones)
    assert report["pages"] == 100
    assert report["target_300_forms"] is False
    assert report["target_300_words"] is (int(report["fullest_words"]) >= 300)
    assert int(report["fullest_words"]) > 0
    assert int(report["fullest_words"]) < int(report["fullest_printed"])
    share = R.fragment_report()["advice_share"]
    assert share != 0.2


def test_cache_and_duplicate_rows():
    V.clear_cache()
    first = V.judge("Il coraggio", "dipende", "la volontà.", "N")
    V.clear_cache()
    second = V.judge("Il coraggio", "dipende", "la volontà.", "N")
    assert first["formal"] == second["formal"] == "FORMAL_FAIL"
    rows = [
        {"id": "a", "letter": "A", "role": "SQUARE", "number": 1, "text": "La pace."},
        {"id": "a", "letter": "A", "role": "TRIANGLE", "number": 1, "text": "resta"},
        {"id": "b", "letter": "A", "role": "SQUARE", "number": 1, "text": "Il passo."},
    ]
    audit = V.audit_rows(rows)
    assert audit["ok"] is False
    assert "a" in audit["duplicate_ids"]
    assert audit["duplicate_coordinates"]
    assert "a" in audit["bad_punctuation"]
    assert "A:CIRCLE" in audit["empty_domains"]
