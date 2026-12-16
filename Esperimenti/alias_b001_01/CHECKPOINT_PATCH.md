# Checkpoint della patch B001.01

15 dicembre 2026. I 122 testi restano candidati. Il libro non è finito.
Nessun CURRENT, nessun LOCK, nessuna certificazione.

## Numeri

- Testi invariati: 122. Gli identificatori sono gli stessi. Il progetto vero non è stato riscritto.
- Ingressi nel pool: 0. Restano 0 anche dopo una scheda Alias «approvato» con il lucchetto acceso, su uno dei 122 veri.
- Tagli che ricompongono il testo: 122. Sono proposte complete, non un via libera.
- Contratto verificato: 0. Non c'è un contratto di frase già valido. Il controllo delle ventiquattro porte non è stato usato su questi testi.
- Da revisionare: 122.
- Test del plico, rifatti dalla stessa cartella: 13 passati e 2 passati.
- Prova sui 122 veri, in una copia temporanea: passata. «candidato» e «CANDIDATO» restano fuori. Una bozza storica già ammessa, senza marchio di attesa, resta ammessa.
- Impronta del controllo di attesa: a7093dca9638064bcd62006fcf5ff4021f6f533cd3fb62ad1007c746b02f0c8a
- Impronta del controllo del metro: 54ab5273b7ec334a1e7607a80548bf399c1958fc2bf5809778420cabfd6936ad

## Cosa si vede

In Libreria i 122 restano «candidato». L'anteprima dice «in attesa, fuori dal libro».
In Spezza ogni taglio è una proposta che ricompone, segnata da revisionare, con il motivo.
Il pannello delle parole del libro, con questo filtro, è vuoto: 0 forme.

## Perché la bozza vecchia non viene cacciata

Il controllo fornito elenca anche «bozza» tra gli stati da bloccare.
Le schede già nel programma usano quello stato e, se non sono in attesa, devono restare ammesse.
Il divieto nuovo colpisce il lotto in attesa e la parola «candidato», in qualsiasi maiuscolo, anche con il lucchetto.
Conta la frase salvata, non una frase inventata. Se la scheda manca, la frase in attesa resta fuori lo stesso.
Non c'è un secondo ingresso al pool: Spezza, Mix e le pagine passano tutti dallo stesso costruttore.

## La patch e il file intero

Il testo della patch e il file intero fornito coincidono.
Git su Windows aveva solo cambiato i fine riga. È stato tenuto il testo della patch, con i fine riga originali.

## Pacchetto
ZIP ufficiale, riaperto, prove 13 e 2 rifatte dalla cartella estratta:
`Must review/MustReview_B001_01_PATCH_20261215_214915.zip`
SHA256 88716dd8db3308105bdf1365839b1523221c0f11b8a9c938cc08a2bf69041619. 31 file.
Audit CONFERMATO dentro. STOP dopo il collaudo. Non è il libro.

## Rischio

L'annullamento del lotto non è stato rifatto. Non è dimostrato che, dopo le modifiche di oggi, un annullamento non rimetta in piedi una fotografia vecchia. Non è stato eseguito.

## File toccati

- studio/services/alias_b001_staging.py
- studio/services/alias_staging_guard.py
- studio/services/metro_safety.py
- studio/services/alias_b001_lot_note.py
- studio/services/identity_pool.py
- studio/services/split_service.py
- studio/services/library_phrase_view.py
- studio/qml/components/LibraryPreviewPane.qml
- studio/qml/stations/SplitPage.qml
- studio/qml/stations/libraryPhraseFilter.js
- studio/tests/test_alias_b001_patch.py
- Esperimenti/alias_b001_01/incoming/source_index.json
- Esperimenti/alias_b001_01/evidence/libreria_candidati.png
- Esperimenti/alias_b001_01/evidence/spezza_proposta.png
- Evergreen/LMP/RESEARCH_LEDGER.md
- Evergreen/LMP/RESEARCH_LEDGER.jsonl
- Evergreen/COMPONENT_REGISTRY.md
- Evergreen/COMPONENT_REGISTRY.json
