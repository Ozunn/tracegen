# Contratto cascata Rastrello / blacklist (vincolante)

**Versione:** 1.0 · 2026-12-12  
**Decisione autore:** chat 12/12/2026.  
Collegato a: [`RASTRELLO_MANIFESTO.md`](RASTRELLO_MANIFESTO.md),  
[`CONTRATTO_PIPELINE_EDITORIALE.md`](CONTRATTO_PIPELINE_EDITORIALE.md) §3 registro esclusioni,  
[`LMP/RASTRELLO_FILTERS.json`](LMP/RASTRELLO_FILTERS.json).

## 1. Binario d’uso (comanda tutta la pipeline)

| Insieme | Significato |
|---|---|
| **Blacklist** (registro esclusioni ACTIVE su forma + `vocabulary.blacklist`) | Il programma **non deve usare** queste forme. **Non** cancellazione fisica di Morph, frasi, alias. |
| **Whitelist operativa** | Tutto ciò che **non** è in blacklist = ciò che il programma **deve** usare a valle. |

Stati editoriali (`DA_VALUTARE` / `AMMESSA` / …) restano etichette di scheda;  
per l’**uso a cascata** vale solo il binario black / non-black.

## 2. Vista di default (tutte le stazioni)

Forme in blacklist (e oggetti che le dipendono) **scompaiono dalla vista di default**:

- Vocabolario, Libreria, Alias, Spezza, Mix (liste di lavoro).

Tornano **visibili e usabili** **solo** se rimossi dal **registro esclusioni**  
(singolo ripristino, gruppo/filtro, o ripristino di massa).

**Flag di ispezione** (opzionale, esplicito): “mostra escluse in grigio / elenco nascosti” —  
non è la vista normale; serve solo a ispezionare e decidere.

## 3. Conseguenze a cascata

1. **Vocabolario** — default: solo non-black; flag: black in grigio.  
2. **Libreria** — frasi con almeno un token black: **nascoste** di default; notifica `N frasi nascoste`; click → elenco;  
   - **Passport** (manuale, auditato): eccezione sulla **frase** (non riapre la forma per tutto il libro);  
   - oppure **ripristino forma** dal registro → ricalcolo: frase torna se non restano altre forme black.  
3. **Alias** — tutti gli alias che contengono una forma black: **sospesi** (`DERIVATA`, `cause_of` → esclusione forma); non distrutti.  
4. **Spezza** — pool senza forme black / senza alias sospesi.  
5. **Mix / Libro** — conflitto / blocco se una pagina usasse ancora forme black.

## 4. Anteprima e conferma

Azioni di massa del rastrello: **anteprima impatto** (forme nuove, frasi, alias) → **conferma** → applica + log run (policy, filtri, conteggi).

## 5. Invarianti (invariati dal manifesto)

Niente auto-AMMESSA editoriale silenziosa; Zipf soft; tenere funzionali senza trattino;  
non ban “tema scuro” solo perché tema; esclusioni reversibili.

## In parole semplici

Blacklist = non si vede e non si usa, finché non la togli dal registro.  
Il resto è ciò che il programma deve usare. Niente cancellazioni: solo “non usare / nascondi”.
