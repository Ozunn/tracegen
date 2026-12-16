"""TG-SCALE-12. Concordanza dell'infinito e senso di apprendimento, ancora candidato."""
from __future__ import annotations

import unittest
from pathlib import Path

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import contract_source

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "Esperimenti" / "tg_scale_12" / "staging" / "semantic_contracts_candidate.json"


class InfinitiveAgreementTests(unittest.TestCase):
    def tearDown(self):
        contract_source("")

    def test_historical_door_keeps_agreement(self):
        good = judge("Una domanda onesta", "può aiutarci a", "considerare spiegazioni diverse.", "NP_V_A_INF")
        habit = judge("Una domanda onesta", "può aiutarci a", "rivedere un'abitudine mentale.", "NP_V_A_INF")
        plural = judge("Una domanda onesta", "possono aiutarci a", "considerare spiegazioni diverse.", "NP_V_A_INF")
        gender = judge("Una domanda onesto", "può aiutarci a", "considerare spiegazioni diverse.", "NP_V_A_INF")
        extra = judge("Una domanda onesta", "può aiutarci a dormire a", "considerare spiegazioni diverse.", "NP_V_A_INF")
        again = judge("Una domanda onesta", "può aiutarci a", "considerare spiegazioni diverse. Ritorna.", "NP_V_A_INF")
        self.assertEqual(good["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertEqual(habit["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertEqual(plural["formal"], "FORMAL_FAIL")
        self.assertEqual(gender["agreement"], "FAIL")
        self.assertNotEqual(extra["formal"], "FORMAL_PASS")
        self.assertNotEqual(again["formal"], "FORMAL_PASS")

    def test_learning_sense_rejects_the_wrong_object(self):
        contract_source(str(CANDIDATE))
        good = judge("Un errore banale", "può insegnare a", "riconoscere una debolezza.", "NP_V_A_INF")
        other = judge("Una difficoltà improvvisa", "può aiutare a", "rivedere una convinzione.", "NP_V_A_INF")
        measure = judge("Una sconfitta", "può insegnare a", "riconoscere un chilometro.", "NP_V_A_INF")
        wall = judge("Una difficoltà", "può costringere a", "ricostruire un muro.", "NP_V_A_INF")
        bare = judge("Un errore banale", "può insegnare a", "riconoscere.", "NP_V_A_INF")
        steam = judge("Un errore banale", "può insegnare a", "evaporare.", "NP_V_A_INF")
        self.assertEqual(good["sense_id"], "apprendere_dall_esperienza")
        self.assertEqual(other["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(measure["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(wall["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(bare["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(steam["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertFalse(good["printable"])
