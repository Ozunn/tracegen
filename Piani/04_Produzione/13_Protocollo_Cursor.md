# Protocollo permanente Cursor

## Ciclo Cursor ↔ GPT ↔ Autore (D02-C+)
1. Cursor esegue soltanto il mandato autorizzato.
2. Cursor produce il Must review e si ferma (STOP).
3. GPT esegue supervisione indipendente sul Must review.
4. Se la direzione è chiara, GPT produce direttamente il mandato successivo.
5. L’autore interviene nelle decisioni che richiedono approvazione autoriale.
Questo NON autorizza Cursor ad avanzare autonomamente di fase.

1. Leggere Evergreen, Piani, checklist e task autorizzata; inventariare repo senza operazioni distruttive. Non iniziare altre task. Confermare requisiti e ambiguità da sottoporre al supervisore.
2. Prima del piano: studio online di fonti primarie e repo, licenze di codice/dati/modelli, API, manutenzione, alternative. Riutilizzare i candidati pertinenti nel registro. Cercare strumenti aggiuntivi solo se rilevanti. Download in cache/venv interna e pin versioni; verificare hash e provenienza. Se licenza non chiara, risorsa enorme o rete non disponibile, dichiarare blocker, non aggirarlo. Vietato installare tool a caso. Studiare i sorgenti/API utili, eseguire spike minimo su italiano e test negativi. Misurare baseline e alternative, tempi, memoria, errori. Allegare evidenza riproducibile, motivare adozione/scarto.
3. Presentare piano breve con decisioni e criteri; ottenere GO prima del codice produttivo. Integrare gli strumenti open source approvati con adapter, lockfile, tests, NOTICE, senza duplicare funzionalità esistenti. Non fare dipendenze opzionali obbligatorie. Generazione, estrazione concettuale e revisione devono essere deterministiche e spiegabili, senza giudice umano o IA. L’autore decide il contratto, non approva singole tracce. Le fixture specificano regole; niente override del verdetto.
4. Implementare in moduli human-friendly ≤399 righe fisiche per ogni sorgente nuovo/modificato, test e script inclusi. Niente minificazione o frammentazione artificiale. Windows x64 portable come requisito se GUI; Python/Qt come candidati da provare. Nessuna dipendenza globale obbligatoria. UI su servizi reali, non mock di successo. Niente Docker obbligatorio. Resource guard, log chiari, stop su budget; non modificare altri progetti. Proteggere dati e snapshot. No download o scritture fuori repo senza consenso, no API cloud con testi privati. Non eseguire script upstream non verificati.
5. Eseguire prove positive/negative, regressioni e benchmark pertinenti. Ogni difetto deve avere un test. Distinguere PASS, FAIL, PARTIAL, UNKNOWN, NOT TESTED. Nessun `UNSAT` ottenuto da modello tautologico, nessun `OPTIMAL` senza evidenza. Annotare limiti e controesempi. Nessun dato inventato.
6. Aggiornare `Evergreen/CURRENT_STATUS.md`, contratti, registro decisioni, changelog e `Piani/04_Produzione/12_Checklist.md` solo se evidenze. Non modificare la policy per far passare un test. Il supervisore riceve copie aggiornate.
7. Consegna in `Must review/MustReview_Rxx_YYYYMMDD_HHMM.zip` (delta rispetto a base identificata):

```
REVIEW.md                     # max ~80 righe, esito anche in parole semplici
changes.diff                  # nuovi/eliminati inclusi, base identificabile
changed_files.txt             # A/M/D e line count
checks.json                   # comandi, tool version, seed, env, risultati
research.md                   # fonti, licenze, spike e decisioni
MANIFEST_SHA256.txt
Evidence/                     # test, controesempi, benchmark, max piccoli file
Evergreen/CURRENT_STATUS.md
Piani/04_Produzione/12_Checklist.md
```
Aggiungere contratti e sorgenti/test necessari alla verifica; niente modelli, font, dataset pesanti, venv, cache, repo completa, log inutili. Target indicativo 2 MB, eccezioni motivate; artifact grandi separati. Proteggere segreti. Verificare hash e integrità ZIP. Poi STOP, attendere supervisione e autorizzazione nuova fase. Mai autoavanzamento.

## Report obbligatorio per autore e supervisore
In parole semplici: dove siamo nella roadmap, cosa abbiamo cercato di ottenere, prove effettive e loro perimetro, cosa significa per il libro, quanto manca, problemi con esempi concreti, alternative e raccomandazione (vantaggi, limiti, costo e cosa salvaguardano). Esporre subito blocker e UNKNOWN. Proporre la soluzione più vicina all'intento, non scegliere di nascosto la più semplice per il codice. Non chiedere all'autore di valutare migliaia di frasi, installare runtime o fare collaudo ordinario. La prova fisica e le decisioni di prodotto restano separate dalla revisione automatica. Prima della task leggere anche piani 14–15. Le risorse IA della v0.1 non sono candidate al controllo operativo v0.2.
