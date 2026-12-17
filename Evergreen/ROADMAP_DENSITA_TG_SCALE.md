# TRACEGEN — Roadmap operativa verso il libro (TG-SCALE)
Versione 1.0 · 16 dicembre 2026 · proposta del supervisore con direttive autoriali del turno corrente.
Percorso canonico proposto: `Evergreen/ROADMAP_DENSITA_TG_SCALE.md`.
È il sottopiano operativo della fase aperta, non una seconda roadmap R00–R10. Collegarlo alla checklist canonica `Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md` e a `CURRENT_STATUS.md`; non duplicare le checkbox. Cursor aggiorna questo file a ogni consegna; non aprire un nuovo problema senza chiudere o motivare il blocco corrente.

## Traguardo e invarianti
- Libro fisico A5 di 100 pagine: 4 servizio, 24 indici, 72 pagine di frammenti. Tre scelte indipendenti nella stessa porta, tre segmenti contigui concatenati esattamente; nessun filtro invisibile.
- **Originalità e diversificazione rispetto al riferimento:** studiarne struttura, difetti e layout; non importarlo in massa o riscriverlo meccanicamente. Nessuna copia di patrimonio senza provenienza e diritti verificati. Misurare sovrapposizioni esatte e quasi-duplicati; le parole comuni non sono plagio. Non introdurre percentuali arbitrarie di originalità.
- Taglio libero: segmenti di una o più parole, confini diversi tra pensieri e tagli alternativi per lo stesso pensiero. Il ruolo è posizionale, non POS. Nessun obbligo universale di soggetto-verbo-oggetto. Il dominio deve conservare il significato delle ancore selezionate e tutti gli incroci fisicamente raggiungibili devono rispettare il contratto.
- Benchmark visivo ~300 parole stampate/pagina testuale, ~21.646 parole e ~6.700 frammenti del riferimento. Misurare anche ~71,61 forme lessicali distinte/pagina (riferimento) e separatamente il requisito storico ~300 forme distinte fino alla decisione formale dell'autore. Non ridurre font/margini per simulare successo. Nessun padding.
- 80/20 sui testi distinti raggiungibili, zero duplicati esatti globali di frammenti e testi finali, recupero 100% di T non vuoto se confermato dall'autore, mix reale multi-origine, qualità artistica. Nessun LLM runtime, nessun bypass di blacklist o UNKNOWN, nessuna promozione CURRENT/LOCK.

## Fotografia baseline TG-SCALE-02 (16/12/2026)
ZIP: `MustReview_TG_SCALE_02_20261216_122908.zip`; SHA256 `877e805180f5605b6ad29cf27adde37a3a456acbff356f01134b9b32b976a14e`.
PDF: 100 pagine; 6/24 porte, 18/72 pagine di testo popolate, 320/6700 frammenti, 905/21646 parole (4,18%), 12,57 parole/pagina, 9,24 forme distinte/pagina, 0 frasi ammesse. Prova separata 50×50×44 = 110.000 percorsi, non stampata; semantica non certificata. GitHub verificato al commit 07f133918cb7cedd8bae189ceaf01d95d6dce44a, precedente a SCALE-02. Non confondere progresso tecnico, densità e approvazione.

## Checklist a problemi (ordine operativo)
**Un problema attivo per volta; eventuali prerequisiti strettamente necessari nello stesso mandato.** Stato: TODO / IN_CORSO / PARTIAL / BLOCKED / PASS / NOT_TESTED. Spuntare solo se soddisfatto il gate, non se scritto il codice.

### D01 — Baseline, riferimento e capienza tipografica [PASS sulla capienza]
- [x] Confronto quantitativo indipendente dei PDF e verifica dello ZIP TG-SCALE-02.
- [x] Studio del riferimento: 24 porte, 6700 posizioni, 5242 testi di frammenti distinti, centri prevalentemente multiparola; strutture diverse documentate.
- [x] Riprodurre il layout del riferimento con fixture di sola geometria; non usare il suo corpus come libro candidato. Prova: `Esperimenti/tg_scale_03/fixture/`, parole finte `fxalfa`…, non è patrimonio.
- [x] Misurare capienza effettiva per pagina e ruolo a 20/50/80/100 frammenti, mantenendo gabbia, font, margini, numeri e link; verificare bounding box e PDF. Nessuna limitazione arbitraria a 20 o 8 porte. Esito: 20, 50 e 80 entrano a 10,5 punti (8, 20 e 33 righe). 100 entra a 9,5 punti, già nella scala del renderer (37 righe). Audit senza collisioni. Il dominio reale 50×50×44 entra a 10,5 punti (16, 8 e 22 righe) nel renderer ufficiale.
- [x] Dimostrare via GUI/export che un dominio reale più grande viene stampato correttamente, con manifest identico; se non entra, spiegare il vincolo geometrico reale. PDF `40337592…`, 4 porte, 1370 parole. Export uguale al PDF. Stazione Libro fotografata.
- [ ] Risolvere formalmente la distinzione tra densità visiva e requisito storico con l'autore (non impedisce benchmark diagnostici). Resta aperta: si misurano sia le parole stampate sia le forme distinte.
Gate: capienza misurata e riproducibile. Il tetto di 8 porte e di 20 frammenti era della prova precedente, non della pagina. D02 non è aperto: attende la revisione. La voce autoriale sopra resta da decidere e non blocca il benchmark.

