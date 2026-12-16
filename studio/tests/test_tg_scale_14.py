"""TG-SCALE-14. La chiusura nuova si legge col dizionario gia' presente."""
from __future__ import annotations

import unittest

from studio.services.oracle_porte_verify import _flex, _morph, _tokens
from studio.services.porte_constituent import closed_complement
from studio.services.porte_contract import head_lemma
from studio.services.porte_traits import agreement_state


def _row(text: str) -> dict:
    tokens = _tokens(text)
    return {
        "closed": closed_complement(tokens, _morph, _flex),
        "agreement": agreement_state(tokens, _morph),
        "head": head_lemma(tokens, _morph),
    }


class SensitivityRepairTests(unittest.TestCase):
    def test_the_replacement_closes_and_the_old_word_stays_absent(self):
        new = _row("una maggiore sensibilità.")
        old = _row("una maggiore empatia.")
        self.assertTrue(new["closed"])
        self.assertEqual(new["agreement"], "PASS")
        self.assertEqual(new["head"], "sensibilità")
        self.assertFalse(old["closed"])
        self.assertFalse(any(row.get("upos") == "NOUN" for row in _morph("empatia")))
