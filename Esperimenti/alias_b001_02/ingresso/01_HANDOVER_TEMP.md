# Handover temporaneo — cosa resta da fare

Documento di questa fase, non una regola permanente. Fatti, poi proposte. Il libro non è finito.

## Stato di partenza e stato di arrivo

All'inizio di B001.02 il pilota diagnostico aveva, secondo il foglio vecchio del plico, 8 forme accettate, 4 rifiuti e 8 non decise, e un PDF con impronta `54fd5e8e`. Quel foglio è rimasto in `evidence/pdf_audit.json` solo come traccia del plico.

Alla fine, rimisurato da un controllo che non ha scritto il codice: 10 accettate, 0 rifiuti, 10 non decise. Il contratto annotato passa su tutte e 20 le combinazioni e non apre il libro. La proposta già scritta da GPT è 16 accettazioni e 4 revisioni sulla porta D. L'autore non ha deciso. Nessuna combinazione è stampabile. Il PDF di oggi ha impronta `d7b80186…` e lo stesso valore sta nello snapshot. Il progetto vivo ha ancora impronta `d1442a02…`: i 122 testi del lotto precedente non sono cambiati e i 42 nuovi non ci sono.

Due combinazioni della porta B che la macchina prima accettava (1-1-2 e 2-1-2) ora sono indecise, perché «cura» è insieme nome e verbo. Il controesempio «Il coraggio dipende la volontà» era un rifiuto e ora è indeciso. Non sono successi. Quattro vecchi rifiuti hanno oggi solo la forma accettata (B 1-1-1, B 2-1-1, C 1-1-2, C 2-1-2): il senso resta sconosciuto e non entrano.

## Cosa è cambiato, e perché

Le porte A, B e C usano la forma nome-verbo-oggetto. La macchina le giudica con la struttura «N». Le porte D ed E hanno un'altra forma (infinito dopo una preposizione, oppure imperativo prima dell'infinito). Il motore vecchio non ha una cornice per quelle forme, quindi restano non decise, con la ragione `frame_non_coperto_dal_motore`. Non sono state forzate dentro soggetto-verbo-oggetto per farle risultare accettate.

In Qualità le quattro letture restano separate: macchina, contratto annotato, proposta GPT, decisione dell'autore. Un passaggio annotato non diventa un passaggio della macchina. Una proposta non diventa una firma.

L'anteprima della stazione Libro e il tasto Esporta PDF passano dallo stesso generatore diagnostico (`alias_b001_book_current`). Il generatore ufficiale rifiuta le porte vuote: questa stampa è diagnostica, non lo sostituisce. Diciannove porte restano vuote. La promozione a CURRENT resta bloccata.

## Perché i 42 non sono nel progetto

`import_lot`, in `studio/services/alias_b001_staging.py`, scrive un solo giornale `proj["alias_staging_undo"]`. Una seconda importazione cancellerebbe la possibilità di annullare i 122 già presenti. I 42 sono stati provati su una copia: entrano, non duplicano, non ricevono il permesso di stampa. Nel vivo non sono stati scritti. La prova è `evidence/reserve_42.json` e il controllo dell'audit. Prima di importarli serve un giornale che si aggiunge, non uno che sostituisce.

## Architettura, in breve

La frase sta in Libreria. Alias decide il testo. Il filtro di sosta (`identity_pool.staging_pool_reason`) scatta dentro `split_service.rebuild_tokens`, prima del lucchetto. I 122 candidati restano visibili in Spezza e fuori dal pool che Mix può usare. Mix non rifà quel veto da solo: legge il pool già scritto. Qualità non ammette. Libro mostra il PDF diagnostico dello stesso snapshot.

Sorgente pubblico, per leggere il programma intero: https://github.com/Ozunn/tracegen commit `33dc69a`. Non contiene il database vivo, l'ambiente Python, gli zip né i dizionari pesanti.

File di questa fase, nel programma: `alias_b001_diagnostic.py`, `porte_argument_shape.py`, `porte_contract_evidence.py`, `oracle_porte_verify.py`, `alias_b001_book_current.py`, `alias_b001_quality_layers.py`, `alias_b001_work_pool.py`, `book_service.py`, `QualityPage.qml`. Il filtro di sosta era già in `identity_pool.py` e `alias_b001_staging.py`.

## Problemi residui (fatti)

1. Zero frasi ammesse. Manca la decisione dell'autore e manca un senso verificato.
2. Dieci combinazioni sono indecise per la macchina. D ed E non hanno ancora un giudice della loro forma. Inventare quel giudice copiando la struttura «N» è vietato.
3. «Cura» nome e verbo insieme rende indecise due combinazioni prima accettate. Va trattato come ambiguità, non come promozione.
4. I 42 restano in riserva finché il giornale di annullamento non accetta più di un lotto.
5. La densità del pilota è lontanissima da circa 300 forme diverse per pagina. Il patrimonio grande (Vocabolario, Libreria) non è il pilota e non è già valido.
6. Il mescolamento ufficiale dei 72 semi non è stato premuto in questa fase. Gli incroci di quel motore non sono ammessi.
7. T-PAS mancante, come per «contribuire», non è un errore dimostrato e non è un prerequisito commerciale.

## Cosa fare per un libro denso, variegato e sensato (proposta, non un ordine eseguito)

La matematica chiusa è già la gabbia: 24 porte, simboli quadrato triangolo e cerchio, pagine che non si riempiono con copie, snapshot immutabile, PDF uguale all'anteprima. Non si abbassa il bersaglio delle 300 forme. Non si inventano parole per arrivarci.

Ordine proposto, uno per volta, ciascuno con una prova nella finestra:

1. Giornale di annullamento che si aggiunge. Solo dopo, importare i 42 nel vivo, ancora come candidati, senza permesso di stampa.
2. Un giudice per la forma vera di D e di E, studiato sulle grammatiche, non un travestimento da soggetto-verbo-oggetto. Finché non esiste, quelle porte restano non decise.
3. Decisioni dell'autore, una per una, nella stazione Qualità. Senza di esse il libro non si apre. Non vanno scritte al posto suo.
4. Porte che hanno pezzi ammessi davvero, non porte vuote stampate dal generatore diagnostico. Il generatore ufficiale resta quello che rifiuta le banche vuote.
5. Solo a quel punto ha senso misurare di nuovo la densità. Se è bassa, il limite è il patrimonio ammesso, non un cursore da alzare.

Alternative scartate in questa fase: installare un altro analizzatore, rimettere un modello linguistico nel programma, forzare tutte le porte nella stessa struttura, dichiarare successo quando un rifiuto diventa indeciso, copiare il PDF del supervisore.

Il supervisore dovrebbe contestare prima di tutto: se qualcuno tratta le 10 forme accettate come frasi nel libro; se i 42 compaiono nel progetto vivo; se D o E vengono giudicate con la struttura «N»; se il PDF citato ha ancora l'impronta `54fd5e8e`.
