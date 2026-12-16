"""TG-SCALE-13. un' femminile, testa dopo l'aggettivo, forma semplice ancora non promossa."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from studio.services.oracle_porte_verify import _flex, _morph, _tokens, judge
from studio.services.porte_constituent import closed_complement
from studio.services.porte_contract import contract_source, head_lemma
from studio.services.porte_traits import agreement_state


def _row(text: str) -> dict:
    tokens = _tokens(text)
    return {
        "tokens": tokens,
        "agreement": agreement_state(tokens, _morph),
        "head": head_lemma(tokens, _morph),
        "closed": closed_complement(tokens, _morph, _flex),
    }


class SimpleRelationTests(unittest.TestCase):
    def setUp(self):
        official = Path(__file__).resolve().parents[1] / "services" / "semantic_contracts.json"
        data = json.loads(official.read_text(encoding="utf-8"))
        data["version"] = "tg-scale-13-probe"
        data["contracts"].append({
            "id": "relazione_cooperazione",
            "family": "nominale",
            "structure": "N",
            "provenance": "prova: un comportamento rispettoso puo' sostenere un legame",
            "senses": [{
                "id": "favorire_legame",
                "form": "np_semplice",
                "subject": ["saluto", "risposta"],
                "predicate": ["favorire", "rafforzare", "sostenere"],
                "object": ["fiducia", "dialogo"],
            }],
        })
        self.folder = Path(tempfile.mkdtemp())
        path = self.folder / "contracts.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        self.path = path

    def tearDown(self):
        contract_source("")

    def test_elision_and_prenominal_head(self):
        offer = _row("Un’offerta generosa")
        deal = _row("un’intesa sincera.")
        clear = _row("una maggiore trasparenza.")
        missing = _row("una maggiore empatia.")
        self.assertEqual(offer["tokens"][:2], ["una", "offerta"])
        self.assertEqual(offer["agreement"], "PASS")
        self.assertEqual(deal["agreement"], "PASS")
        self.assertEqual(clear["head"], "trasparenza")
        self.assertFalse(missing["closed"])
        habit = judge("Una domanda onesta", "può aiutarci a", "rivedere un'abitudine mentale.", "NP_V_A_INF")
        self.assertEqual(habit["semantic"], "SEMANTIC_TYPED_PASS")

    def test_new_sense_rejects_the_named_counterexamples(self):
        contract_source(str(self.path))
        good = judge("Un saluto gentile", "può favorire", "la fiducia comune.", "N")
        other = judge("Una risposta chiara", "può sostenere", "un dialogo sereno.", "N")
        plural = judge("Un saluto cordiale", "possono favorire", "la fiducia reciproca.", "N")
        gender = judge("Una risposta sincero", "può favorire", "la fiducia reciproca.", "N")
        extra = judge("Un saluto cordiale", "può favorire a", "la fiducia reciproca.", "N")
        stray = judge("Un saluto cordiale", "può favorire ritorna", "la fiducia reciproca.", "N")
        measure = judge("Un saluto cordiale", "può favorire", "un chilometro.", "N")
        outside = judge("Un chilometro", "può favorire", "la fiducia reciproca.", "N")
        buried = judge("Un saluto cordiale", "può favorire", "la fiducia di un chilometro.", "N")
        clash = judge("Un saluto cordiale", "può favorire", "la fiducia reciproco.", "N")
        steam = judge("Un saluto cordiale", "può evaporare", "la fiducia reciproca.", "N")
        insult = judge("Un insulto deliberato", "può rafforzare", "la fiducia reciproca.", "N")
        hostile = judge("Una risposta ostile", "può rafforzare", "la fiducia reciproca.", "N")
        self.assertEqual(good["sense_id"], "favorire_legame")
        self.assertEqual(other["sense_id"], "favorire_legame")
        self.assertNotEqual(plural["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(gender["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(extra["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(stray["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(measure["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(outside["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(buried["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(clash["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(steam["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(insult["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertEqual(hostile["sense_id"], "favorire_legame")
