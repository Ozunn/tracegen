# Checkpoint B001.02 — il libro non è finito

I 22 test del plico sono PASS: 12 sui contratti, 10 sulla forma dell'argomento.

Sul pilota vero, con le schede già in casa, la macchina dice: 10 forme accettate, 0 rifiuti, 10 casi non decisi. Il contratto annotato passa su tutte e 20 le combinazioni: questo non è un via libera della macchina. GPT propone di accettare 16 combinazioni e di rivedere 4. La porta D è «da rivedere» su tutte e quattro. A, B, C ed E sono solo raccomandazioni di GPT. La decisione dell'autore manca: non è stata inventata. Ammesse nel libro: 0.

Nessun vecchio rifiuto è diventato un caso non deciso. Non è un successo. A parte: due combinazioni che la macchina prima accettava ora restano indecise, porta B coordinate 1-1-2 e 2-1-2. La parola «cura» è insieme nome e verbo, quindi non è un errore dimostrato. Altri quattro vecchi rifiuti ora hanno solo la forma accettata (B 1-1-1, B 2-1-1, C 1-1-2, C 2-1-2), perché il complemento è riconosciuto come nome. Il senso resta sconosciuto e non entrano. Un controesempio più vecchio, «Il coraggio dipende la volontà», era un rifiuto e ora è indeciso: anche questo non è un successo. Se manca la scheda T-PAS, come per «contribuire», non è un errore dimostrato e non è un prerequisito. Se un verbo chiede più argomenti, uno solo non basta.

I 42 pensieri nuovi sono stati provati su una copia: i 122 precedenti restano uguali, i 42 entrano, non ci sono doppioni, nessuno ha il permesso di stampa e i diritti dichiarati non sono stati dati per verificati. Non sono stati messi nel progetto vivo. L'importatore ha un solo giornale di annullamento: in `studio/services/alias_b001_staging.py`, dentro `import_lot`, dove scrive `proj["alias_staging_undo"]`. Una seconda importazione sostituirebbe l'annullamento del lotto già vivo. Serve una patch con un giornale che si aggiunge, non che sostituisce. B001.02 resta in riserva.

L'anteprima, l'esportazione e lo snapshot usano lo stesso PDF, rigenerato dal renderer diagnostico già collegato, senza riempitivi e senza cambiare le 4+24+72 pagine. Impronta del PDF: d7b80186100c90188c30ae28ac1f69414c9fd7cb4bff79b94ac0f3a3c3573b0a. Snapshot: 21be9cfc849b41ae9b96717aaa7bd3d8. Il progetto vivo ha la stessa impronta prima e dopo: d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd.

In Qualità si leggono quattro cose distinte. La parola del vecchio motore «VALIDA» non è più sull'etichetta di questo pilota. Catture, tema scuro: `evidence/qualita_quattro_letture.png` e `evidence/libro_anteprima.png`. Le preferenze dello schermo sono tornate com'erano.

File toccati: `alias_b001_quality_layers.py`, `alias_b001_work_pool.py`, `alias_b001_book_current.py`, `alias_b001_diagnostic.py`, `book_service.py`, `QualityPage.qml`, `studio/tests/test_b001_02_integrate.py`, il PDF e lo snapshot diagnostici, il registro componenti. Nessun CURRENT, nessun libro chiuso, Mescola non premuto.

Audit indipendente, scritto da chi non ha fatto l'integrazione: CONFERMATO. Foglio `AUDIT_SBLOCCO.md`. Non è un PASS del libro. Pacchetto ufficiale: `Must review/MustReview_B001_02_SBLOCCO_20261216_112722.zip`, SHA256 5f3ff98b52d1ec42c2800af3cd85b0a4ec02bb531fe29716cc9915b3beafe2fc, 45 file. Il plico e il pacchetto precedente sono in archivio.
