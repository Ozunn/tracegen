"""Radice: esclusioni rastrello devono nascondere forme in Schede/list allowed."""
from __future__ import annotations

import unittest

from studio.services import exclusion_registry as EX
from studio.services import vocab_service as VS


class TestExclusionMirror(unittest.TestCase):
    def test_active_keys_hide_truncated_query(self) -> None:
        keys = EX.active_form_keys()
        # Se morph_truncate e' stato applicato, i tronchi tipici sono ACTIVE
        if "cercar" in keys:
            page = VS.list_cards(
                "",
                "cercare",
                limit=80,
                offset=0,
                bl_filter="allowed",
                kind="italian_word",
            )
            forms = {r.get("form") for r in (page.get("rows") or [])}
            self.assertNotIn("cercar", forms)
            self.assertNotIn("cercan", forms)
            self.assertIn("cercare", forms)

    def test_sync_idempotent(self) -> None:
        a = EX.sync_blacklist_from_registry(persist=True)
        self.assertTrue(a.get("ok"))
        b = EX.sync_blacklist_from_registry(persist=True)
        self.assertEqual(int(b.get("added_blacklist", -1)), 0)


if __name__ == "__main__":
    unittest.main()
