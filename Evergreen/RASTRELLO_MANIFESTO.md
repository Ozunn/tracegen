# Manifesto del Rastrello — L’oracolo delle tracce

**Versione:** 2.0 · 2026-12-12  
**Vincolante** per Tracegen (Vocabolario e cascata).  
Registro filtri: [`LMP/RASTRELLO_FILTERS.json`](LMP/RASTRELLO_FILTERS.json) (**albero** `tree_path`).  
Cascata blacklist: [`RASTRELLO_CASCADE_CONTRACT.md`](RASTRELLO_CASCADE_CONTRACT.md) (**comanda tutta la pipeline**).

Collegato a: [`EDITORIAL_POLICY.md`](EDITORIAL_POLICY.md),  
[`CONTRATTO_PIPELINE_EDITORIALE.md`](CONTRATTO_PIPELINE_EDITORIALE.md) §01 Vocabolario / §3 esclusioni.

## Perché “Rastrello”

Il rastrello **passa** sul lessico e decide cosa **non** può stare sul libro-oracolo.  
Non inventa parole. Non giudica il “bello” del pensiero (Qualità).  
Ciò che mette in blacklist **comanda tutta la cascata**: sparisce dalle viste di default e dall’uso, senza cancellare il patrimonio.

## Identità che obbliga i filtri

Libro cartaceo di introspezione, contemplazione, mistero, consapevolezza.  
Più poetico che didattico; evocativo, non slogan.  
Il lettore tipico cerca parole nette, sobrie, senza volgarità né vezzeggiativi da nido, senza imperativi da slogan motivazionale.

## Binario d’uso

- **Blacklist** = non usare e non mostrare (default).  
- **Whitelist operativa** = tutto ciò che non è black = il programma **deve** usare.  
- Ripristino solo dal **registro esclusioni**.

## Invarianti (sempre attivi, non disattivabili)

1. Niente auto-AMMESSA editoriale silenziosa (etichetta scheda ≠ binario d’uso).  
2. Parole di collegamento senza trattino (`a`, `e`, `non`…) restano fuori dalla black di default.  
3. Frequenza / Zipf = preferenza, mai esclusione dura.  
4. Non escludere dolore/morte/oscurità solo perché “pesanti”.  
5. Esclusioni **reversibili** (registro); niente delete fisico.

## Albero GUI (v2)

- Rami espandibili (non lista piatta).  
- Motore di ricerca con **suggerimenti** mentre digiti.  
- Fascia **A–Z** sotto la ricerca (solo lettere presenti nei filtri).  
- Anteprima live; Esegui / Annulla selezione.

Rami principali: Rumore e grafia · Nomi e prestiti · Registro e decoro · Forme verbali · Aggettivi · Altre parti · Contenuto editoriale (dopo).

## Default oracolo (spunte day-1)

**ON (escludono):** rumore strutturale; **forme tronche / incomplete** (troncamento: *abbondan*, *mangiar*…); nomi propri; anglicismi; **oscenità**; **vezzeggiativi/dispregiativi**; interiezioni; **imperativo**; **imperfetto** (restano presente / passato / futuro).  

**OFF (disponibili):** gerundio, congiuntivo, condizionale, infinito, participio, clitici; comparativo/superlativo.  

**Grigi (documented_only):** slogan, moralismo, dialetto, jargon… → Qualità / G2, non Morph.

Non esistono filtri “banna tutti i verbi / tutti gli aggettivi”: solo rami morfologici utili al libro.

## Fonti / confronto strumenti

- Liste oscenità: LDNOOBW IT (CC-BY-4.0) in `LMP/data/`.  
- Morph-it: tag `impr` ≠ `impf`; gradi ADJ; valutativi per suffisso.  
- Pattern UX: alberi faceted + typeahead (cataloghi editoriali / CMS moderazione).

## In parole semplici

Il rastrello è la scopa del libro: albero di filtri, cerca e trova, lettere A–Z.  
Oscenità e vezzeggiativi fuori di default; tempi solo presente/passato/futuro; imperativo fuori.  
Ciò che metti fuori non si vede e non si usa finché non lo rimetti dal registro.
