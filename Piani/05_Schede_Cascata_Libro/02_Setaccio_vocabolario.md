# 02 — Fase 1: setaccio del vocabolario

**Priorità:** eleggere ammesse sensate e riempire esclusioni, poi schede LMP.  
**Decisione autore (2026-12-12):** pacchetto completo **ora** — sì al meglio; niente pezzi necessari “dopo”.  
**Addendum oracolo (stesso giorno):** bottone **Setaccia vocabolario** con INT + trattini (libro tipo *Il libro delle risposte*).

## Pacchetto deciso (ordine di implementazione)

1. **Pulizia rumore (obbligatoria ora)**  
   Fuori dal libro: simboli, cifre, faccine, grafie non italiane, spazzatura da etichette Morph-it (abbreviazioni, punteggiatura, simboli, emoticon, marcatori).  
   Nomi propri e prestiti “ingleseggianti”: **da contesto** (non ammessi in automatico).  
   Parole di collegamento (e, non, che…): **restano**.

2. **Interiezioni Morph (`INT`)**  
   Escluse dal lessico-pagina (boh, aahh, ah…).

3. **Parole con trattino**  
   Escluse (es. `a-storico`, `afro-americano`): non servono al libro olistico/introspettivo.

4. **Quanto è comune (preferenza)**  
   Zipf sulle schede: **preferire** in Mix, **non** buttare le rare.

5. **Niente ammissione automatica al libro**  
   Le italiane “pulite” restano **da valutare**.

6. **Registro esclusioni**  
   Ogni esclusione di massa ha motivo e resta **annullabile**.

7. **Temi / giudizio di senso**  
   Non nel setaccio: fase **Qualità**.

## Rastrello GUI (nome ufficiale)

Vocabolario → tab **Rastrello**: manifesto + checkbox filtri + **Esegui rastrello**.  
Manifesto: `Evergreen/RASTRELLO_MANIFESTO.md`  
Registro: `Evergreen/LMP/RASTRELLO_FILTERS.json`  
Servizio: `studio/services/rastrello_service.py` · policy `rastrello_oracolo_v1`.  
Classify: `editorial_classify` **v3**.

## Deliverable fase 1

- [x] Decisione pacchetto documentata  
- [x] Classify rafforzato — `editorial_classify` v3 (INT + trattini)  
- [x] Frequenza soft in scheda — `vocab_frequency` + wordfreq  
- [x] Seed/categorie → blacklist + registro  
- [x] Bottone Setaccia + report in GUI  
- [x] Test — `test_setaccio_fase1` + `test_vocab_sieve`  
- [x] Checklist avanzamento aggiornata  

## Stato codice

- `vocab_sieve.py` — `run_sieve_pack`  
- `editorial_classify.py` v3  
- `VocabularyPage.qml` — PrimaryButton Setaccia  
- `BlacklistDrawer` — stessa azione setaccio completo  

## Cascata (vincolante)

Vedi [`Evergreen/RASTRELLO_CASCADE_CONTRACT.md`](../../Evergreen/RASTRELLO_CASCADE_CONTRACT.md):  
blacklist = non usare e non vedere (default, tutte le finestre);  
whitelist operativa = non-black = il programma deve usare;  
ripristino solo dal registro; passport frase = eccezione puntuale.

## In parole semplici

Il **Rastrello** obbedisce al manifesto e comanda tutta la catena: ciò che è black sparisce dalle viste di lavoro e dall’uso, senza cancellare i file. Il resto è ciò che il programma deve usare.
