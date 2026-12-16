# Tracegen oggi — presentazione del software

Data della cattura: 16 dicembre 2026.
Questo testo descrive il programma **così com'è adesso**, schermata per schermata.
Non è il libro finito. Non è una certificazione. Non promuove una versione CURRENT.

Le immagini stanno in `Must review/schede_gui/`.
Il PDF con le stesse immagini è `Must review/COME_FUNZIONA_OGGI.pdf`.

## Come leggere il sorgente da Git

Il sorgente di lavoro è pubblico, così un nuovo GPT può aprirlo senza il PC dell'autore.

- Indirizzo: https://github.com/Ozunn/tracegen
- Ramo: `master`
- Copia locale: `git clone https://github.com/Ozunn/tracegen.git`
- Lettura di un file senza clonare: `https://github.com/Ozunn/tracegen/blob/master/` più il percorso, per esempio `studio/qml/main.qml`

Nel deposito pubblico c'è il **testo del programma** (cartella `studio`, contratti in `Evergreen`, esperimenti, questa guida).
Restano **solo sul PC dell'autore**, perché il file `.gitignore` li esclude:

- l'ambiente Python `.venv_tracegen` (si ricostruisce, non è il programma);
- il database vivo `studio/data/project.json`, la copia `studio/data_staging_036/project.json` e gli snapshot in `studio/data/snapshots/`;
- gli archivi zip di Must Review;
- i dump pesanti dei dizionari (sqlite LMP, Morph-it `morphit_048.sqlite`, Wiktionary compresso, UniMorph intero, corpora UD, archivio T-PAS completo);
- chiavi, `.env`, certificati.

Per avviare la finestra sul PC dell'autore: doppio clic su `Avvia_Tracegen.vbs` nella cartella del progetto.
La finestra è lo Studio editoriale, tema scuro, senza console.
In alto a destra si legge sempre: «Offline · sperimentale · non certificato».

## Cos'è, in una frase

Tracegen prepara un libro di pensieri spezzati e ricomposti.
Il libro previsto ha 24 porte, 100 pagine A5, e una densità alta (circa 300 forme diverse per pagina).
Oggi il programma **sa mostrare** il percorso, **sa fermare** ciò che non è ammesso, e **non ha ancora** un libro ufficiale.

Una frase entra nel libro solo se attraversa tutti questi varchi, nell'ordine:

