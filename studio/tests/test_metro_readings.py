"""Il verbo finito resta anche se la stessa parola ha una lettura di nome."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from studio.services.metro_clause import finite_reading_survives, measure_sentence

_READINGS = [
    {"upos": "NOUN", "lemma": "esempio", "feats": "Gender=Fem|Number=Sing"},
    {
        "upos": "VERB",
        "lemma": "esempio",
        "feats": "Mood=Ind|Number=Sing|Person=3|Tense=Pres|VerbForm=Fin",
    },
]


def test_nominal_reading_does_not_cancel_verb() -> None:
    assert finite_reading_survives(_READINGS, drop_if_nominal=True) is False
    assert finite_reading_survives(_READINGS, drop_if_nominal=False) is True


def test_sentence_keeps_shared_reading() -> None:
    text = "Il custode conserva la chiave."
    old = measure_sentence(text, drop_if_nominal=True)
    new = measure_sentence(text, drop_if_nominal=False)
    assert new["main_predicate"] == "conserva"
    assert new["formal"] == "PASS"
    assert old["main_predicate"] != "conserva"


def main() -> int:
    test_nominal_reading_does_not_cancel_verb()
    test_sentence_keeps_shared_reading()
    print("PASS test_metro_readings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
