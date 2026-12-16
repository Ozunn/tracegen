# B001.01 — task unico: importazione e diagnosi riproducibile

Leggere AGENTS.md e protocollo Must Review v2 prima di agire. Nessun refactor generale, nessun modello nel runtime. Tema scuro, file sotto 400 righe, offline/portable. Baseline recuperabile. Due subagenti se disponibili: integrazione import e audit indipendente. Fermarsi a fine task; niente nuova ottimizzazione dei 72 semi.

1. Eseguire i tre comandi README. Importare idempotentemente in staging i 122 record `alias_output.jsonl`, con hash del sorgente e testo esatto, collegamenti fonte, tipo e concetto. `parts` è una proposta, non un PASS: Spezza deve poterla conservare, verificare e proporre tagli alternativi senza alterare il testo. Conservare il registro separato dei 928 ID. Alias interno NON riscrive il sottolotto. Non attivare automaticamente blacklist, lock o record in produzione. L'anteprima deve distinguere candidato / revisione / approvazione. Prima e dopo: conteggi, hash, reinserimento, conflitti, undo, invalidazione snapshot. Importare solo con diritti confermati per il contesto; in caso di dubbio trattenere in staging. Non usare dati NC nel prodotto.

2. Riparare il METRO dello studio, non cambiare parser sulla base di 1 vs 4. In `misura_prima.py`, `_candidates` esclude un token verbale se esiste anche una lettura nominale: NON usare questa regola come verità. `confronta.py` equipara un taglio chiuso a un giudizio formale, e somma tipi di errore; misurare separatamente grammatica, taglio, ruolo e semantica. Eseguire sulle stesse 28 frasi del benchmark le due varianti attuali, tramite adapter che produce JSONL (id,text,formal,main_predicate,semantic). `main_predicate` è ancora lessicale della proposizione principale, non il primo verbo; per copula può essere il predicativo o il verbo. `score_context.py` separa falsi PASS, falsi FAIL, UNKNOWN, copertura, ancore errate/mancanti e policy. Non trasformare assenza di oggetto in errore se il verbo è intransitivo o il contratto non richiede oggetto; copula, imperativo con soggetto implicito, subordinate richiedono strutture dedicate. Un taglio è valido solo se ricompone esattamente il testo; anche un buon taglio non prova la grammatica. Non aggiungere eccezioni testuali ad hoc. Test pubblico di regressione, NON hold-out; misurare anche separatamente campione nuovo annotato da revisore senza vedere gli output. Non adottare Stanza ora. Risorse per lo studio: https://universaldependencies.org/it/ ; https://universaldependencies.org/treebanks/it_markit/index.html (CC BY 4.0, da verificare per specifico rilascio); https://stanfordnlp.github.io/stanza/combined_models.html (Italian combined usa anche ISDT/VIT NC); https://tpas.fbk.eu/resource (verificare licenza artefatto). Non scaricare altri parser in questo task.

Pseudocodice:
```
source = load_frozen_B001()
plan = preflight(source, alias_candidates, source_decisions, existing)
transaction(staging, plan) # all-or-nothing, idempotent
for phrase in public_regression + new_blind_review:
    context = whole_sentence_analysis(phrase) # keep alternative readings
    cuts = propose_exact_contiguous_cuts(context, phrase)
    roles = validate_contracts(cuts, contextual_readings, LMP)
    formal = independent_formal_check(phrase, roles)
    semantic = independent_policy_check_or_unknown(phrase)
    log(phrase.id, formal, main_predicate, semantic, cuts, reasons)
score_against_manual_labels() # never use morphology as ground truth
```

3. Consegna breve: Must Review con diff vero, log GUI import, risultati preflight e score before/after. SOLO due gruppi di file richiesti al supervisore per la patch successiva:
- `studio/services/oracle_porte_context.py`, `oracle_porte_verify.py`, `oracle_porte_revd.py`, `oracle_porte_revf.py`, `oracle_porte_revf_check.py`, `oracle_24_census.py` (stesse directory o mappa reale), più `Esperimenti/stanza_probe/prima.json`, `tagli.json` e il vero script che produce tagli; estratto LMP/morfologia necessario e legalmente redistribuibile o fixture equivalente dichiarata. Includere adapter di replay e raw predictions. Se un file è cambiato nome, indicare percorso reale.
- Importer Alias attivo e relativo store/schema/migrazione, percorso reale, piccolo fixture sintetico di roundtrip, AGENTS.md corrente. Nessun DB completo.

Fornire hash snapshot e versioni. Testare da ZIP estratto. Se generi un libro, PDF ufficiale 100 pagine nello ZIP: diagnostico finché le porte non sono dimostrate; niente filler, niente LLM runtime, niente CURRENT/LOCK. Questa tappa non richiede una nuova generazione artificiale. STOP con feedback concreto su 122 importati, collisioni, resa Spezza, errori e copertura. Non dichiarare una patch del parser che non è stata eseguita.
