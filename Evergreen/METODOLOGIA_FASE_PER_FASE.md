# Metodologia fase-per-fase (obbligatoria)

**Vincolante** per Cursor, subagenti e chiunque implementi su Tracegen dopo il chiarimento 11/12/2026.  
Rileggere **all’inizio di ogni task** insieme ad `AGENTS.md`.

Riferimenti: `AGENTS.md` (§11b–11d), `CHIARIMENTO_DENSITA_E_METODO_20261211.md`,  
`Piani/05_Schede_Cascata_Libro/` (in particolare `11_CHECKLIST_AVANZAMENTO.md`), `LMP/RESEARCH_LEDGER.*`.

## Scopo

Costruire la **rete** (schede → archi SI/NO → cascata → libro) con soluzioni **oggettive, concrete, efficaci**, adatte al PC Windows dell’autore (carico ≤ ~85% CPU/RAM/GPU), senza implementare al buio e senza lasciare solo documenti che fanno polvere.

## Sequenza di prodotto (non saltare)

0. Consapevolezza (`Piani/05_Schede_Cascata_Libro`)  
1. Setaccio vocabolario (ammesse / esclusioni)  
2. Nucleo porte LMP (mappa domanda → uso → stazione)  
3. Schede su tutte le ammesse (alias inclusi) + UI esplorabile  
4. Cascata Spezza/Mix sulla rete  
5. Qualità = botta finale semantico-editoriale  
6. Prova pipeline (scale crescenti verso **100×~300**)  
7. Più sorgenti solo se incoraggia  
8. Preflight / matrice / CP-SAT a densità prodotto  

Target densità: `PRODUCT_TARGET_BOOK_SCALE.md` / chiarimento densità (**~300**, non 60).  
Traccia avanzamento: `Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md`.

## Checklist obbligatoria PRIMA di ogni implementazione di fase

L’agente (e ogni subagente) deve completare e poter citare prove. Se un punto manca → **STOP codice**.

1. **Smontare lo stato attuale** — leggere il codice che oggi fa quel pezzo; cause certe, non ipotesi.
2. **Materiali locali** — rileggere Evergreen + piano `05_Schede_Cascata_Libro` + moduli lab già esistenti (`lmp/`, `lexmath/`, `symbolic/`, `studio/…`).
3. **Materiali in rete** — `LMP_SOURCES.md`, paper/tool aperti pertinenti; confronto con pratiche professionali (**studio online attento obbligatorio** prima di proporre una soluzione).
4. **Alternative** — almeno due strade confrontate (vantaggi, limiti, licenza, costo PC), con fonti citate.
5. **Decisione esplicita** — logica scelta scritta (ledger o nota di fase) **prima** del patch — **dopo allineamento autore** se c’è biforcazione (vedi STOP decisionale).
6. **Vincoli runtime** — no LLM giudice; Windows portable; no Docker non autorizzato; budget risorse.
7. **Dopo il codice** — prova **in GUI** (AGENTS §24); aggiornare `RESEARCH_LEDGER`, `COMPONENT_REGISTRY` e `11_CHECKLIST_AVANZAMENTO.md`.

## STOP decisionale (anche in Agent mode) — vincolante

Agent mode **non** autorizza a scegliere al posto dell’autore quando la scelta cambia binari.

### Quando fermarsi e chiedere

Fermarsi **prima** di scrivere/patchare codice (o di far patchare un subagente) se si verifica almeno uno:

- due o più soluzioni plausibili con trade-off diversi (licenza, qualità, tempo PC, rischio editoriale);
- cambia perimetro (densità, famiglie, diritti, UI, cosa entra in blacklist/ammessa);
- impatto irreversibile o difficile da disfare sul patrimonio/progetto;
- UNKNOWN su un fatto che solo l’autore può chiudere (policy, gusto, freeze, APPROVED_AUTHOR);
- contrasto tra Evergreen / piano 05 / mandato corrente;
- il subagente propone una strada non studiata online o non confrontata.

### Come fermarsi

1. Completare lo **studio locale + online** (punti 1–4 sopra).  
2. In chat, in **parole semplici** (niente tecnicismi non chiesti):  
   - cosa abbiamo capito, come se lo spiegassi a un non programmatore;  
   - qual è la strada **migliore per il libro**, e perché (onestà: certi/incerti);  
   - se serve, un’alternativa in due righe, senza alfabeto A/B/C oscuro;  
   - domanda chiara: “Procedo così?” / cosa manca da te.  
3. **Attendere** risposta. Non implementare di nascosto.  
4. Default quando l’autore dice “usa il meglio / non rimandare”: costruire **tutto il pacchetto necessario ora**, non una metà.  
5. Solo dopo decisione: implementare; **verificare empiricamente** (test/GUI); aggiornare ledger + checklist avanzamento.

### Niente “dopo”

Se un pezzo serve al risultato della fase, entra **ora**.  
“Lo facciamo dopo” è ammesso solo se farlo ora nel posto sbagliato **peggiora** il prodotto (es. giudizio sul bello delle frasi = Qualità, non setaccio).  
In quel caso va detto in parole semplici e il pezzo utile equivalente (es. frequenza come preferenza, non come taglio cieco) va comunque agganciato ora.

### Verifica empirica

Fine pezzo = prova che funziona come promesso (GUI e/o test), non solo file di testo.

### Cosa non è STOP decisionale

- Bugfix meccanici già coperti da contratto (crash, indentazione, path sbagliato).  
- Esecuzione di una decisione **già** presa dall’autore in questa fase.  
- Lettura/studio/ricerca senza patch.

## Divieti

- Implementare “un pezzo Mix/GUI” ignorando setaccio/schede/rete della sequenza.
- Inventare fatti LMP (UNKNOWN → falso VALIDATED).
- Dichiarare 100×300 (o qualsiasi densità) con fixture, padding o densità falsa.
- Usare subagenti che saltano studio locale+rete sulla fase assegnata.
- Trattare i soli `.md` come consegna al posto di funzionalità esplorabile.
- Continuare in Agent mode su una biforcazione **senza** domanda all’autore.

## Prompt minimo per subagente (da includere)

> Prima di modificare codice: (1) smonta i file della fase, (2) leggi i link in `Piani/05_Schede_Cascata_Libro/10_Link_diretti.md` e `LMP_SOURCES.md` pertinenti, (3) studia online alternative, (4) dichiara la logica. Se c’è biforcazione decisionale, NON patchare: restituisci opzioni A/B + fonti al coordinatore per STOP autore. Rispetto PC ≤85%. Target densità prodotto ~300 forme/pagina × ≥100 pagine. Non greenfield. Checklist: `11_CHECKLIST_AVANZAMENTO.md`.

## Registrazione

Ogni fase chiusa (anche solo studio) → voce in `Evergreen/LMP/RESEARCH_LEDGER.md` + `.jsonl`  
+ aggiornamento stato in `Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md`  
(problema, fonti, metodi, decisione, limiti, test).

## In parole semplici

Prima di costruire, si studia (anche su Internet) e si confrontano strade.  
Se serve una scelta tua, mi fermo, ti spiego le opzioni e aspetto.  
Poi costruiamo sul binario che hai scelto. Teniamo una checklist di cosa è fatto e cosa manca.
