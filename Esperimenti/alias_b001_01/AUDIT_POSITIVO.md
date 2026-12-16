# Audit indipendente — percorso positivo B001.01

15 dicembre 2026. Audit separato da chi ha scritto il ponte. Ho riletto i file e rifatto le misure. Non ho modificato il programma, i 122 testi, né Must review. Non ho generato un PDF, non ho premuto Mescola, non ho annullato il lotto sul progetto vivo.

**Verdetto: CONFERMATO**

Confermato vuol dire: i controlli di questa prova diagnostica tornano. Il libro non è finito. Nessuna frase è ammessa. Nessuna certificazione.

## 1. Venti giudizi

File: `prova_positiva/evidence/giudizi.json`. Sono 20 giudizi (il file è un elenco, 386 righe di testo).

- Forma accettata: 8. Nel file il nome è `FORMAL_PASS`.
- Forma rifiutata: 4 (`FORMAL_FAIL`).
- Forma sconosciuta: 8 (`FORMAL_UNKNOWN`).
- Senso sconosciuto: 20 su 20.
- Permesso di entrare nel libro acceso: 0. Tutti e 20 lo hanno spento.

Cause, lette una per una:

- Quattro rifiuti per reggenza. Due volte «sostituire» (B 1-1-1 e B 2-1-1). Due volte «esaurire» (C 1-1-2 e C 2-1-2).
- Le altre quattro frasi con quegli stessi verbi hanno la forma accettata (B 1-1-2, B 2-1-2, C 1-1-1, C 2-1-1). Il senso resta sconosciuto lo stesso.
- Quattro sconosciute perché manca la scheda del verbo «contribuire»: porta D, tutte e quattro.
- Quattro sconosciute perché «prima di» non è un verbo finito: porta E, tutte e quattro.

I numeri richiesti tornano. La forma accettata non fa entrare la frase nel libro.

## 2. Due PDF diversi

Ho aperto il PDF già presente. Non ne ho creato uno nuovo e non ho copiato file.

PDF nuovo, `prova_positiva/evidence/Oracolo_B001_01_DIAGNOSTICO.pdf`:

- Impronta: `54fd5e8ede984085ae61db2d1822c34dc662d66e773828e0ec246ebc1f29721a`
- 100 pagine. Tutte misurano 419,53 × 595,28.
- 230.931 byte. Copertina: «DIAGNOSTICO · 5 porte candidate».

PDF di GPT nel plico, `prova_positiva/Oracolo_B001_01_DIAGNOSTICO.pdf`:

- Impronta: `f3a14d6206cb86a5abb8b46fefc99bb2092971d2c315b0117b0e90f1be0063d1`
- Anche questo ha 100 pagine della stessa misura, ma pesa 263.685 byte.

Le impronte sono diverse. La copertina si somiglia; i file non sono la stessa copia.

## 3. Annullamento, solo su copia temporanea

Ho rifatto `prova_positiva/replay/test_undo_vivo.py` dalla cartella del progetto. Otto prove, tutte riuscite, in meno di un secondo, su uno store temporaneo.

Il progetto vivo `studio/data/project.json` è identico prima e dopo:

- Impronta: `d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd`
- 58.147.776 byte, stessa ora di scrittura.
- Non è comparso un file temporaneo accanto.

Non ho chiamato l'annullamento sul lotto vivo. Quella prova resta non fatta.

## 4. Cinque schermate, tema scuro

Ci sono tutte, in `prova_positiva/evidence/`. Non ne manca una. Non ho visto l'autore aprire la finestra: ho letto le immagini salvate.

- Libreria: tema scuro, 122 in vista, ammesse 0, anteprima diagnostica. La frase in primo piano è «in attesa, fuori dal libro».
- Spezza: taglio proposto e non verificato sulle porte A–E. Pannello «Parole libro A–Z (0)». In basso: «0 forme · 127 frasi». Le 127 sono le 5 banche più i 122 candidati, non 127 ingressi nel pool.
- Mix: porte A–E con le coordinate della prova, e 19 porte vuote (F, G, H, J, K, L, M, N, P, Q, R, S, T, U, V, W, X, Y, Z). Scritta: Mescola non è stato premuto, ammesse 0.
- Qualità: le cause dei 20 incroci e «Ammesse: 0».
- Libro: il PDF è a schermo (copertina e pagina del gesto). Piede: «Prova diagnostica, non versione ufficiale.» L'impronta mostrata inizia con `54fd5e8ede984085`, quella del PDF nuovo. Bifoglio 1/50, cioè 100 pagine.

La riga «Motore precedente: VALIDA» in Qualità non è questa prova. È un resoconto vecchio (`snap_20261211`), con coda FAIL e libro non certificato. Non la conto come esito di questo pilota.

## 5. I 122 non sono entrati

In `split_service.py` il controllo `staging_pool_reason` avviene prima di accettare qualsiasi parola. Se il controllo dà un motivo, la frase viene saltata. Non ho lanciato il ricalcolo dei token sul progetto vivo.

Sul progetto vivo, letti e non modificati:

- 122 candidati del lotto `alias_b001_01`. Stato: candidato. Nessuno bloccato da un lucchetto. Nessuno approvato da una persona. Nessuno produttivo.
- Il lotto è «solo in attesa» e il suo permesso di produzione è spento.
- Sulla singola frase quel permesso non è acceso: il campo è vuoto, non vero.
- Il veto sul pool, ricalcolato in lettura, è `STAGING_ONLY` per tutti e 122.
- Nei 1979 token già presenti nel progetto, zero appartengono ai 122.
- I testi coincidono con il file dei 122. Impronta di quel file: `0f7eabf754690409fc8e84d5138b39da30e30cd84e776c605279faf9f48b4b29`. Non l'ho riscritto.

Lo zero a schermo in Spezza è il pannello filtrato su questo lotto. Non significa che i 1979 token vecchi siano stati cancellati. Significa che i 122 non ne fanno parte.

## 6. Lunghezza dei file

Nessun sorgente ricontato arriva a 400 righe.

`SplitPage.qml` è a 357 righe. È un segnale: è vicino al tetto, non è uno sforamento.

Altri segnali, ancora sotto il tetto: `QualityPage.qml` 396, `MixPage.qml` 396, `bridge_fase7.py` 393, `LibraryPage.qml` 381, `alias_b001_staging.py` 359.

## 7. Cosa non è provato

- Il senso delle 20 frasi. È sconosciuto su tutte.
- Le decisioni umane. Il foglio di revisione è un modulo vuoto: le scelte non sono scritte nel plico. Nel progetto i 122 restano non approvati.
- La densità di circa 300 forme per pagina.
- Una certificazione, una versione ufficiale, un libro finito.
- L'annullamento sul progetto vivo. È provato solo su una copia temporanea.
- Che l'autore abbia aperto la finestra. Io ho letto immagini già salvate.

## Cosa ho contestato, senza ribaltare il verdetto

- La forma accettata non è un via libera: anche quelle 8 restano fuori dal libro.
- «Motore precedente: VALIDA» non è l'esito di questo pilota.
- «Nessuna parola nel pool del libro», con la ricerca sul lotto, non cancella i token dei lavori precedenti.
- I due PDF non sono lo stesso file, anche se la copertina si somiglia.

Il verdetto resta CONFERMATO sui controlli di questa prova. Il libro non è finito.
