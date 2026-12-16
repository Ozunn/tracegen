# B001.01 FIX — un intervento, un feedback verificabile
Leggere AGENTS.md all'inizio e prima della consegna; protocollo v2, baseline recuperabile, tema scuro, file <400 righe, offline, nessun modello runtime. Due subagenti se disponibili: integrazione e audit indipendente. Non riaprire refactor o installare parser.

## 1. Applicare i moduli forniti, non reinventarli
Eseguire i due test autonomi. Applicare staging.patch con confronto di baseline, copiare il guard e source_index.json. Confrontare lo stato reale dei 122: testo/hash/ID invariati, registro 928 separato. Non importare di nuovo se non serve. Preflight su una copia prima di scrivere. Se ci sono duplicati con patrimonio storico, segnalare conflitto, niente cancellazioni. Le 759 fonti PENDING non sono autorizzate all'import Alias. Nessuna approvazione implicita.

## 2. Collegare il veto al vero percorso del libro
Il codice identity_pool.py attuale manca nel pacchetto GPT. Individuare tutti i chiamanti e integrare questo veto PRIMA di qualunque eccezione Lock o fallback storico:
```
from studio.services.alias_staging_guard import block_reason
# nel controllo alias (mantenere il resto dei controlli attuali):
if block_reason(alias):
    return False
# nel costruttore pool, risolvere la fonte dal VERO ID persistito:
reason = block_reason(alias, parent_phrase, require_source=True)
if reason:
    # diagnostica e non aggiungere al pool
    continue
# proseguire con tutti i gate preesistenti: diritti, blacklist, lock,
# approvazione, snapshot, ecc. Il guard non autorizza mai un record.
```
Non inventare campi o un parent sintetico. Un record in staging resta escluso anche se si crea una scheda Alias con status APPROVATO e locked True. Lo stato maiuscolo/minuscolo non cambia il risultato. Mancanza del parent: non ammettere. Evitare regressioni sugli alias storici effettivamente eleggibili. Provare stato effettivo riletto dal vero store temporaneo, non solo il dizionario maiuscolo. Verificare ingresso in Spezza, Mix, cache e snapshot/esportazione. Il percorso di approvazione futura esplicito, con diritti e revisione, è separato; nessuna promozione in questo task.

## 3. Separare il metro da un contratto grammaticale
Il 28/28 è regressione pubblica su predizioni, non validità universale. `metro_clause.py` 398 righe: non estenderlo. Usare `metro_safety.annotate` accanto al metro, passando i token reali della stessa analisi:
```
raw = measure_sentence(text)
diag = annotate(raw, Ctx._pieces(text))
# heuristic_formal = risultato storico, solo diagnosi
# production_formal = FAIL oppure UNKNOWN: mai promozione
# un contratto linguistico indipendente può provare FORMAL_PASS
```
Tre controesempi riprodotti su fixture: Io custodisce la memoria.; La memoria conserva il.; La memoria conserva zzz. Nuovi controlli circoscritti: accordo persona/numero con pronome iniziale esplicito immediatamente seguito dal verbo, articolo terminale non ambiguo, parola senza letture. UNKNOWN per analisi incomplete. Non elevare il 28/28 a prova. Non confondere `production_formal` con qualità semantica. Non sostituire un verificatore di contratto già valido con una regola che rifiuta tutto: il modulo è un veto/diagnostica aggiuntiva, non un nuovo motore grammaticale. Consultare https://universaldependencies.org/it/ e https://docs.python.org/3/howto/unicode.html. Registrare ricerca/decisione/risultato nel ledger. Verificare anche nuovi casi positivi e negativi, con etichette manuali indipendenti e letture effettive locali; non tarare sulle sole tre fixture.

## 4. Prossimo risultato concreto, senza falso completamento
Mostrare in GUI i 122 candidati e il motivo del blocco. Spezza può proporre tagli esatti e diagnosticarli, non renderli produttivi. Rendicontare per il lotto: 122 testi identici, 0 ingressi nel pool, numero tagli completi proposti, quanti hanno un contratto verificato, quanti richiedono revisione. Non tentare di riempire il libro con 122 candidati non approvati. Nessuna ottimizzazione dei 72 semi. Non generare un altro PDF vuoto solo per il report; se viene effettuata una generazione, PDF ufficiale 100 pagine nello ZIP, dichiarato diagnostico fino ai gate.

## Consegna singola Must Review
Eseguire prova da ZIP estratto; includere log indipendente e diff, i due moduli integrati, `studio/services/identity_pool.py` effettivo e il/i chiamante/i che risolvono il parent al pool, `studio/services/project_store.py` e schema/fixture minima del roundtrip (o percorso reale equivalente, non DB intero). Includere il fixture morfologico sintetico o estratto legalmente ridistribuibile e adapter necessario al replay. Per ogni risultato distinguere predizioni ricontate, test sintetici, test veri Windows. Verificare che un undo non ripristini snapshot obsoleto dopo modifiche intervenute: se non dimostrato, segnalare il rischio e non ripristinare alla cieca. Nessun CURRENT, nessun LOCK, nessuna certificazione. Solo ZIP+README in Must review. STOP dopo questa integrazione con numeri concreti.
