# Audit indipendente — sblocco B001.02

Chi scrive non ha fatto l'integrazione. Ha solo rimisurato.

**Verdetto: CONFERMATO.**

Il libro non è finito. Questo foglio non è un via libera, non è una certificazione e non è un PASS del libro. Ammesse nel libro: 0.

Non ho generato un PDF, non ho premuto Mescola, non ho importato i 42, non ho chiamato l'annullamento, non ho modificato il programma, i 122 testi né Must review/. Non ho scaricato nulla.

## 1. Prove rifatte

Dalla cartella `Esperimenti\alias_b001_02`, con il Python del progetto:

- `replay\test_contract.py`: 12 prove, tutte riuscite.
- `replay\test_argument_shape.py`: 10 prove, tutte riuscite.

## 2. Giudizi attuali del pilota

Li ho chiesti alle funzioni già nel programma, in sola lettura: `judgments` e la vista di Qualità. Sono 20 combinazioni.

- Macchina: 10 `FORMAL_PASS`, 0 `FORMAL_FAIL`, 10 `FORMAL_UNKNOWN`.
- Contratto annotato: 20 passaggi. Un passaggio annotato non è la via libera della macchina.
- Valutazione GPT, come etichetta già scritta e riletta dal programma: 16 `ACCEPT_PROPOSED` e 4 `REVISE`. Le 4 revisioni sono tutte sulla porta D. Non ho rifatto io la valutazione GPT.
- Decisione dell'autore: assente. Non c'è un campo di decisione umana. `human_approved` è falso.
- `production_allowed` è falso su tutte e 20. Nessuna è stampabile. Ammesse: 0.

I numeri del checkpoint tornano. Per questo non contesto questo punto.

## 3. Due cambi che non sono un successo

Il checkpoint non li chiama miglioramenti. Li ho rimisurati.

- Porta B, 1-1-2 e 2-1-2: prima la macchina accettava, ora non decide. I testi sono «la cura del modo in cui trattiamo gli altri». Nel dizionario «cura» è insieme nome e verbo (anche «curare»). Il motivo registrato è `scheda_o_reggenza`. Non è un successo.
- «Il coraggio dipende la volontà.»: nel vecchio elenco era un rifiuto (`FAIL`). Oggi la macchina risponde `FORMAL_UNKNOWN`, non stampabile. Non è un successo.
- Fra le 20 combinazioni, nessun vecchio rifiuto è diventato un caso non deciso.
- Quattro vecchi rifiuti hanno oggi solo la forma accettata: B 1-1-1, B 2-1-1, C 1-1-2, C 2-1-2. Il senso resta sconosciuto. Non entrano.

## 4. PDF e snapshot

Ho letto i byte del file, non il foglio vecchio.

- PDF: `Esperimenti/alias_b001_01/prova_positiva/evidence/Oracolo_B001_01_DIAGNOSTICO.pdf`
- Pagine: 100.
- Impronta: `d7b80186100c90188c30ae28ac1f69414c9fd7cb4bff79b94ac0f3a3c3573b0a`
- Lo snapshot nella stessa cartella ha la stessa impronta e id `21be9cfc849b41ae9b96717aaa7bd3d8`.
- Libro chiuso: no. Certificato: no. Permesso di stampa: no.
- Il timbro dei giudizi coincide con i giudizi riletti oggi.
- `Esperimenti/alias_b001_02/evidence/pdf_audit.json` ha ancora l'impronta vecchia `54fd5e8e` e i conti 8/4/8. È il foglio del plico. Non è la prova del PDF di oggi. Non l'ho usata come tale.

## 5. I 42 e il progetto vivo

Ho letto `evidence/reserve_42.json` e `import_lot` in `studio/services/alias_b001_staging.py`.

Il punto è l'assegnazione `proj["alias_staging_undo"]`: c'è un solo giornale di annullamento. Una seconda importazione lo sostituirebbe. Per questo i 42 restano in riserva.

Controllo sul progetto vero, solo lettura:

- Impronta del progetto: `d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd`, uguale a quella del checkpoint.
- Nel vivo ci sono i 122 del lotto precedente, non i 164. I testi dei 122 non sono cambiati rispetto al file di origine.
- I 42 id nuovi, i loro testi e le loro impronte non compaiono nel progetto.
- Il giornale di annullamento già presente riguarda i 122, non i 42.
- Nessuno dei 122 ha il permesso di stampa acceso, né l'approvazione umana.

Non ho importato. Non ho annullato.

## 6. Schermate

Ho letto le immagini salvate. Non ho riaperto lo studio.

- Tema scuro, sia in Qualità sia nel Libro.
- Qualità separa quattro letture: macchina, contratto annotato, valutazione GPT, decisione dell'autore. Ammesse: 0.
- La riga in fondo «Resoconto precedente» non è questo pilota. La coda FAIL di quella riga è un resoconto vecchio. Non la conto.
- Libro: «Prova diagnostica, non versione ufficiale.»

## 7. Lunghezza dei file

Tetto: sotto 400 righe. Nessuno lo supera.

| File | Righe |
| --- | ---: |
| `alias_b001_staging.py` | 359 |
| `oracle_porte_verify.py` | 356 |
| `alias_b001_diagnostic.py` | 273 |
| `alias_b001_book_current.py` | 165 |
| `alias_b001_quality_layers.py` | 138 |
| `alias_b001_work_pool.py` | 82 |

I più vicini al tetto sono `alias_b001_staging.py` (359) e `oracle_porte_verify.py` (356).

## 8. Non provato

Non sono provati, e questo audit non li dà per fatti:

- il senso delle frasi;
- le decisioni umane;
- la densità di 300 forme per pagina;
- la certificazione del libro;
- l'importazione dei 42 nel progetto vivo;
- l'annullamento sul progetto vivo.

Mescola non è stato premuto. Il PDF non è stato rigenerato da questo audit.

## In parole semplici

Ho ricontato da fuori. Le prove piccole tornano, i giudizi del pilota tornano, il PDF è quello dichiarato e i 42 non sono entrati nel progetto vero. Due casi che prima erano chiusi ora sono indecisi: non è una vittoria, e il checkpoint non li vende come tali. Il libro resta una prova diagnostica, con zero frasi ammesse.