### D02 — Patrimonio e tagli flessibili [PASS sul gate]
- [x] Import multilotto isolato generalizzato, P001/P002 e 72/122/1951/42 secondo eleggibilità, dedup, preservazione metadati e rollback. Tre pack sulla stessa copia: 1000, 1100, 1000. Annullare il secondo lascia gli altri. Il vivo non cambia.
- [x] Enumerare due confini di parola per testo: con n parole, al massimo C(n−1,2) tagli, filtrare per struttura e coerenza senza forzare lunghezza 1; profili di confine, multiword e tagli alternativi con ID. Nessuna moltiplicazione del conteggio dei pensieri. PACK 003: 50.508 tagli esatti, come l'oracolo. Sui tre pack: 116.098 tagli, 3.100 pensieri.
- [ ] Correggere separazione blacklist lessicale/lettura/scope, policy/diritti, veto umano; nessuna modifica silenziosa della blacklist. Il lucchetto e l'elenco di ID bloccano ancora. Il setaccio del vocabolario resta solo contato, non è stato ridisegnato. Non blocca il gate e non apre D03.
- [x] Confronto resa con un taglio fisso vs più tagli; mappa disponibilità per posizione/struttura, deficit e richiesta GPT mirata. A 1.174 parole, B 2.109, C 2.147 su 15 porte, D 1.330. Il libro stampato è C.
Gate: pool tracciabile, ricomposizione esatta, PDF da 100 pagine. D03 non è aperto.

### D03 — Compatibilità linguistica fattorizzabile [PASS del perimetro TG-SCALE-07]
Misure del 16/12/2026. Il gate di questo perimetro è soddisfatto: quattro famiglie 3×3×3, lotti diversi, 27 prove ciascuna, e un consiglio 10×10×10 da 1000 prove. L'anteprima stampa solo quei domini: 4 porte, 197 parole, 2,74 per pagina di testo, media forme 2,04, ammesse 0. La prova formale precedente (11 porte, 1589 parole) resta sul disco e non è senso. La pagina è lontana da 300 parole. D04 non è aperto.
- [ ] Baseline delle strutture utili osservate nel riferimento e nei nuovi pack; selezionare per resa, originalità, qualità e prove.
- [ ] Verificare accordo, valenza, preposizioni, scope negazione, soggetti impliciti, coreferenza, senso contestuale; separare PASS/FAIL/UNKNOWN e i livelli di giudizio.
- [ ] Controesempi indipendenti, inclusi vincoli ternari e incroci formalmente corretti ma semanticamente deboli; nessun giudizio per sola origine.
Gate: famiglie almeno 3×3×3 poi crescenti, nuove frasi multi-origine realmente componibili; prove esaustive o fattorizzate delle proprietà formalizzate. PDF.

Misure TG-SCALE-08, 16/12/2026. Il pack casellario 007 non è un cubo 10×10×10: 1000 combinazioni, 960 tipate, 40 giri a vuoto sulla stessa testa. I tre «può» che ripetono un verbo già presente non contano come centri nuovi. Il rettangolo onesto 10×7×7, 490 prove, è tutto tipato ed è la quinta porta, insieme alle quattro precedenti. Anteprima: 5 porte, 259 parole, 3,60 per pagina di testo, media forme 2,64, ammesse 0. La classe del soggetto è allargata e misurata a parte: i due pezzi proposti passano e non sono stati infilati nel cubo. D04 non è aperto.

Misure TG-SCALE-09, 16/12/2026. Il pack 008 non sostituisce la porta E. Sul contratto ufficiale, 630 combinazioni su 700 sono tipate; le 70 che mancano usano «Un volto intravisto», parola assente dal dizionario. La proposta con tre verbi nuovi, non promossa, arriva a 900 su 1000: il buco è lo stesso soggetto. L'anteprima resta quella di SCALE-08. D04 non è aperto.

