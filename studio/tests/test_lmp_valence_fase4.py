"""Fase 4 strato 3: valenza T-PAS → obblighi di stato sul pool."""
from __future__ import annotations

import unittest

from studio.services import lmp_unifier as UNI
from studio.services import lmp_valence as LVAL
from studio.services import mix_feasibility as MF


class TestLmpValenceFase4(unittest.TestCase):
    def test_adorare_requires_object(self) -> None:
        v = LVAL.valence_for_lemma("adorare")
        self.assertEqual(v.get("status"), "VALIDATED_SOURCE")
        self.assertEqual(v.get("object_mode"), "required")
        self.assertIn("needs_object", v.get("obligations_open") or [])

    def test_accadere_forbids_object(self) -> None:
        v = LVAL.valence_for_lemma("accadere")
        self.assertEqual(v.get("status"), "VALIDATED_SOURCE")
        self.assertEqual(v.get("object_mode"), "forbidden")
        self.assertEqual(v.get("obligations_open") or [], [])

    def test_unknown_lemma_no_invent(self) -> None:
        v = LVAL.valence_for_lemma("xyzzyverbnotpas")
        self.assertEqual(v.get("status"), "UNKNOWN")
        self.assertEqual(v.get("obligations_open") or [], [])

    def test_unifier_opens_and_closes_needs_object(self) -> None:
        val = LVAL.valence_for_lemma("adorare")
        rs = UNI.readings_from_tags(["VER:ind+pres+3+s"], ["adorare"])
        step = UNI.transition(
            {"require_upos": "VERB", "lmp_valence": val},
            "adora",
            rs,
        )
        self.assertTrue(step.get("ok"))
        tr0 = (step.get("transitions") or [{}])[0]
        self.assertIn("needs_object", tr0.get("obligations_residual") or [])
        rs_n = UNI.readings_from_tags(["NOUN-M:s"], ["pane"])
        step2 = UNI.transition(
            {
                "require_upos": "NOUN",
                "obligations": list(tr0.get("obligations_residual") or []),
            },
            "pane",
            rs_n,
        )
        self.assertTrue(step2.get("ok"))
        tr1 = (step2.get("transitions") or [{}])[0]
        self.assertNotIn("needs_object", tr1.get("obligations_residual") or [])
        self.assertIn("needs_object", tr1.get("closed") or [])

    def test_pool_valence_gate(self) -> None:
        pools = {
            "VERB": [
                {
                    "form": "adora",
                    "role": "VERB",
                    "lemmas": ["adorare"],
                    "tags": ["VER:ind+pres+3+s"],
                    "lmp_ready": True,
                    "lmp_upos": ["VERB"],
                }
            ],
            "NOUN": [],
            "ADV": [],
            "ADJ": [],
        }
        # attach valence like pool_by_role
        pools["VERB"][0]["lmp_valence"] = LVAL.valence_for_token(pools["VERB"][0])
        g = LVAL.pool_valence_gate(pools)
        self.assertFalse(g.get("ok"))
        pools["NOUN"] = [
            {
                "form": "pane",
                "role": "NOUN",
                "tags": ["NOUN-M:s"],
                "lmp_ready": True,
            }
        ]
        g2 = LVAL.pool_valence_gate(pools)
        self.assertTrue(g2.get("ok"))

    def test_feasibility_includes_valence_gate(self) -> None:
        tokens = [
            {
                "form": "adora",
                "role": "VERB",
                "lemmas": ["adorare"],
                "tags": ["VER:ind+pres+3+s"],
                "lmp_ready": True,
                "lmp_upos": ["VERB"],
            },
            {
                "form": "bene",
                "role": "ADV",
                "tags": ["ADV"],
                "lmp_ready": True,
                "lmp_upos": ["ADV"],
            },
            {
                "form": "buono",
                "role": "ADJ",
                "tags": ["ADJ:pos+m+s"],
                "lmp_ready": True,
                "lmp_upos": ["ADJ"],
            },
            {
                "form": "pane",
                "role": "NOUN",
                "tags": ["NOUN-M:s"],
                "lmp_ready": True,
                "lmp_upos": ["NOUN"],
            },
        ]
        feas = MF.feasibility(tokens, {"n_pages": 2, "density": 2, "family_balance": 50})
        self.assertIn("valence_gate", feas)
        self.assertTrue((feas.get("valence_gate") or {}).get("ok"))


if __name__ == "__main__":
    unittest.main()
