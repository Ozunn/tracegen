"""TG-SCALE-09. I tre verbi restano una proposta. I controlli negativi non passano."""
from __future__ import annotations

import unittest
from pathlib import Path

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import contract_source

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "Esperimenti" / "tg_scale_09" / "staging" / "semantic_contracts_candidate.json"


class ProposalTests(unittest.TestCase):
    def tearDown(self):
        contract_source("")

    def test_missing_participle_is_still_not_invented(self):
        row = judge("Un volto intravisto", "custodisce", "un nome caro.", "N")
        self.assertEqual(row["formal"], "FORMAL_FAIL")
        self.assertNotEqual(row["semantic"], "SEMANTIC_TYPED_PASS")
        seen = judge("Un volto intraveduto", "racchiude", "un nome caro.", "N")
        self.assertEqual(seen["semantic"], "SEMANTIC_TYPED_PASS")

    def test_elided_preposition_is_di(self):
        row = judge("Una lettera", "custodisce", "una voce d'addio.", "N")
        self.assertEqual(row["formal"], "FORMAL_PASS")
        self.assertEqual(row["semantic"], "SEMANTIC_TYPED_PASS")
        clash = judge("Le case antico", "stanno", "qui.", "N")
        self.assertEqual(clash["agreement"], "FAIL")

    def test_candidate_keeps_the_negative_controls(self):
        contract_source(str(CANDIDATE))
        positives = [
            ("Una fotografia", "racchiude", "un ricordo remoto."),
            ("Un profumo", "richiama", "una scena d'infanzia."),
            ("Una lettera", "rivela", "un nome taciuto."),
        ]
        for parts in positives:
            row = judge(*parts, "N")
            self.assertEqual(row["semantic"], "SEMANTIC_TYPED_PASS", parts)
            self.assertNotIn("EDITORIAL_CLEAR", row["editorial"])
        self.assertNotEqual(judge("Un diario", "racchiude", "un chilometro.", "N")["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(judge("Una canzone", "richiama", "a un ricordo.", "N")["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(judge("Un gesto", "rivela", "un nome antico e custodisce.", "N")["formal"], "FORMAL_PASS")
        self.assertEqual(judge("Una voce", "richiama", "una voce lontana.", "N")["semantic"], "SEMANTIC_FAIL")
        self.assertNotEqual(judge("Un diario", "richiamano", "un ricordo.", "N")["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertNotEqual(judge("Un chilometro", "racchiude", "un ricordo.", "N")["semantic"], "SEMANTIC_TYPED_PASS")
        weak = judge("Il profumo della pioggia", "rivela", "un nome caro.", "N")
        self.assertEqual(weak["semantic"], "SEMANTIC_TYPED_PASS")
        self.assertIn("EDITORIAL_REVIEW", weak["editorial"])
        self.assertNotIn("EDITORIAL_CLEAR", weak["editorial"])
