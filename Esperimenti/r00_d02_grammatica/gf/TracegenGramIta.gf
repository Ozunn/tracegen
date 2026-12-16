concrete TracegenGramIta of TracegenGram = open
  SyntaxIta, ParadigmsIta, BeschIta, Prelude
in {
lincat
  Phrase = Utt ; Sentence = S ; Clause = Cl ; NounP = NP ; VerbP = VP ;
  CommN = CN ; AdjP = AP ; Determ = Det ; Noun = N ; Adj = A ;
  Verb = V ; Verb2 = V2 ; Polar = Pol ;
lin
  PredNPVP np vp = mkCl np vp ;
  UseClPol p cl = mkS p cl ;
  UtterS s = mkUtt s ;
  DetCN d cn = mkNP d cn ;
  AdjCN ap cn = mkCN ap cn ;
  UseN n = mkCN n ;
  UseA a = mkAP a ;
  UseV v = mkVP v ;
  ComplV2 v2 np = mkVP v2 np ;
  PosPol = positivePol ;
  NegPol = negativePol ;
  theSg_Det = theSg_Det ; thePl_Det = thePl_Det ;
  aSg_Det = aSg_Det ; aPl_Det = aPl_Det ; every_Det = every_Det ;
  tempo_N = mkN "tempo" ; ferita_N = mkN "ferita" ; sogno_N = mkN "sogno" ;
  strada_N = mkN "strada" ; memoria_N = mkN "memoria" ; ricordo_N = mkN "ricordo" ;
  silenzio_N = mkN "silenzio" ; distanza_N = mkN "distanza" ;
  dubbio_N = mkN "dubbio" ; mondo_N = mkN "mondo" ; parola_N = mkN "parola" ;
  forma_N = mkN "forma" ; ascolto_N = mkN "ascolto" ; quiete_N = mkN "quiete" ;
  paura_N = mkN "paura" ;
  nuovo_A = mkA "nuovo" ; fragile_A = mkA "fragile" ;
  curare_V2 = mkV2 (mkV "curare") ;
  aprire_V2 = mkV2 (mkV (aprire_102 "aprire")) ;
  custodire_V2 = mkV2 (mkV "custodire") ;
  trasformare_V2 = mkV2 (mkV "trasformare") ;
  nascondere_V2 = mkV2 (mkV "nascondere") ;
  cambiare_V = mkV "cambiare" ;
  nascere_V = essereV (mkV "nascere") ;
  pesare_V = mkV "pesare" ;
  u1 = mkUtt (mkS positivePol (mkCl (mkNP theSg_Det (mkCN tempo_N)) (mkVP curare_V2 (mkNP thePl_Det (mkCN ferita_N))))) ;
  u2 = mkUtt (mkS positivePol (mkCl (mkNP thePl_Det (mkCN sogno_N)) (mkVP aprire_V2 (mkNP aPl_Det (mkCN nuovo_A (mkCN strada_N)))))) ;
  u3 = mkUtt (mkS positivePol (mkCl (mkNP theSg_Det (mkCN memoria_N)) (mkVP custodire_V2 (mkNP aPl_Det (mkCN ricordo_N))))) ;
  u4 = mkUtt (mkS positivePol (mkCl (mkNP theSg_Det (mkCN silenzio_N)) (mkVP cambiare_V))) ;
  u5 = mkUtt (mkS negativePol (mkCl (mkNP every_Det (mkCN distanza_N)) (mkVP nascere_V))) ;
}