Misure TG-SCALE-10, 16/12/2026. In copia, «Un volto intravisto» diventa «Un volto intraveduto». Il pack originale non è modificato. 700 su 700 col contratto di prima, poi 1000 su 1000 con la proposta. I tre verbi entrano nel contratto `tg-scale-10-1`. La porta E è sostituita: 5 porte, 278 parole, 3,86 per pagina di testo, media forme 2,88, ammesse 0. «intravisto» resta una lacuna del dizionario locale. D04 non è aperto.

Misure TG-SCALE-11, 16/12/2026. La porta E passa da 10×10×10 a 20×10×20 senza nuovi verbi. Contratto invariato. 4000 combinazioni tipate su 4000, in quattro blocchi da 1000. Anteprima: 5 porte, 355 parole, 4,93 per pagina di testo, media forme 3,25, 107 frammenti, ammesse 0. Sulle stesse 72 pagine sono venti frammenti e settantasette parole in più. Le quattromila combinazioni non sono parole stampate. Diciannove porte restano vuote. D04 non è aperto.

Misure TG-SCALE-12, 16/12/2026. Porta nuova F, situazione diversa dalla memoria. Contratto `tg-scale-12-1`. 3200 tipate su 3200. Le porte A–E restano: 5078 tipate, e 3 giri a vuoto sulla testa «ricordo» che c'erano già. Anteprima: 6 porte, 522 parole, 7,25 per pagina, media forme 4,85, 155 frammenti, ammesse 0. Quarantotto frammenti in più. Diciotto porte restano vuote. D04 non è aperto.

Misure TG-SCALE-13, 16/12/2026. La porta D stampata perde solo «i ricordi di un conflitto.». Prima: 8278 tipate e 3 rifiuti. Dopo: 8272 tipate su 8272. Sei combinazioni buone escono insieme ai tre rifiuti. La porta G non entra: 3480 tipate su 3600, buco unico «una maggiore empatia.», parola assente dal dizionario. Contratto non promosso, resta `tg-scale-12-1`. Anteprima: 6 porte, 517 parole, 7,18 per pagina, media forme 4,78, 154 frammenti, ammesse 0. Diciotto porte vuote. Quattro centri sono pochi. D04 non è aperto.

Misure TG-SCALE-14, 16/12/2026. Una sola chiusura sostituita: «empatia» diventa «sensibilità», già nel dizionario. Contratto `tg-scale-14-1`. Porte A–F invariate, 8272 su 8272. Porta G 3600 su 3600. Totale 11872 tipate. Anteprima: 7 porte, 705 parole, 9,79 per pagina, media forme 6,42, 218 frammenti, ammesse 0. Diciassette porte vuote. Consiglio 1000 su 11872, cioè 8,42 per cento. D04 non è aperto.

Misure TG-SCALE-15-R2, 17/12/2026. Otto porte nuove misurate insieme. Contratto `tg-scale-15-1`. Porte A–G invariate, 11872 su 11872. Le otto entrano nell'anteprima: tre con tutte le tessere valide, cinque dopo aver tolto un pezzo incompatibile. Totale 81703 combinazioni tipate. Anteprima: 15 porte, 3082 parole, 42,81 per pagina, media forme 26,89, 747 frammenti, ammesse 0. Nove porte vuote. La colonna centrale resta di circa due parole e mezzo. Non è la densità di 300. D04 non è aperto.

Misure TG-SCALE-16, 17/12/2026. Nove porte nuove, due strutture con il nucleo già completo. Contratto `tg-scale-16-1`. Le 81703 combinazioni precedenti restano. Le nove entrano come rettangoli, non come banche intere. Anteprima: 24 porte, 6617 parole, 91,9 per pagina, media forme 57,12, 1315 frammenti, ammesse 0. Combinazioni tipate 161677. Consiglio 13,5 per cento. La colonna centrale delle porte nuove sta fra circa sei e otto parole. Non è la densità di 300. D04 non è aperto.

