abstract TracegenGram = {
  flags startcat = Phrase ;
  cat
    Phrase ; Sentence ; Clause ; NounP ; VerbP ; CommN ; AdjP ; Determ ;
    Noun ; Adj ; Verb ; Verb2 ; Polar ;
  fun
    PredNPVP : NounP -> VerbP -> Clause ;
    UseClPol : Polar -> Clause -> Sentence ;
    UtterS : Sentence -> Phrase ;
    DetCN : Determ -> CommN -> NounP ;
    AdjCN : AdjP -> CommN -> CommN ;
    UseN : Noun -> CommN ;
    UseA : Adj -> AdjP ;
    UseV : Verb -> VerbP ;
    ComplV2 : Verb2 -> NounP -> VerbP ;
    PosPol : Polar ;
    NegPol : Polar ;
    theSg_Det, thePl_Det, aSg_Det, aPl_Det, every_Det : Determ ;
    tempo_N, ferita_N, sogno_N, strada_N, memoria_N, ricordo_N : Noun ;
    silenzio_N, distanza_N, dubbio_N, mondo_N, parola_N, forma_N : Noun ;
    ascolto_N, quiete_N, paura_N : Noun ;
    nuovo_A, fragile_A : Adj ;
    curare_V2, aprire_V2, custodire_V2, trasformare_V2, nascondere_V2 : Verb2 ;
    cambiare_V, nascere_V, pesare_V : Verb ;
    u1, u2, u3, u4, u5 : Phrase ;
}
