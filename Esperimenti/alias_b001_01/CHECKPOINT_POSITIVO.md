# Checkpoint del percorso positivo B001.01

15 dicembre 2026. Il libro non è finito. Nessuna certificazione. Nessun CURRENT. I 122 candidati restano in attesa. Ammesse: 0.

## Cosa si raggiunge

- I 10 originali sono raggiungibili: sì. Identificatore, testo e impronta coincidono con lo staging vero e con il file del plico. I pensieri non sono stati riscritti.
- Tuple: 20. Porte A–E, ciascuna 2×1×2. Frammenti distinti: 25. Riflessioni: 16. Consigli: 4.
- Giudizio vero, struttura soggetto-verbo-complemento già nota al programma: forma accettata 8, FAIL 4, UNKNOWN 8. Il senso è sconosciuto su tutte e 20. Nessuna è ammessa al libro.
- Decisioni umane: mancano. Il file HTML non è stato compilato. L'anteprima resta diagnostica.
- Densità vera: 71 forme distinte in tutto il pilota, circa 0,7 per pagina. Non è il bersaglio di 300 forme per pagina.

## Perché si ferma

- Quattro frasi sono rifiutate perché il verbo non regge il complemento (`sostituire`, `esaurire`).
- Quattro restano sconosciute perché manca la scheda del verbo `contribuire`.
- Quattro restano sconosciute perché il pezzo centrale è «prima di», non un verbo finito.
- Anche dove la forma è accettata, il senso del complemento non è chiuso. Non è un via libera.
- Il taglio delle tre banche è una proposta. Non è un taglio verificato e non entra nel pool. Nel pool dei 122 ci sono 0 parole.

## PDF

- File nuovo, generato dal comando sul renderer del plico, non copiato.
- Impronta: `54fd5e8ede984085ae61db2d1822c34dc662d66e773828e0ec246ebc1f29721a`
- Non coincide con il PDF di GPT (`f3a14d62…`). Il renderer nel programma usa reportlab 5.1.3: i byte cambiano, i controlli no.
- Controlli sul file nuovo: 100 pagine A5, 25 frammenti, 20 testi, 10 originali identici, 4 consigli, produzione disattivata.
- Istantanea diagnostica: `b08eb22a71934a07b8970c478703c200`. Non ripristina istantanee vecchie.

## Pacchetto
ZIP ufficiale, riaperto: `Must review/MustReview_B001_01_POSITIVO_20261215_225743.zip`.
SHA256 438ce5f88a82a4b3684151f49d95a9d0b1f15e748dd048dcacd31896a143c0ae. 25 file.
Il PDF dentro ha l'impronta 54fd5e8e. Il verdetto indipendente è dentro: CONFERMATO, solo l'anteprima.
STOP dopo il collaudo del ponte. Non è il libro. Nessuna certificazione.

## Prove e limiti

- Le 8 prove di annullamento sono state rifatte sul sorgente vivo, in una cartella temporanea: passate. L'annullamento non rimette l'istantanea vecchia.
- Prova di annullamento sul progetto vivo: non eseguita.
- Impronta del progetto vivo, prima e dopo: `d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd`. Invariata.
- Nella finestra scura si leggono Libreria (0 ammesse, anteprima diagnostica), Spezza (tre banche, 0 parole nel pool), Mix (5 porte e 19 vuote), Qualità (la causa di ogni incrocio), Libro (il PDF nuovo, piede «prova diagnostica, non versione ufficiale»).
- Mescola non è stato premuto. La riga «motore precedente: VALIDA» in Qualità è un resoconto vecchio, non questo pilota.

## File toccati

- `studio/services/alias_b001_diagnostic.py`
- `studio/services/alias_b001_diagnostic_book.py`
- `studio/services/library_phrase_view.py`
- `studio/services/split_service.py`
- `studio/services/book_service.py`
- `studio/bridge_fase7.py`
- `studio/qml/stations/LibraryPage.qml`
- `studio/qml/stations/libraryPhraseFilter.js`
- `studio/qml/stations/SplitPage.qml`
- `studio/qml/stations/QualityPage.qml`
- `studio/qml/stations/BookPage.qml`
- `studio/qml/components/LibraryBrowsePane.qml`
- `studio/qml/components/MixOracleCensus.qml`
- `studio/qml/components/QualityB001Panel.qml`
- `studio/qml/components/qmldir`
- `studio/tests/grab_b001_positivo.py`
- `Esperimenti/alias_b001_01/prova_positiva/replay/test_undo_vivo.py`
- `Esperimenti/alias_b001_01/prova_positiva/evidence/` (giudizi, istantanea, PDF, pagine, catture)
- `Evergreen/COMPONENT_REGISTRY.md`
- `Evergreen/COMPONENT_REGISTRY.json`
- `Evergreen/LMP/RESEARCH_LEDGER.md`
- `Evergreen/LMP/RESEARCH_LEDGER.jsonl`