### D04 — Allocazione globale e crescita reale [IN_PROGRESS]
Nota editoriale 17/12/2026: le porte T e Z sono ferme in attesa di un audit dell'autore. Non sono cancellate. Vedi `Evergreen/NOTA_EDITORIALE_PORTE_T_Z.md`. La struttura grammaticale T non c'entra con la lettera della porta.
Misure TG-SCALE-23, 17/12/2026. D04 resta aperto. Il libro attivo non cambia: resta l'impronta di TG-SCALE-22. La copia di revisione toglie 69 superfici documentate e aggiunge 34 centri. Sulla copia i centri corti crescono (P 133, Q 99, C 140, F 153, M 131) ma il totale scende a 18373 parole, 255,18 per pagina, minimo 99, forme medie 122,97. Dieci centri non entrano perché il predicato non li regge. T e Z invariate. 300 forme a pagina no. TARGET_FORMS_TO_CONFIRM_AUTHOR: parole e forme restano due misure. D05 non è aperto.
Misure TG-SCALE-22, 17/12/2026. D04 resta aperto. Il pool storico è stato giudicato per intero: entrano 1302 tessere, 18591 parole, 258,21 per pagina, minimo 75, mediana 300, forme medie 125. 3190407 combinazioni. T e Z invariate. I centri di P e di F non crescono. Il risolutore è FEASIBLE, non OPTIMAL. 300 forme a pagina no. D05 non è aperto.
Misure TG-SCALE-21, 17/12/2026. D04 resta aperto. 125 tessere nuove, 12423 parole, 172,54 per pagina, minimo ancora 70, 809909 combinazioni, ammesse 0. T e Z invariate. I 6100 sono stati contati; solo 1000 con struttura dichiarata sono stati schermati su un incrocio, e nessuno è entrato. 300 a pagina no. D05 non è aperto.
Misure TG-SCALE-20, 17/12/2026. D04 resta aperto. consentire regge di e non a da solo; l'impronta delle 546223 combinazioni non cambia. Il lotto 017 aggiunge 155 tessere. Libro: 11744 parole, 163,11 per pagina, minimo 70, 684495 combinazioni, ammesse 0. La porta Q sale da 62 a 70 e resta la più corta. 300 a pagina no. L'archivio storico intero non è stato rimescolato. D05 non è aperto.
Misure TG-SCALE-19, 17/12/2026. D04 resta aperto. Il lotto rivisto aggiunge 277 tessere su 21 porte, senza togliere i 366856 percorsi vecchi. Libro: 10918 parole, 151,64 per pagina, minimo 62, 546223 combinazioni, ammesse 0. La porta P sale da 37 a 67 parole nel centro. La porta Q resta a 62 ed è la pagina più corta. 300 a pagina no. D05 non è aperto.
Misure TG-SCALE-18, 17/12/2026. D04 resta aperto. I centri di undici porte sono cresciuti senza togliere i percorsi vecchi: 123 centri, 9523 parole, 132,26 per pagina, minimo 37. Soglia 9500 superata. 300 a pagina no. La porta P resta a 37 parole nel centro. D05 non è aperto.
Misure TG-SCALE-17, 17/12/2026. D04 è aperto e resta parziale. Stessi vincoli per il taglio storico, la riparazione e CP-SAT 9.14: i tre tengono 355 pezzi su 467. Anteprima: 8758 parole, 121,64 per pagina, 1670 frammenti, 255050 combinazioni, ammesse 0. La soglia di sfida 8500 è superata. Le 21600 parole, circa 300 a pagina, no: ne mancano 12842. I centri da tre verbi non sono cresciuti perché il lotto non portava predicati per quelle porte. D05 non è aperto.
- [ ] Ottimizzare 24 porte, non campioni fissi; usare l'intero pool eleggibile, non soltanto l'ultimo pack.
- [ ] Scelta congiunta di tagli, frammenti, porte; non scartare tutto un pensiero non protetto se un suo pezzo è già usato. Conservare T esattamente.
- [ ] Confrontare greedy con riparazione e CP-SAT con verifica indipendente; usare capacità reali di stampa, nessun cap artificiale; cache/streaming, limite risorse.
- [ ] Misurare scale 25/50/80–100 frammenti e 24 porte, min/mediana/media/max densità, deficit per ruolo, nuove/perse combinazioni e G di mixing. Ogni PASS ha perimetro e prove.
Gate: miglior libro diagnostico reale, tendenza non regressiva rispetto alla baseline su medesimi vincoli, o blocker dimostrato con limiti e richieste precise. PDF.

### D05 — Densità target e originalità [TODO]
Le porte T e Z restano da audit prima di qualunque sostituzione: `Evergreen/NOTA_EDITORIALE_PORTE_T_Z.md`. D05 non è aperta.
- [ ] Tutte le 24 porte popolate, ~300 parole per pagina testuale; controllo per pagina non solo media. Quantificare scostamenti dal master e motivarli.
- [ ] Duplicati globali esatti zero, collisioni full-text controllate, diversità lessicale e concettuale, overlap col riferimento e col patrimonio; no varianti di riempimento.
- [ ] Inviare pack GPT mirati a deficit misurati; ogni pack è candidato, conteggio effettivo distinto dal teorico.
Gate: PDF denso leggibile e originale, percorsi effettivi e misure indipendenti; nessuna certificazione automatica. PDF.

