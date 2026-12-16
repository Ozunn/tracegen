# Audit indipendente — Alias B001.01

Data: 2026-12-15. Auditor diverso da chi ha importato e da chi ha scritto il metro.
Non ho modificato il programma, i 122 testi, il metro, né `Must review/`.
Nessun download. Nessun PDF. Nessun clic su Mescola.

## Verdetto: CONFERMATO

Confermato solo questo sottolotto, sui controlli richiesti.
Il libro non è finito. Non c'è certificazione. Il 28/28 non giudica il senso.

## 1. Tre prove rieseguite

Chiamate, in una cartella temporanea, le tre prove chieste:
`test_roundtrip`, `test_nominal_reading_does_not_cancel_verb`,
`test_sentence_keeps_shared_reading`.

Sono andate a buon fine. Il file del progetto vero non è cambiato
(stessa impronta prima e dopo). Questo non è un esito del libro.

## 2. Tabella dopo: 28/28 di forma

Ricalcolato `score_context.py` su `evidence/benchmark_dopo.jsonl`.

- 28 su 28
- false_accept 0
- false_reject 0
- root_mismatch 0
- il file coincide con il metro attuale, riga per riga

In tutte e 28 le righe il campo `semantic` è `UNKNOWN`.
Il 28/28 è solo un giudizio di forma. Non dice se la frase ha senso.

Nel foglio di controllo il senso è già segnato a parte:
3 casi FAIL (C22, C23, C24) e 3 casi REVIEW (C21, C25, C26).
Il metro li lascia UNKNOWN. Se la forma torna, il 28 li conta lo stesso.
Esempio: «Il rimorso misura tre chilometri» è forma accettata e senso non giudicato.
Le altre 22 frasi, nel foglio, hanno senso UNKNOWN anche loro.

## 3. Tabella prima

Ricalcolato anche `benchmark_prima.jsonl`. Coincide con il file già salvato
e con il metro vecchio (quello che scartava il verbo se la parola era anche un nome).

- 25 su 28
- false_accept 0
- false_reject 3: C01, C03, C22
- root_mismatch 1: C02 (prendeva «finisce» al posto di «conserva»)

## 4. Schermate

Ho letto i file `libreria_candidati.png` e `spezza_proposta.png`.
Non ho aperto la finestra dal vivo. L'autore non l'ha aperta davanti a me.

Libreria, tema scuro, intestazione «sperimentale · non certificato»:
filtro `alias_b001_01`, 122 in vista, 0 ammesse, etichetta «candidato»,
dettaglio «candidato, non approvato».
Il riquadro in alto («Semi in elenco: 72») è un altro conteggio, non questi 122.

Spezza, tema scuro: 122 frasi spezzate.
Sulla prima, la proposta ricompone il testo e la forzatura non ricompone.
A destra, parole del libro: 0. In basso: 0 forme.

## 5. Il metro non è una lista di frasi

In `studio/services/metro_clause.py` e nel suo test non ci sono eccezioni
sulla frase intera. Non compaiono «conserva», «umiltà», «chilometri»
come casi speciali. «conserva» è solo la frase di esempio del test.
Il metro guarda le letture della parola (verbo finito, accordo, reggenza).
Ha elenchi di paroline grammaticali, non un elenco di frasi da far passare.

Un altro file, il controllo delle porte, ha una regola sui chilometri
e una lista di esempi. Il metro di questo 28/28 non la usa.
Per questo C22 resta forma sì, senso UNKNOWN.

## 6. I 122 e i 759, contati senza un nuovo import

Lettura sola del progetto e del registro. Nessun secondo inserimento.

- Frasi del lotto: 122. Stato: candidato. Approvate: 0. Produttive: 0. Bloccate: 0.
- Schede Alias di questi 122: 0 (nel progetto le schede Alias vecchie sono 1000, nessuna è di questo lotto).
- Token del libro presi da questi 122: 0 (i token esistenti sono 1979, di altre frasi).
- Testo dei 122 presente nei token: 0.
- Registro: 928 decisioni. PENDING_REVIEW: 759. DEFER: 24. Esclusi: 10. Reinterpretati: 135.
- I 122 usano proprio quelle 135 fonti reinterpretate.
- Nessuna delle 759 PENDING è tra le fonti dei 122, né è entrata come Alias.
- Il lotto è segnato solo staging, produzione non ammessa, registro non importato come Alias.
- Nel progetto restano 1951 frasi vecchie, fuori da questo lotto. Non le ho toccate.

Punto che contesto, senza ribaltare il conteggio di oggi.
La prova automatica controlla la parola «CANDIDATO» tutta maiuscola.
I 122 sono salvati «candidato», minuscolo. Su quello stato vero,
la funzione che decide l'ingresso nel pool risponderebbe sì.
Oggi non entrano: non hanno scheda Alias e non hanno token.
La prova, così com'è, non dimostra il blocco sullo stato salvato.

## 7. Lunghezza del metro

`metro_clause.py`: 398 righe fisiche. Il tetto del progetto è 399.
È al limite. Non l'ho modificato. La prossima aggiunta lo sfora.

## 8. Cosa non è provato

- Il senso delle frasi.
- Il libro, le pagine, la mescola, un PDF.
- Una certificazione.
- Una finestra aperta dall'autore in persona durante questo audit.
- Le 1951 frasi vecchie e le 1000 schede Alias già presenti.
- Che il buco maiuscolo/minuscolo resti innocuo se qualcuno crea dopo una scheda Alias.

Lo snapshot del progetto è vuoto e le stazioni dopo Spezza sono segnate da rifare.
Non ne faccio una certificazione, e non so com'era lo snapshot prima di questo lotto.

## In parole semplici

Il controllo chiesto torna: le tre prove rieseguite vanno a buon fine,
la forma delle 28 frasi di prova è 28 su 28, prima era 25 su 28,
i 122 testi si vedono come candidati e non sono nel libro,
e i 759 in attesa non sono entrati.
Il 28 su 28 non vuol dire che le frasi abbiano senso.
Il libro non è fatto.
