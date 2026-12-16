"""Replay original metro with synthetic readings. Not the real Morph-it database."""
import sys
import types
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'replay/baseline')]
mod = types.ModuleType('studio.services.oracle_porte_tpas')
sys.modules[mod.__name__] = mod
from studio.services import metro_clause as M
from studio.services.metro_safety import annotate

D = {
    'io': [('io','PRON','Person=1|Number=Sing')],
    'custodisce': [('custodire','VERB','Person=3|Number=Sing|VerbForm=Fin')],
    'custodisco': [('custodire','VERB','Person=1|Number=Sing|VerbForm=Fin')],
    'la': [('il','DET','PronType=Art|Gender=Fem|Number=Sing')],
    'memoria': [('memoria','NOUN','Gender=Fem|Number=Sing')],
    'conserva': [('conservare','VERB','Person=3|Number=Sing|VerbForm=Fin')],
    'il': [('il','DET','PronType=Art|Gender=Masc|Number=Sing')],
    'chiave': [('chiave','NOUN','Gender=Fem|Number=Sing')],
}
M.Ctx._readings = lambda w: tuple(dict(lemma=l, upos=u, feats=f) for l,u,f in D.get(w,[]))

class MetroTests(unittest.TestCase):
    def test_baseline_false_pass_and_guard(self):
        cases = [('Io custodisce la memoria.', 'FAIL', 'EXPLICIT_SUBJECT_PERSON_NUMBER_MISMATCH'),
                 ('La memoria conserva il.', 'FAIL', 'TRAILING_ARTICLE'),
                 ('La memoria conserva zzz.', 'UNKNOWN', 'UNRESOLVED_TOKEN:zzz')]
        for text, expected, reason in cases:
            with self.subTest(text=text):
                before = M.measure_sentence(text)
                self.assertEqual(before['formal'], 'PASS')
                after = annotate(before, M.Ctx._pieces(text))
                self.assertEqual(after['production_formal'], expected)
                self.assertIn(reason, after['production_reasons'])
                self.assertFalse(after['production_admitted'])
    def test_positive_does_not_promote(self):
        for text in ['Io custodisco la memoria.', 'La memoria conserva la chiave.']:
            after = annotate(M.measure_sentence(text), M.Ctx._pieces(text))
            self.assertEqual(after['production_formal'], 'UNKNOWN')
            self.assertEqual(after['heuristic_formal'], 'PASS')
            self.assertFalse(after['production_admitted'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
