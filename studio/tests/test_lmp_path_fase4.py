"""Fase 4: unificazione percorso famiglia + obblighi T-PAS."""
from __future__ import annotations

import unittest

from studio.services import lmp_unifier as UNI
from studio.services import lmp_valence as LVAL
from studio.services import mix_feasibility as MF


class TestLmpPathFase4(unittest.TestCase):
    def test_compose_closes_needs_object(self) -> None:
        val = LVAL.valence_for_lemma("adorare")
        self.assertEqual(val.get("object_mode"), "required")
        r = UNI.compose_path(
            [
                {
                    "form": "adora",
                    "role": "VERB",
                    "tags": ["VER:ind+pres+3+s"],
                    "lemmas": ["adorare"],
                    "lmp_valence": val,
                },
                {
                    "form": "bene",
                    "role": "ADV",
                    "tags": ["ADV"],
                    "lemmas": ["bene"],
                },
                {
                    "form": "buono",
                    "role": "ADJ",
                    "tags": ["ADJ:pos+m+s"],
                    "lemmas": ["buono"],
                },
                {
                    "form": "pane",
                    "role": "NOUN",
                    "tags": ["NOUN-M:s"],
                    "lemmas": ["pane"],
                },
            ]
        )
        self.assertTrue(r.get("ok"), r)
        self.assertEqual(r.get("obligations_residual") or [], [])

    def test_compose_fails_without_noun_for_hard_verb(self) -> None:
        val = LVAL.valence_for_lemma("adorare")
        r = UNI.compose_path(
            [
                {
                    "form": "adora",
                    "role": "VERB",
                    "tags": ["VER:ind+pres+3+s"],
                    "lemmas": ["adorare"],
                    "lmp_valence": val,
                },
                {
                    "form": "bene",
                    "role": "ADV",
                    "tags": ["ADV"],
                    "lemmas": ["bene"],
                },
            ]
        )
        self.assertFalse(r.get("ok"), r)
        self.assertIn("needs_object", r.get("obligations_residual") or [])

    def test_path_gate_on_pools(self) -> None:
        pools = {
            "VERB": [
                {
                    "form": "adora",
                    "role": "VERB",
                    "tags": ["VER:ind+pres+3+s"],
                    "lemmas": ["adorare"],
                    "lmp_ready": True,
                    "lmp_upos": ["VERB"],
                    "lmp_valence": LVAL.valence_for_lemma("adorare"),
                }
            ],
            "ADV": [
                {
                    "form": "bene",
                    "role": "ADV",
                    "tags": ["ADV"],
                    "lmp_ready": True,
                    "lmp_upos": ["ADV"],
                }
            ],
            "ADJ": [
                {
                    "form": "buono",
                    "role": "ADJ",
                    "tags": ["ADJ:pos+m+s"],
                    "lmp_ready": True,
                    "lmp_upos": ["ADJ"],
                }
            ],
            "NOUN": [
                {
                    "form": "pane",
                    "role": "NOUN",
                    "tags": ["NOUN-M:s"],
                    "lmp_ready": True,
                    "lmp_upos": ["NOUN"],
                }
            ],
        }
        g = MF.path_unification_gate(pools, sample_n=4)
        self.assertTrue(g.get("ok"), g)
        self.assertGreaterEqual(int(g.get("pass_n") or 0), 1)


if __name__ == "__main__":
    unittest.main()
