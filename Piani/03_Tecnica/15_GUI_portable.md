# Tracegen Studio — GUI portable (proposta v0.2)

## Prodotto
Un workspace di produzione e controllo, non un programma di revisione manuale. Windows x64, ZIP estraibile con Tracegen.exe, runtime e dipendenze in cartella, avvio senza installazione Python/Java/Qt separata, account, Docker o cloud. Funzioni base offline dopo acquisizione autorizzata delle risorse. Dataset grandi separabili/importabili; dati e cache configurabili con default nella cartella portable scrivibile. Niente scritture fuori repo in sviluppo o fuori cartella autorizzata a runtime; testare policy/permessi e crash recovery. Nessun installer obbligatorio, nessun admin. Build reale su Windows e prova su secondo ambiente pulito se disponibile; non certificare da Linux.

## Template scelto come riferimento: Fluent-inspired workspace
UI desktop contemporanea, sidebar sinistra, header essenziale, area operativa centrale con tabella/canvas, inspector a destra, console/log inferiore richiudibile. Tema dark graphite e accenti salvia/oro discreti ispirati al libro, tema chiaro opzionale, niente decorazioni mistiche che ostacolano la lettura. Stati testuali + icone, non solo colore; verde esclusivamente PASS effettivo. Densità regolabile, 100–150% DPI, tastiera, contrasto e resize. Il concept in Assets è statico, non prova del software. Template di layout originale ispirato ai pattern Fluent, non copia di codice o asset proprietari. QFluentWidgets è riferimento visivo, non dipendenza preapprovata; verificare GPL/condizioni commerciali. Preferenza iniziale per Qt Widgets/PySide6 con stile QSS e componenti nativi, da confermare con spike e licenze, evitando pacchetti di tema non necessari. Confrontare PyInstaller onedir e pyside6-deploy; nessun vincolo di stack prima della prova.

## Viste e funzioni
| Vista | Contenuto e azioni |
|---|---|
| Panoramica | Snapshot, stato fasi/gate, metriche con perimetro, blockers, avvio/ripresa job, prossimo passo |
| Biblioteca | Import fonti autorizzate, diritti, provenienza, dedup, concetti, temi, coverage, ricerca/filtro/export |
| Lessico | Forme/lemmi/sensi, POS, valenza, classi, compatibilità, fonti, UNKNOWN; niente approvazioni arbitrarie |
| Grammatiche | Famiglie, chiusure, start/direzioni, schema, test, esempi, confronto e controesempi |
| Generatore | Parametri N/W, lunghezza, densità, sweep, ottimizzatore, obiettivi e Pareto; riproduzione snapshot |
| Verifica | G0–G3, certificato, spiegazione regole, errori/witness, path reverse, coverage, filtri ed export |
| Tracce | Esplora per concetto/tema/struttura/percorso; anteprima completa, confronto avanti/indietro, metriche e motivi; non elenco di miliardi materializzato |
| Pagine | Rullino, singola/doppia, parole selezionabili, rettangolo, densità e font, anteprima PDF, manifest, verifica round-trip |
| Esporta | PDF, CSV/JSONL, sorgente layout, certificati, snapshot, report, release gate; nessuna esportazione «certificata» con hard UNKNOWN |
| Diagnostica | Risorse, log, dipendenze/licenze, hash, backup/ripristino, copia/ZIP report, guida offline |

## Interazione e prestazioni
Una sorgente di verità (snapshot e DB), GUI chiama servizi del motore, non ricalcola propri verdict. Qt Model/View, QAbstractTableModel, fetch/paginazione e filtri indicizzati; grandi tabelle senza widget per cella. Job fuori thread GUI, messaggi di progress, cancellazione e ripresa verificabile, protezione transazioni, nessun processo orfano. Selezione e ricerca stabili, ordinamento deterministico, ID copiabili, export degli stessi dati visualizzati. Parametri modificati creano nuova revisione e invalidano gate. UI non richiede GPU; monitor RAM/CPU e budget. Non nascondere FAIL o UNKNOWN. Le tracce si enumerano on demand con contatore esatto quando possibile; export massivo con limiti e stima, non materializzare spazio esponenziale.

## Delivery e gate integrati nella roadmap esistente
R00: definire scope GUI e requisiti portable, studio di riferimenti. R01–R02: servizi e contratti dati headless; nessuna GUI fittizia. R03: spike Windows di shell + servizio reale verify + annulla + report, benchmark Qt/packager, approvare stack e design. R04: viste biblioteca, lessico, grammatiche, verifica e tracce su motore reale. R05–R07: generatore, Pareto, progress e diagnostica, snapshot. R08: pagine, export PDF, preview e portable integrato. R10: prova finale clean machine, offline, path Unicode/spazi, backup, prestazioni, DPI, accessibilità, integrazione e licenze. Una fase per volta; eventuali sotto-task solo con GO. Nessuna schermata mockup è accettata come funzione implementata.

## Fonti primarie
[Qt Model/View](https://doc.qt.io/qtforpython-6/overviews/qtwidgets-model-view-programming.html), [Qt deployment](https://doc.qt.io/qtforpython-6/deployment/index.html), [PyInstaller onedir](https://pyinstaller.org/en/stable/operating-mode.html), [PySide6 sorgenti/licenze](https://github.com/pyside/pyside-setup), [QFluentWidgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets), [licenza](https://github.com/zhiyiYo/PyQt-Fluent-Widgets/blob/master/LICENSE), [SQLite FTS5](https://www.sqlite.org/fts5.html). Fonti consultate documentalmente, non pacchetti installati. Verificare ogni modulo Qt e distribuzione (LGPL/GPL/commerciale), licenze di icone, temi e risorse; nessuna decisione di acquisto implicita.
