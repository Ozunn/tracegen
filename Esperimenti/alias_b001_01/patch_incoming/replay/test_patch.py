"""Standalone tests with in-memory project-store doubles, not live Tracegen."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
import hashlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
STATE = {}


def load_project():
    return copy.deepcopy(STATE)


def save_project(p):
    STATE.clear()
    STATE.update(copy.deepcopy(p))


for name, attrs in {
    'library_phrase_view': {'invalidate_view_cache': lambda: None},
    'project_store': {'load_project': load_project, 'save_project': save_project},
}.items():
    mod = types.ModuleType('studio.services.' + name)
    mod.__dict__.update(attrs)
    sys.modules[mod.__name__] = mod

from studio.services import alias_b001_staging as S
from studio.services.alias_staging_guard import block_reason, source_errors, read_index

INCOMING = ROOT / 'Esperimenti/alias_b001_01/incoming'
ROWS = S._rows(INCOMING / 'alias_output.jsonl')
DECISIONS = S._rows(INCOMING / 'source_decisions.jsonl')
INDEX = read_index(INCOMING / 'source_index.json', S._SOURCE_INDEX_SHA)


class PatchTests(unittest.TestCase):
    def setUp(self):
        STATE.clear()
        STATE.update({'phrases': [], 'pipeline': {'P1': 'empty', 'P4': 'ready'}, 'snapshot_id': 'test'})

    def test_exact_batch(self):
        self.assertEqual(source_errors(ROWS, DECISIONS, INDEX), [])
        self.assertEqual(S.import_lot(INCOMING)['inserted'], 122)
        self.assertEqual(len(STATE['phrases']), 122)
        self.assertTrue(all(block_reason(r) for r in STATE['phrases']))
        self.assertTrue(all(r['text_sha256'] == hashlib.sha256(r['text'].encode()).hexdigest() for r in STATE['phrases']))
        self.assertIsNone(STATE['snapshot_id'])
        self.assertEqual(S.import_lot(INCOMING)['unchanged'], 122)

    def test_case_and_lock(self):
        for status in ('candidato', 'CANDIDATO', ' CaNdiDaTo ', 'AI_PROPOSED', 'revisione', 'RIFIUTATO'):
            with self.subTest(status=status):
                self.assertTrue(block_reason({'status': status, 'locked': True}))
        self.assertFalse(block_reason({'status': 'APPROVATO'}))  # no new veto, not approval

    def test_source_cannot_be_bypassed(self):
        parent = {'status': 'candidato', 'productive': False, 'staging_lot': S.LOT}
        self.assertTrue(block_reason({'status': 'APPROVATO', 'locked': True}, parent, require_source=True))
        self.assertTrue(block_reason({'status': 'APPROVATO'}, require_source=True))
        self.assertTrue(block_reason({'status': 'APPROVATO', 'staging_lot': S.LOT}))

    def test_missing_provenance(self):
        rows = copy.deepcopy(ROWS)
        rows[0]['source_ids'] = []
        rows[0]['sources'] = []
        self.assertTrue(source_errors(rows, DECISIONS, INDEX))

    def test_blank_id(self):
        rows = copy.deepcopy(ROWS)
        rows[0]['id'] = ''
        self.assertTrue(source_errors(rows, DECISIONS, INDEX))

    def test_duplicate_text(self):
        rows = copy.deepcopy(ROWS)
        rows[1]['text'] = rows[0]['text'].upper()
        self.assertTrue(any('DUPLICATE_TEXT' in e for e in source_errors(rows, DECISIONS, INDEX)))

    def test_wrong_link(self):
        rows = copy.deepcopy(ROWS)
        rows[0]['sources'][0]['id'] = 'B001-FAKE'
        self.assertTrue(source_errors(rows, DECISIONS, INDEX))

    def test_fake_rights(self):
        rows = copy.deepcopy(ROWS)
        rows[0]['sources'][0]['license'] = 'CC0'
        self.assertTrue(source_errors(rows, DECISIONS, INDEX))

    def test_changed_source_hash(self):
        rows = copy.deepcopy(ROWS)
        rows[0]['sources'][0]['source_text_sha256'] = '0'*64
        self.assertTrue(source_errors(rows, DECISIONS, INDEX))

    def test_missing_decision(self):
        self.assertTrue(source_errors(ROWS, DECISIONS[:-1], INDEX))

    def test_corrupt_index_no_write(self):
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            for f in INCOMING.iterdir():
                (folder / f.name).write_bytes(f.read_bytes())
            (folder/'source_index.json').write_text('{}')
            before = load_project()
            self.assertFalse(S.import_lot(folder)['ok'])
            self.assertEqual(STATE, before)

    def test_cross_project_duplicate(self):
        STATE['phrases'] = [{'id': 'existing', 'text': ROWS[0]['text'].upper()}]
        before = load_project()
        result = S.import_lot(INCOMING)
        self.assertFalse(result['ok'])
        self.assertEqual(STATE, before)

    def test_malformed_row_no_write(self):
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            for f in INCOMING.iterdir():
                (folder / f.name).write_bytes(f.read_bytes())
            (folder/'alias_output.jsonl').write_text('null\n')
            before = load_project()
            self.assertFalse(S.import_lot(folder)['ok'])
            self.assertEqual(STATE, before)


if __name__ == '__main__':
    unittest.main(verbosity=2)
