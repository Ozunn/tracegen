import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'patch'))
import porte_contract_evidence as V
P=json.loads((ROOT/'data/pilot.json').read_text(encoding='utf-8'))
E=json.loads((ROOT/'data/contract_evidence.json').read_text(encoding='utf-8'))
I=json.loads((ROOT/'data/review_items.json').read_text(encoding='utf-8'))
H=(ROOT/'data/review_items.original.sha256').read_text().strip()
class Test(unittest.TestCase):
 def setUp(self):
  self.a=V.index_unique(copy.deepcopy(E['annotations']),'sha256')
 def test_exact_pilot(self):
  r=V.audit(P,E); self.assertEqual(r['contract_counts'],{'ANNOTATED_CONTRACT_PASS':20}); self.assertEqual(r['originals_recovered'],10); self.assertEqual(r['fragments'],25);self.assertEqual(r['admitted'],0)
 def test_unknown_text(self):
  self.assertEqual(V.check_frame(('La memoria','non sostituisce','la capacità di giudicare.'),'NP_V_OBJ',self.a)['status'],'UNKNOWN')
 def test_role_mismatch(self):
  self.assertEqual(V.check_frame(('non sostituisce',"La prontezza dell'ingegno",'la capacità di giudicare.'),'NP_V_OBJ',self.a)['status'],'FAIL')
 def test_agreement(self):
  p=tuple(b[0] for b in P['families'][0]['banks']);self.a[V.digest(p[0])]['number']='Plur'; self.assertEqual(V.check_frame(p,'NP_V_OBJ',self.a)['status'],'FAIL')
 def test_wrong_argument(self):
  p=tuple(b[0] for b in P['families'][3]['banks']);self.assertEqual(V.check_frame(p,'NP_V_OBJ',self.a)['status'],'FAIL')
 def test_incomplete(self):
  p=tuple(b[0] for b in P['families'][4]['banks']);self.a[V.digest(p[0])]['object_present']=False; self.assertEqual(V.check_frame(p,'IMP_BEFORE_INF',self.a)['status'],'FAIL')
 def test_no_inferred_grammar(self):
  p=tuple(b[0] for b in P['families'][0]['banks']);self.a[V.digest(p[0])]['status']='AUTO';self.assertEqual(V.check_frame(p,'NP_V_OBJ',self.a)['status'],'UNKNOWN')
 def test_duplicate(self):
  p=copy.deepcopy(P);p['families'][0]['banks'][0].append(p['families'][0]['banks'][0][0]);self.assertRaises(ValueError,V.audit,p,E)
 def test_stale_review(self):
  p=copy.deepcopy(P);p['families'][0]['banks'][0][0]='La memoria';self.assertRaises(ValueError,V.audit,p,E)
 def decisions(self):
  i=I[0];return {'schema':'tracegen_author_editorial_review_v1','scope':'EDITORIAL_ONLY','items_sha256':H,'decisions':[{'id':i['id'],'kind':i['kind'],'text_sha256':i['sha256'],'decision':'ACCEPT'}]}
 def test_decision_is_editorial_only(self):
  self.assertFalse(V.validate_author_decisions(self.decisions(),I,H)[0]['production_allowed'])
 def test_tampered_decision(self):
  p=self.decisions();p['decisions'][0]['text_sha256']='bad';self.assertRaises(ValueError,V.validate_author_decisions,p,I,H)
 def test_duplicate_decision(self):
  p=self.decisions();p['decisions']*=2;self.assertRaises(ValueError,V.validate_author_decisions,p,I,H)
if __name__=='__main__':unittest.main(verbosity=2)
