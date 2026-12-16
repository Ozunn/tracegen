import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'patch'))
from porte_argument_shape import shape,slot_fits,government
LEX={'capacità':'NOUN','cura':'NOUN','giudicare':'VERB','scoprire':'VERB','resta':'VERB','definire':'VERB','forma':'NOUN','ricordo':'NOUN'}
def morph(t):
 if t not in LEX:return []
 return [{'upos':LEX[t],'feats':'VerbForm=Inf' if t in {'giudicare','scoprire','definire'} else ''}]
def flex(t):return []
def slot(t,preps=()):return {'slot':t,'preps':list(preps),'types':[],'optional':False}
class Test(unittest.TestCase):
 def test_nominal_nested_inf(self):self.assertTrue(slot_fits(slot('object'),'la capacità di giudicare'.split(),morph,flex))
 def test_free_relative(self):self.assertTrue(slot_fits(slot('object'),'ciò che resta da scoprire'.split(),morph,flex))
 def test_bare_inf_not_np(self):self.assertFalse(slot_fits(slot('object'),'giudicare'.split(),morph,flex))
 def test_nested_inf_not_clause(self):self.assertFalse(slot_fits(slot('clausals'),'la capacità di giudicare'.split(),morph,flex))
 def test_empty_article(self):self.assertFalse(slot_fits(slot('object'),['la'],morph,flex))
 def test_unknown_not_obj(self):self.assertFalse(slot_fits(slot('object'),['zzz'],morph,flex))
 def test_preposition_and_inf(self):self.assertTrue(slot_fits(slot('prep_compl',['a']),'a definire la forma'.split(),morph,flex))
 def test_multiarg_not_one(self):
  card={'found':True,'patterns':[{'slots':[slot('object'),slot('prep_compl',['a'])],'text':''}]}
  self.assertEqual(government(card,'la capacità'.split(),'sostituisce','sostituire',morph,flex,lambda *_:False)['state'],'UNKNOWN')
 def test_no_match_unknown(self):
  card={'found':True,'patterns':[{'slots':[slot('object')],'text':''}]}
  self.assertEqual(government(card,['zzz'],'sostituisce','sostituire',morph,flex,lambda *_:False)['state'],'UNKNOWN')
 def test_missing_object(self):
  card={'found':True,'patterns':[{'slots':[slot('object')],'text':''}]}
  self.assertEqual(government(card,[],'sostituisce','sostituire',morph,flex,lambda *_:False)['state'],'NONE')
if __name__=='__main__':unittest.main(verbosity=2)
