-- Abstract Tracegen D02-B: dominio Level A (+ espansione lessicale)
abstract TracegenGram = {
  flags startcat = Phrase ;
  cat
    Phrase ; Sentence ; Clause ; NounP ; VerbP ; CommN ; AdjP ; Determ ;
    Noun ; Adj ; Verb ; Verb2 ;
  fun
    PredNPVP : NounP -> VerbP -> Clause ;
    UseCl : Clause -> Sentence ;
    UtterS : Sentence -> Phrase ;
    DetCN : Determ -> CommN -> NounP ;
    AdjCN : AdjP -> CommN -> CommN ;
    UseN : Noun -> CommN ;
    UseA : Adj -> AdjP ;
    UseV : Verb -> VerbP ;
    ComplV2 : Verb2 -> NounP -> VerbP ;
    theSg_Det : Determ ;
    thePl_Det : Determ ;
    aSg_Det : Determ ;
    aPl_Det : Determ ;
    every_Det : Determ ;
    tempo_N : Noun ;
    ferita_N : Noun ;
    sogno_N : Noun ;
    strada_N : Noun ;
    memoria_N : Noun ;
    ricordo_N : Noun ;
    silenzio_N : Noun ;
    distanza_N : Noun ;
    quiete_N : Noun ;
    mondo_N : Noun ;
    dubbio_N : Noun ;
    parola_N : Noun ;
    forma_N : Noun ;
    ascolto_N : Noun ;
    nuovo_A : Adj ;
    curare_V2 : Verb2 ;
    aprire_V2 : Verb2 ;
    custodire_V2 : Verb2 ;
    cambiare_V : Verb ;
    nascere_V : Verb ;
    pesare_V : Verb ;
    u1 : Phrase ;
    u2 : Phrase ;
    u3 : Phrase ;
    u4 : Phrase ;
    u5 : Phrase ;
}
