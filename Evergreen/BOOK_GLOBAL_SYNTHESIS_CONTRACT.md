# BOOK GLOBAL SYNTHESIS CONTRACT — Prompt 027

**Stato:** ricerca R00 / U01. NON LOCK. NON approvazione editoriale.

## Separazione obbligatoria delle etichette

| Etichetta | Significato |
|---|---|
| `BLOCK_M4` | Ogni percorso legale sul **solo** blocco ha prima chiusura |
| `PAGE_LOCAL_PROPERTY` | Proprieta locali della pagina (es. multinsieme distinto) |
| `BOOK_M4_WITHIN_H` | Su inventario fisico del libro, entro orizzonte H |
| `BOOK_M4_GLOBAL` | Esiste BOOK tale che ogni TRACE legale ha chiusura (claim forte) |
| `COVERAGE` | Relazione linguaggio/motore (`L_SOUND_SUBSET` / `L_EXACT` / `L_UNKNOWN`) |
| `EDITORIAL_STATUS` | Approvazione umana |

**Vietato:** `P3_BLOCK_SAT_PASS` ⇒ `P3_BOOK_M4_TRUE`.

## Errore di composizione (025/026)

L'unione di multinsiemi SAT **non** preserva M4 sul libro intero.
Il lettore P3 puo selezionare occorrenze appartenenti a blocchi diversi.

## Teorema famiglia IMP/ADV (dominio probe)

Sotto `closed_expand` (niente ADV-only, niente 2 IMP, H=7):

- `count_IMP <= 1`
- `count_ADV <= 6`
- quindi `N <= 7`

Non generalizzare a tutto MODEL_025 ne all'italiano.

## Controesempi GPT (riprodotti)

Bundle `feasible_026_book100` / `book200`:

1. `ascolta` + `ascolta` (due occorrenze) — nessuna chiusura
2. sette ADV distinti (`ancora…ora`) — nessuna chiusura entro len7

## Pipeline richiesta

INPUT: lessico, regole, semantica, profilo, min_len, H, pagine, densita, varieta, doppioni.  
OUTPUT: candidato, vincoli, certificato **oppure** controesempio con `page_id`/`occ_id`, metriche, catalogo chiusure.

Il verificatore deve poter smentire il sintetizzatore (niente stesso hardcoded in entrambi).

## Scala prodotto

100–200 pagine restano obiettivo.  
Finche `BOOK_M4_GLOBAL` e FALSE sui candidati, non dichiarare fattibilita universale libro.