1. è nella Libreria e non è in blacklist;
2. ha un alias ammesso (oppure il testo originale, se il lucchetto dice di usare quello);
3. non è un candidato in sosta (`staging`): i 122 pensieri del lotto Alias B001.01 restano fuori dal pool che mescola;
4. Spezza la taglia in pezzi;
5. Mix compone le porte solo con pezzi ammessi;
6. Qualità tiene quattro giudizi separati (macchina, contratto annotato, proposta GPT, decisione dell'autore);
7. Libro stampa solo da uno snapshot immutabile, lo stesso che finisce nel PDF.

Manca un giudizio e il pezzo **non entra**. Un lucchetto non è un'approvazione. Una proposta di GPT non è la decisione dell'autore. Un contratto annotato che passa non diventa da solo un via libera della macchina.

## Inventario delle finestre

Una sola finestra: `studio/qml/main.qml`, titolo «Tracegen — Editorial Studio», 1366×800, minimo 1100×680.
A sinistra la barra delle stazioni (`studio/qml/components/StationRail.qml`).
A destra una stazione alla volta. Impostazioni copre le stazioni, non è l'ottava stazione di lavoro.

| N. | Nome in barra | Sottotitolo | File | Cosa fa |
| --- | --- | --- | --- | --- |
| 1 | Vocabolario | Parole | `studio/qml/stations/VocabularyPage.qml` | Elenco delle forme, schede, porte del profilo, rastrello, blacklist delle parole |
| 2 | Libreria | Frasi | `studio/qml/stations/LibraryPage.qml` | Sorgenti, frasi, pulizia, blacklist delle frasi |
| 3 | Alias | Alias | `studio/qml/stations/AliasPage.qml` | Riscrittura del pensiero, lucchetto, import ed export del lotto |
| 4 | Spezza | Token | `studio/qml/stations/SplitPage.qml` | Taglio della frase in pezzi e pool di parole del libro |
| 5 | Mix | Componi | `studio/qml/stations/MixPage.qml` | Porte, mescolamento, formato, scala, pesi. Non stampa |
| 6 | Qualità | Verifica | `studio/qml/stations/QualityPage.qml` | Quattro letture e diagnostica. Non approva da sola |
| 7 | Libro | Prova | `studio/qml/stations/BookPage.qml` | Anteprima del bifoglio e PDF diagnostico |
| — | Impostazioni | Guide | `studio/qml/stations/SettingsPage.qml` | Guide e ripristino del layout. Non tocca i libri |

Barra comune, sempre visibile:

- clic su una voce 1–7: apre quella stazione e chiude Impostazioni;
- rotella sulla barra: scorre le stazioni;
- ingranaggio in basso: «Impostazioni e guide»;
- freccia circolare sotto l'ingranaggio: «Ripristina impostazioni UI» (layout, non cancella frasi né blacklist);
- in testata, X: «Chiudi Studio» (anche Esc, se Impostazioni è chiusa);
- Esc con Impostazioni aperta: torna allo Studio.

## Pipeline, pezzo per pezzo

```
Libreria (frase)
    -> Alias (testo da usare, oppure originale lucchettato)
        -> filtro di sosta (identity_pool.staging_pool_reason)
            -> Spezza (split_service.rebuild_tokens)
                -> pool di token
                    -> Mix (legge il pool già scritto; non rifà il veto da solo)
                        -> Qualità (quattro strati)
                            -> snapshot immutabile
                                -> PDF dallo stesso snapshot
```

File che tengono i varchi:

- `studio/services/identity_pool.py` — decide se una scheda può entrare nel pool. Un candidato con `staging_lot` resta fuori anche se la scheda Alias è segnata approvata o lucchettata. Il controllo avviene **prima** del lucchetto.
- `studio/services/split_service.py` — `rebuild_tokens` chiama quel filtro su ogni frase e salta le frasi in sosta.
- `studio/services/alias_b001_staging.py` — importa il lotto `alias_b001_01` e tiene **un solo** diario di annullamento (`alias_staging_undo`). Un secondo import sostituirebbe il diario del lotto vivo: per questo i 42 pensieri nuovi restano in riserva, non nel progetto vivo.
- `studio/services/alias_b001_diagnostic.py` — giudizi del pilota. Chiama il giudice con struttura «N» solo se il contratto della porta è `NP_V_OBJ` (porte A, B, C). Porte D ed E non vengono forzate in soggetto-verbo-oggetto: restano indecise per la macchina (`frame_non_coperto_dal_motore`).
- `studio/services/porte_argument_shape.py` e `porte_contract_evidence.py` — forma degli argomenti e contratto annotato. Un passaggio annotato non diventa un passaggio della macchina.
- `studio/services/alias_b001_book_current.py` — anteprima Libro e export «Esporta PDF» della stazione Libro passano dallo stesso generatore diagnostico.
- `studio/services/book_service.py` — `load_oracle_book` e `export_oracle_pdf` usano quel generatore. `export_pdf_stub` è un'altra strada (snapshot di Mix) e non va confusa con il PDF dell'oracolo.
- La promozione a CURRENT è bloccata (`promote_current_blocked`).

Contratto di prodotto, da leggere nel sorgente e non da sostituire con questo riassunto: `Evergreen/CONTRATTO_PIPELINE_EDITORIALE.md`.

## 1. Vocabolario

Immagine: `schede_gui/01_VOCABOLARIO.png`.
Pannello blacklist aperto: `schede_gui/01b_VOCAB_BLACKLIST.png`.

Quattro schede interne:

| Scheda | A cosa serve |
| --- | --- |
| Elenco parole | Forme italiane, stato, parte del discorso, esclusione |
| Porte profilo | Quali informazioni della parola sono note, rinviate o non applicabili |
| Schede LMP | La scheda lunga della parola selezionata |
| Rastrello | Parole che il rastrello ha già estratto dalle frasi |

Pulsanti e gesti di questa stazione:

| Controllo | Funzione |
| --- | --- |
| Chip «Restanti» | Quante forme italiane sono ancora usabili (non in blacklist). Nella cattura del 16/12 si legge 239119 |
| Chip «Escluse» | Quante forme sono in blacklist. Nella cattura si legge 165663 |
| Icona aggiorna | Ricarica la scheda aperta (elenco, porte, schede o rastrello) |
| Tendina «Tutti / Solo restanti» | Mostra tutto l'elenco oppure solo le forme ancora usabili |
| Casella «Escluse in grigio» | Le forme escluse restano visibili ma attenuate |
| Tendina «Solo italiane» | Limita l'elenco alle forme italiane |
| Campo «Filtra forma o lemma» | Cerca una parola |
| Paginazione | Scorre le pagine dell'elenco. Nella cattura: pagina 1 di 2899 |
| Icona divieto sulla riga | Mette o toglie la forma dalla blacklist |
| Tasto B sulla riga selezionata | Stesso gesto: mette o toglie la blacklist |
| Maniglia a destra / pannello | Apre la scheda della parola |
| Esc | Chiude il pannello della parola. Se il pannello è chiuso, Esc chiude lo Studio |

Avviso fisso in pagina: un verbo senza scheda si ridimensiona, non è illegittimo, può essere riassegnato o riesaminato. Una scheda non verifica il senso. Morph-it è morfologia, non un dizionario del solo libro.

## 2. Libreria

Immagine: `schede_gui/02_LIBRERIA.png`.

Quattro schede interne: **Sorgenti**, **Frasi**, **Pulizia**, **Blacklist frasi**.

Nella cattura del 16/12 la scheda Frasi mostra i chip: 784 in vista, 662 omesse, 1692 non attive.
Il riquadro dei semi dice: 72 semi in elenco, 57 riflessioni, 15 consigli, 0 nel libro. Non sono già validi.

Pulsanti della testata:

| Icona | Funzione |
| --- | --- |
| Freccia in giù | «Importa file esterni» |
| Più | «Importa tutte le sorgenti validate» |

Sulla scheda Frasi:

| Controllo | Funzione |
| --- | --- |
| Anche non attive | Include le frasi non attive |
| Solo non attive | Mostra soltanto quelle |
| Solo residui | Mostra soltanto i residui |
| Lente | «Scansiona residui» (OCR e spazzatura) |
| Aggiorna | Ricarica l'elenco |
| Campo cerca | Cerca nel testo o nella provenienza |
| Frecce e numeri di pagina | 20 frasi ammesse per pagina |

Sulla frase aperta a destra:

| Icona | Funzione |
| --- | --- |
| Lucchetto | Salva la frase dal rastrello (parole). Non è un'approvazione e non toglie la blacklist |
| Scintilla | Apre questa frase in Pulizia |
| Cartella | Apre la cartella della sorgente |
| Maglia | Apre la stessa frase in Alias |
| Cestino | Elimina: blacklist delle frasi più rimozione |

Pulizia (`LibraryPuliziaPanel.qml`), quando si apre quella scheda:

| Controllo | Funzione |
| --- | --- |
| Scansiona libreria | Percorre tutta la Libreria, non solo la prima pagina |
| Strumenti OCR / Nascondi OCR | Mostra o nasconde gli strumenti di lettura sporca |
| Seleziona filtrate | Seleziona le righe del filtro attuale |
| Pulisci selezione | Pulisce il testo selezionato |
| Elimina selezionate | Mette in blacklist le frasi scelte |
| Lock selezionate | Applica il lucchetto al gruppo |
| Analizza OCR, nel dettaglio | Rilegge il ritaglio |
| Vedi in Frasi | Torna alla scheda Frasi su quella riga |

Nella cattura, la frase 1 è «Ci avviciniamo al grande, solo quando siam grandi in umiltà», provenienza Tagore, unità `ITALIAN_LIBRARY9`, stato ammissibile, lock attivo. È un esempio di patrimonio, non un pensiero già nel libro.

## 3. Alias

Immagine: `schede_gui/03_ALIAS.png`.

Qui si decide il testo che le fasi successive useranno. L'anteprima a sinistra è l'originale. A destra c'è l'alias, oppure l'originale se non c'è ancora una bozza.

Nella cattura: chip «1756 nascosti», casella «Mostra nascosti» spenta, molte righe con etichetta «Mancante» e la nota «senza alias». La frase 1 mostra l'originale perché non c'è una bozza. I semi non sono alias e non sono ammessi.

| Controllo | Funzione |
| --- | --- |
| Mostra nascosti | Rivela le righe nascoste e ricarica |
| Scintilla | «Genera bozze»: salta i lucchetti e non produce testi troppo simili |
| Freccia su | «Esporta batch» |
| Freccia giù | «Importa batch» |
| Aggiorna | Ricarica l'elenco |
| Campo cerca | Cerca nell'originale o nell'alias |
| Matita | Modifica il testo |
| Lucchetto | Non rigenerare questa riga e usa questo testo nelle fasi successive. Non è l'ammissione al libro |
| Etichetta «Mancante» | Non c'è ancora un alias |

Il lotto vivo `alias_b001_01` (122 pensieri, stato candidato) è in sosta. Spezza li vede come «taglio da revisione» e non li mette nel pool che Mix può usare. Un secondo lotto di 42 pensieri è stato provato su una copia: i 122 restano intatti, i 42 non sono stati scritti nel progetto vivo, perché il diario di annullamento è uno solo.

## 4. Spezza

Immagine: `schede_gui/04_SPEZZA.png`.

Sinistra: frasi spezzate. Destra: parole uniche del pool del libro, in ordine A–Z.

Nella cattura del progetto vivo: 606 frasi spezzate a sinistra, 194 forme a destra, contatore in basso «194 forme · 606 frasi». Le frasi del lotto in sosta compaiono con «Taglio da revisione» e il motivo «contratto non provato». Restano visibili. Non sono pezzi liberati. Il riquadro in alto dice: semi 72, pezzi liberati 0. Un seme non si spezza per essere mescolato.

| Controllo | Funzione |
| --- | --- |
| Solo approvati | Mostra soltanto i tagli approvati |
| Bozze sperimentali | Mostra le bozze sperimentali |
| Forbici | «Spezza alias in token»: ricalcola i pezzi |
| Libro aperto | «Apri Vocabolario» |
| Campo filtra | Filtra per frase o per forma |
| Chip della parte del discorso (NOUN, VERB, ADV, UNKNOWN) | Etichetta morfologica della forma. UNKNOWN non è un via libera |
| Chip LMP | Morph è pronto per Mix. Se Morph è UNKNOWN, la forma non passa |
| ×N | Quante volte la forma compare |
| Icona divieto | Mette o toglie la forma dalla blacklist |

Riconoscere un verbo non significa che la frase sia grammaticalmente valida.

## 5. Mix

Immagine: `schede_gui/05_MIX.png`.

La pagina è lunga. In alto c'è il mescolamento dei pensieri interi. Sotto, le porte A–Z. In fondo, l'anteprima diagnostica. Il motore precedente è nominato e **non stampa il libro**.

Nella cattura, l'anteprima diagnostica elenca le porte A–E con le coordinate del pilota (1-1-1, 1-1-2, 2-1-1, 2-1-2) e segna le porte F–Z come vuote. Ammesse: 0. «Mescola non è stato premuto.»

| Controllo | Funzione |
| --- | --- |
| Play, sul motore precedente | Non genera il libro. Il suggerimento dice: nessuna porta è pronta |
| Quadrato | Annulla l'operazione in corso |
| Lettere A–Z | Scelgono la porta di cui si legge il censimento |
| Mescola | Mescola i pensieri interi all'intensità ufficiale 100. Non è un sorteggio e non si abbassa. Nella cattura non è stato premuto |
| Annulla | Annulla l'ultimo mescolamento |
| Ripristina | Torna alla disposizione precedente |
| Cursori formato KDP, scala libro, pesi | Anteprima mentre si trascinano; il salvataggio è al rilascio. I pesi non inventano forme e non si azzerano a vicenda |

Target scritto in pagina: parole per pagina è una misura tipografica; forme per simbolo è la densità di prodotto (obiettivo circa 300; avviso morbido sopra 120). Il pilota diagnostico è molto sotto quel numero. Non si riempie con parole inventate.

## 6. Qualità

Immagine: `schede_gui/06_QUALITA.png`.

In alto, il pannello «Incroci del pilota diagnostico» tiene le quattro letture separate. Sotto, le schede della verifica di Mix: Panoramica, Pensieri, Simboli, Percorsi, Diagnostica.

Sul pilota di 20 combinazioni (10 pensieri, 25 pezzi, 5 porte A–E, 4 combinazioni per porta), la cattura del 16/12 mostra:

| Lettura | Risultato | Cosa significa |
| --- | --- | --- |
| Macchina | 10 forma accettata, 0 rifiuti, 10 indecisi | Solo le porte A, B, C possono ricevere il giudice a struttura N. Due combinazioni della porta B sono indecise perché «cura» è insieme nome e verbo. Non è un successo |
| Contratto annotato | 20 passaggi | Annotazione, non via libera della macchina |
| Proposta GPT | 16 accettazioni proposte, 4 revisioni | Tutte e 4 le revisioni sono sulla porta D. Proposta, non approvazione |
| Decisione dell'autore | Assente | Non è stata inventata |
| Ammesse al libro | 0 | Nessuna combinazione è nel libro |

Le porte D (forma `NP_V_A_INF`) ed E (forma `IMP_BEFORE_INF`) non sono state forzate dentro soggetto-verbo-oggetto. Per la macchina restano indecise, con la ragione `frame_non_coperto_dal_motore`.

| Controllo | Funzione |
| --- | --- |
| Lente | «Esegui verifiche» sul resoconto di Mix. Se è occupato, il suggerimento dice «Verifica in corso» |
| Quadrato | «Annulla» |
| Schede Panoramica, Pensieri, Simboli, Percorsi, Diagnostica | Cambiano il resoconto, non il giudizio del pilota |
| Copia, in Diagnostica | «Copia diagnosi JSON». Nessuna credenziale |

Il riquadro sotto il pilota («Coppie troppo simili», «15 verbi sono equivalenti») appartiene al resoconto precedente del patrimonio, non alle 20 combinazioni del pilota. Va letto come un altro misuratore, non come il voto di queste 20 frasi.

## 7. Libro

Immagine: `schede_gui/07_LIBRO.png`.

Mostra il bifoglio del PDF diagnostico, non la versione ufficiale.
Nella cattura: fascia «Prova diagnostica, non versione ufficiale.»
Copertina «L'ORACOLO DELLE TRACCE», «Ventiquattro porte», «DIAGNOSTICO · 5 porte candidate».
Pagina destra: «Il gesto / Tre scelte, un pensiero», pagina 2.
In basso: bifoglio 1 di 50, zoom 100%.
Il piede cita l'impronta del diagnostico `d7b80186100c90188c30ae28ac1f69414c9fd7cb4bff79b94ac0f3a3c3573b0a` e lo snapshot `21be9cfc849b41ae9b96717aaa7bd3d8`.

Quel PDF e quello snapshot sono lo stesso oggetto: l'anteprima e l'export della stazione Libro passano da `alias_b001_book_current`. Il file è `Esperimenti/alias_b001_01/prova_positiva/Oracolo_B001_01_DIAGNOSTICO.pdf` (100 pagine A5, 419,53 × 595,28 punti). Diciannove porte restano vuote nel testo di prova; il generatore ufficiale rifiuterebbe le porte vuote, quindi questa stampa usa il generatore diagnostico e non sostituisce quello ufficiale.

| Controllo | Funzione |
| --- | --- |
| Sole | «Il foglio resta chiaro, come nel PDF» |
| Aggiorna | «Ricarica libro» |
| Libro aperto | «Esporta PDF» (lo stesso diagnostico, non un altro file) |
| Freccia indietro | «Annulla ultima scelta» |
| Freccia su | «Promuovi a CURRENT»: bloccato. Non crea la versione ufficiale |
| Freccia circolare | «Ricomincia traccia» |
| Zoom, cursore | Ingrandisce il foglio già impaginato, fino al 400%, senza spostare le parole |
| Freccia sinistra / destra | Bifoglio precedente / successivo |

## Impostazioni

Immagine: `schede_gui/08_IMPOSTAZIONI.png`.

Titolo: «Impostazioni e guide». Sottotitolo: non tocca CURRENT né i libri certificati.

| Voce dell'indice | Cosa spiega |
| --- | --- |
| Percorso 1–7 | Come muoversi nello Studio |
| Ruoli (VERB...) | Etichette grammaticali |
| Schede LMP | Stati di una porta: OBSERVED, VALIDATED_SOURCE, NOT_APPLICABLE, DEFERRED, UNKNOWN |
| Blacklist | Escludere parole |
| Mix | Densità e patrimoni A/B |
| Preferenze UI, freccia circolare | «Ripristina layout. Non cancella frasi o blacklist.» |
| Freccia indietro e X | Tornano allo Studio |

Significato degli stati, come scritto nella guida:

- OBSERVED: letto dal dizionario Morph sulla forma;
- VALIDATED_SOURCE: preso da una fonte esterna (FlexIt, UniMorph, T-PAS, UD, WordNet e simili);
- NOT_APPLICABLE: la casella non riguarda quella parola;
- DEFERRED: analisi rinviata di proposito, non un errore e non «manca Morph»;
- UNKNOWN: il dato servirebbe ma non c'è. Non si inventa.

T-PAS non è un prerequisito commerciale. Una scheda T-PAS mancante non è, da sola, un errore dimostrato.

## Stato del pilota, distinto dalla Libreria intera

Due numeri convivono e non vanno mescolati.

**Libreria e Vocabolario interi** (cattura GUI del 16/12, copia del progetto vivo): migliaia di forme, centinaia di frasi spezzate visibili, 72 semi, 0 semi nel libro, 1756 alias nascosti. È il patrimonio. Non è il pilota.

**Pilota diagnostico B001** (10 pensieri reali presi dai 122, 25 pezzi, 20 combinazioni): macchina 10 / 0 / 10, contratto annotato 20, proposta GPT 16 e 4 revisioni sulla porta D, autore assente, ammesse 0. PDF e snapshot con l'impronta scritta sopra. Densità lontana da 300 forme per pagina.

I 122 candidati del lotto vivo restano in sosta. I 42 nuovi sono in riserva (`Esperimenti/alias_b001_02/evidence/reserve_42.json`), non importati nel progetto vivo.

## Cosa un GPT non deve concludere

- Il PDF da 100 pagine è una prova di stampa, non il libro ufficiale.
- 10 forme accettate dalla macchina non sono 10 frasi nel libro.
- Il passaggio del contratto annotato non è il passaggio della macchina.
- La proposta GPT non è la firma dell'autore.
- Porre D ed E dentro soggetto-verbo-oggetto per farle «passare» è vietato.
- Un vecchio rifiuto diventato indeciso non è un successo.
- Premere Mescola durante una cattura non fa parte della descrizione: nella foto non è stato premuto.
- Non si certifica, non si promuove CURRENT, non si installa un modello linguistico dentro il programma.

## Dove guardare nel sorgente, in ordine

1. `studio/qml/main.qml` e `studio/qml/components/StationRail.qml` — finestra e barra.
2. `studio/qml/stations/` — una cartella, una stazione. I suggerimenti dei tasti sono i `tip:` degli `IconButton`.
3. `studio/services/identity_pool.py` poi `split_service.py` — il varco della sosta.
4. `studio/services/alias_b001_staging.py` — import e annullamento del lotto.
5. `studio/services/alias_b001_diagnostic.py` — le quattro letture del pilota.
6. `studio/services/book_service.py` e `alias_b001_book_current.py` — anteprima e PDF.
7. `Evergreen/CONTRATTO_PIPELINE_EDITORIALE.md` — la regola del libro, più larga di questa guida.
