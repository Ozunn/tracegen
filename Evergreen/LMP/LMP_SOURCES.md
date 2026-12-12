# LMP — Mappa delle fonti e degli strumenti
Stato: ricerca documentale del 10 dicembre 2026. Non significa risorsa scaricata o integrata. Verificare licenza e release effettive prima dell'uso. I numeri di diverse risorse hanno unità e versioni diverse.

| Risorsa | Collegamento primario | Dati / impiego | Vincolo / azione |
|---|---|---|---|
| Morph-it! | https://parli.di.unito.it/resources_en.html | Forme, lemmi, tratti. Già presente secondo Gate 028. | Verificare file e licenza effettivi; non semantica completa. |
| UniMorph | https://unimorph.github.io/ | Paradigmi e tagset morfologico. Tabella italiano 509574 forme/10009 paradigmi verbali. | Licenza per dataset e mapping, non sommare come forme uniche. |
| AnIta | https://aclanthology.org/L12-1069/ | Analisi morfologica FSA, oltre 110000 lemmi nel paper 2012. | Disponibilità e diritti non verificati: alternativa da studiare. |
| Wiktextract / Wikizionario | https://kaikki.org/itwiktionary/Italiano/index.html ; https://aclanthology.org/2022.lrec-1.140/ | Definizioni italiane, POS, etichette, forme, relazioni ove presenti. | Dati collaborativi; verificare licenza attribuzione/share-alike e qualità record. Filtrare italiano, non tradurre. |
| PAROLE-SIMPLE-CLIPS | https://lari.ilc.cnr.it/en/resources-and-tools/ ; https://www.cnr.it/it/banche-dati-istituti/banca-dati/445/parole-simple-clips-lexicon | Fonologia, morfologia, sintassi, semantica. | Accesso e licenza esatta da verificare per ogni esportazione. |
| CompL-it | https://dspace-clarin-it.ilc.cnr.it/items/fa418547-f25b-42eb-9f65-2bc27e035fb5 | Release 2024: 101795 entrate, 791541 forme riportate, 55713 sensi, 86577 relazioni; complit.ttl.gz 23.7 MB. | CC BY-NC-SA 4.0: non inserire in pipeline commerciale senza autorizzazione. |
| CompL-it 2026 | https://iris.cnr.it/handle/20.500.14243/579201 ; https://iris.cnr.it/handle/20.500.14243/594301 | Tratti e tipi semantici; analisi di connettività, ablation. | Leggere metodi; alcune definizioni assistite da LLM, non trattarle come gold. |
| ItalWordNet | https://www.cnr.it/it/banche-dati-istituti/banca-dati/442/italwordnet-iwn | 49350 synset; relazioni semantiche. | SQL/LMF CC BY-NC-SA; RDF ODC-BY secondo CNR. Verificare diritti contenuto e copertura RDF; valutare RDF prima di NC. |
| MultiWordNet | https://nlplab.fbk.eu/tools-and-resources/lexical-resources-and-corpora/multiwordnet | Synset e allineamenti. | CC BY 3.0 indicata, richiesta accesso; verificare versione e contenuto italiano. |
| T-PAS | https://tpas.unipv.it/ ; https://tpas.unipv.it/user-guide/ | 1164 verbi, 5529 pattern, 180 tipi semantici, 252943 annotazioni. | Sito CC BY-NC 4.0; dataset da verificare; ricerca/consultazione solo se autorizzata, niente promozione commerciale. |
| LexIt | https://www.labcd.unipi.it/progetti/lexit/ ; https://aclanthology.org/L12-1356/ | Slot sintattici, filler, frame e preferenze semantiche distribuzionali. | Accesso/diritti export da verificare. Ricostruibile in parte da UD autorizzato. |
| UD Italiano | https://universaldependencies.org/it/ ; https://universaldependencies.org/ | Tratti, dipendenze, treebank; estrazione statistiche. | Licenze per singolo treebank/versione, no modello neurale richiesto per file annotati. |
| GF RGL | https://www.grammaticalframework.org/doc/ ; https://www.grammaticalframework.org/lib/doc/synopsis/index.html ; https://github.com/GrammaticalFramework/gf-rgl/blob/master/LICENSE | Generazione e analisi simbolica italiana. | BSD/LGPL per componenti RGL, controllare runtime e versione. Non validatore semantico. |
| CoLFIS | https://linguistica.sns.it/CoLFIS/Home.htm | Frequenze di forma/lemma in corpus bilanciato di oltre 3 milioni di parole. | Verificare condizioni specifiche di utilizzo dei file. |
| wordfreq | https://github.com/rspeer/wordfreq | Frequenze Zipf, più fonti, include italiano. | Apache codice, CC BY-SA 4.0 dati e NOTICE specifici; non prova familiarità né correttezza. |
| Flex It | https://github.com/franfranz/Flex_it | Frequenze e classi flessive di nomi/aggettivi. | Verificare licenza dataset. |
| ItAoA | https://pmc.ncbi.nlm.nih.gov/articles/PMC6381031/ | 1957 parole con età acquisizione e variabili correlate. | Misure campionarie, licenza del dataset da verificare. |
| LEXVAR | https://www.istc.cnr.it/it/grouppage/lexvar | 626 nomi, misure psicolinguistiche. | Accesso libero non equivale automaticamente a licenza commerciale. |
| CONcreTEXT | https://pmc.ncbi.nlm.nih.gov/articles/PMC10588859/ | Concretezza contestuale, disambiguazione e variabilità. | Fonte statistica non prova di senso. Verificare diritti corpus. |
| Italian Sensorimotor Norms | https://pmc.ncbi.nlm.nih.gov/articles/PMC10700458/ | 959 parole, dimensioni percettive e motorie. | Uso per ranking, copertura limitata, diritti dati da verificare. |
| ELIta | https://dspace-clarin-it.ilc.cnr.it/items/88cbe366-6add-4128-9d8c-b9c0b57c18f1 | Lessico emozionale 6905 voci incluse emoji. | Solo voci pertinenti, verificare licenza. Non giudice di policy. |
| IconicITA | https://cris.unibo.it/handle/11585/1032070 | 1121 parole, iconicità, studio 2025. | Misura facoltativa, non confondere con significato profondo. |
| AcCompl-it | https://aclanthology.org/2020.evalita-1.69/ | Benchmark di accettabilità/complessità italiana. | Test indipendenti; licenza dati e split da verificare. |
| BLiMP-IT | https://huggingface.co/datasets/NeTSlab/BLiMP-IT | Coppie minime, fenomeni grammaticali, ricerca 2025/26. | Benchmark linguistico, non giudice letterario; verificare licenza/provenienza. |
| OntoLex | https://www.w3.org/2016/05/ontolex/ ; https://www.w3.org/2019/09/lexicog/ | Modello forme, entrate, sensi e sintassi-semantica. | Riferimento interoperabile, non fonte di fatti italiani. |
| PROV-O / SHACL | https://www.w3.org/TR/prov-o/ ; https://www.w3.org/TR/shacl/ | Provenienza e validazione struttura. | Usare standard stabili; JSON/SQL alternativi. |
| DELPH-IN | https://delph-in.github.io/docs/howto/DelphinTutorial_Formalisms/ ; https://delph-in.github.io/docs/howto/DelphinTutorial_Grammars/ | Unificazione strutture di tratti tipizzati e MRS. | Formalismo da studiare, non asserire disponibilità di grammatica italiana completa. |
| Generative Lexicon | https://mitpress.mit.edu/9780262661409/the-generative-lexicon/ | Eventi, argomenti, qualia, polisemia e composizione. | Approccio teorico, non database né validatore universale. |
| KenLM | https://kheafield.com/code/kenlm/ | N-gram, smoothing Kneser-Ney, ranking. | Facoltativo, verificare build Windows/corpus/licenze; no hard constraint da probabilità. |
| DFA minimizzati | https://aclanthology.org/J00-1002/ | Daciuk et al., automi aciclici compatti. | Solo stati equivalenti; parità transizioni e semantica. |
| CP-SAT | https://developers.google.com/optimization/cp/cp_solver/ ; https://or-tools.github.io/docs/pdoc/ortools/sat/python/cp_model.html | Sintesi, vincoli, AddAutomaton. | Già disponibile secondo report; benchmark vero, non wrapper. |
| QFontMetricsF | https://doc.qt.io/qt-6/qfontmetricsf.html | Misura reale ingombro caratteri. | Qt già presente; verificare font, DPI e layout. |

Priorità: (1) audit Morph-it/UD/GF già in repo; (2) fonti semantiche italiane con diritti accertati (Wikizionario, export RDF ItalWordNet/MultiWordNet da valutare); (3) statistiche CoLFIS/wordfreq e UD; (4) risorse NC solo con autorizzazione e separazione; (5) psicolinguistica e ranking dove aggiunge informazione; (6) test su fenomeni italiani e integrazione effettiva. Non installare tutto indiscriminatamente. Misurare copertura e utilità per il progetto, non prestigio della risorsa.

Ulteriori risorse da verificare: DICI-A (https://dici-a.it/, 2025/26, approccio ibrido POS e dipendenze, dispersione e frequenze), metodo https://www.degruyterbrill.com/document/doi/10.1515/cllt-2025-0008/html; CombiNet (https://amsacta.unibo.it/id/eprint/6506/, 1682 combinazioni validate). Non confondere locuzione o collocazione con frase autonoma. UD ISDT e VIT dichiarano CC BY-NC-SA 3.0: non assumerli commercialmente utilizzabili; cercare treebank alternativi con licenza compatibile. Le feature del dataset possono essere confrontate solo nel dominio autorizzato.