### D06 — Qualità, filosofia e rapporto 80/20 [TODO]
L'audit delle 24 situazioni, comprese T e Z, sta qui e non è iniziato: `Evergreen/NOTA_EDITORIALE_PORTE_T_Z.md`. D06 non è aperta.
- [ ] Classificare esattamente intenti dei domini/tuple; verificare proporzione sui testi distinti e recupero T; bilanciare senza sacrificare senso.
- [ ] Audit stratificato e held-out, revisione degli incroci peggiori, niente prescrizioni dannose o retorica ripetitiva. Campione non prova universale.
- [ ] Definire con l'autore la revisione scalabile di domini e ancore; non trasformare audit GPT in decisione umana, mantenere UNKNOWN fuori dal rilascio.
Gate: nessun errore noto, tutte le proprietà obbligatorie comprovate nel perimetro, decisione autoriale ove necessaria. PDF.

### D07 — Consegna libro e chiusura [TODO]
- [ ] Stessa pipeline e snapshot per GUI e export; integrità, regressioni, prova Windows e PDF su carta.
- [ ] Revisione autoriale di qualità, design, leggibilità e diritti; autorizzazione esplicita per eventuale CURRENT/LOCK.
Gate: libro finale approvato; non prima.

## Protocollo per ogni tappa
1. Leggere AGENTS.md e protocollo Must Review. Baseline immutabile e metrica di successo. Studiare fonti primarie e codice esistente, confrontare alternative; registrare Research Ledger e limiti. Solo poi implementare, testare, contestare, correggere e rivalutare. File proprietari <400 righe, offline, limiti risorse.
2. Aggiornare checkbox e CURRENT_STATUS con data, stato, misura precedente/attuale, comando/test, evidenza, blocco e prossimo passo. Se nessun progresso, cambiare approccio o isolare blocker dopo due tentativi, non ripetere loop. Nessuna nuova fase senza revisione.
3. Git: commit e push autorizzati dall'autore per ogni tappa, senza force push; fornire SHA pieno baseline e finale, link permanenti e diff. Verificare che siano davvero accessibili e che nessun dato privato/chiave/dizionario non redistribuibile sia pubblicato. Non pubblicare ZIP privati o PDF del manoscritto per default. Se il push non riesce, allegare i sorgenti critici e dirlo.
4. Must Review leggero: un solo ZIP e README. Allegare sempre PDF nuovo 100 pagine, snapshot, manifest pagine/domini, conteggi, prove non presenti in Git, fixture/replay minimi con dipendenze/istruzioni, campioni peggiori/migliori, domande GPT e richiesta pack. I quattro documenti di ingresso, checks.json e manifest.json restano obbligatori. Per codice, diff, test, checklist ed Evergreen pubblici e verificati basta mappa con percorsi e SHA immutabili; non duplicarli nello ZIP salvo necessità di replay offline o sorgente non pubblicato. Non allegare screenshot ridondanti; una prova GUI reale per le stazioni toccate. Il supervisore può chiedere estratti specifici.
5. Report in chat: densità attuale vs target, porte, frammenti, parole, percorsi, ammessi, causa residua, durata, prossimo ID e blocchi. Terminare con In parole semplici.

## Registro aggiornamenti
| Data | ID | Stato | PDF/parole | Evidenza | Prossimo |
|---|---|---|---|---|---|
| 16/12/2026 | D02 | PASS gate | 15 porte, 2147 parole, 29,82/pagina | tre pack e 116098 tagli | D03 non aperto |
| 16/12/2026 | D03 | in corso | 9 porte, 1307 parole, 18,15/pagina | 902 tagli chiusi, 43100 percorsi con forma PASS | senso residuo, D04 non aperto |
| 16/12/2026 | D03 | PARZIALE | 11 porte formali, 1589 parole, 22,07/pagina | 38 testimoni sulla proprietà; 2 frasi tipate | cubo tipato assente, D04 non aperto |
| 16/12/2026 | D03 | PASS perimetro | 4 porte tipate, 197 parole, 2,74/pagina | quattro cubi 3×3×3 e un 10×10×10 | densità ancora lontana, D04 non aperto |
