"""La pagina tiene i frammenti che il calcolo prevede, e rifiuta una riga troppo lunga."""
from __future__ import annotations

import unittest

from studio.services.page_fit import choice_fit, text_fit


class FitTests(unittest.TestCase):
    def test_a_line_wider_than_the_column_does_not_fit(self) -> None:
        row = text_fit(["x" * 400])
        self.assertFalse(row["ok"])
        self.assertEqual(row["reason"], "frammento_piu_largo_della_riga")

    def test_one_hundred_choice_numbers_stay_above_the_rule(self) -> None:
        row = choice_fit(100)
        self.assertTrue(row["ok"])
        self.assertLess(row["last_baseline_offset"] + 2, row["rule_offset"])


if __name__ == "__main__":
    raise SystemExit(unittest.main(verbosity=1))
