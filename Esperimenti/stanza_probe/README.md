# Prova Stanza, solo in questa cartella

Stanza ha letto le 72 frasi e i controesempi già scritti nel progetto. Il programma del libro non è stato modificato: gli errori, con la definizione fissata prima, sono passati da 1 a 4.

## Come rifarla

Dalla cartella del progetto:

```text
.\.venv_tracegen\Scripts\python.exe -X utf8 Esperimenti\stanza_probe\esegui.py
```

Esito dell'ultima esecuzione: `prima 1 dopo 4 patch_candidate False`. Uscita 0. Durante l'analisi la memoria usata è arrivata al 59%. Prima e dopo il comando era circa il 56%. Non è scattato il blocco dell'85%.

I pesi italiani stanno nel venv di questa cartella (`stanza_resources`), non nei sorgenti del libro. Pacchetto installato: Stanza 1.15.1 con torch CPU. La scheda Hugging Face parla di pesi 1.16.0: su PyPI il pacchetto arriva a 1.15.1.

## Numeri

Definizione in `DEFINIZIONE_ERRORE.md`, scritta prima dei conteggi. Tabella in `confronto.json`.

| | Prima (Tracegen) | Dopo (taglio sulla frase intera) |
| --- | ---: | ---: |
| Non ricompone | 0 | 0 |
| Ruolo scambiato | 0 | 2 |
| Controesempio noto fallito | 1 | 2 |
| Errori totali | 1 | 4 |
| Frasi intere non lette | 71 su 72 | 0 |
| Pezzi senza funzione chiusa | 46 | non è lo stesso conto |
| Taglio non emesso | 0 | 38 su 72 |

L'unico errore di prima è «La cura ascolta un limite.»: il giudizio scritto chiede fallimento o astensione, il programma dà un passaggio. La scheda T-PAS c'era (6 schemi) e non lo ha fermato. Dopo, lo stesso caso resta un errore, e si aggiunge «Ricordi custodisce esperienze.»: oggi l'accordo lo boccia, il taglio di Stanza lo lascia passare.

I due ruoli scambiati del dopo sono «conserva» in due frasi. Nel dizionario «conserva» è anche un nome, quindi il giudice ha visto solo il verbo della frase secondaria. Non è un miglioramento.

Sui 72 tagli: 34 chiusi, 19 senza soggetto, 8 copertura impossibile, 6 senza oggetto nucleare, 5 con radice che non è un verbo.

Le otto frasi deboli («richiede una distanza», «cerca il silenzio») non entrano negli errori: il testo dice che sono grammaticali. Quattro, con la virgola, il programma attuale non le legge. Stanza ne chiude quattro senza virgola e si astiene sulle altre.

## Licenze

- Codice Stanza: Apache 2.0. Lecito. https://github.com/stanfordnlp/stanza/blob/main/LICENSE
- Scheda Hugging Face `stanfordnlp/stanza-it`: dichiara Apache 2.0, ma è una scheda automatica e non cita i treebank. https://huggingface.co/stanfordnlp/stanza-it
- Modello italiano `combined`, nel codice di Stanza 1.15.1: addestrato su UD Italian ISDT, VIT e, fuori dal solo tokenizzatore, anche TWITTIRO e PoSTWITA.
  - ISDT: CC BY-NC-SA 3.0. Non lecito per il prodotto. https://universaldependencies.org/treebanks/it_isdt/index.html
  - VIT: CC BY-NC-SA 3.0. Non lecito. https://universaldependencies.org/treebanks/it_vit/index.html
  - PoSTWITA: CC BY-NC-SA 4.0. Non lecito. https://universaldependencies.org/treebanks/it_postwita/index.html
  - TWITTIRO: CC BY-SA 4.0. https://universaldependencies.org/treebanks/it_twittiro/index.html
- I vettori `conll17` non hanno una licenza commerciale verificata qui. Incerti.
- Esito modello: non lecito nel prodotto. Il confronto in questa cartella è ammesso. Stanza non è stato importato da `studio/`.

T-PAS:

- Pagina di download FBK: CC BY 3.0 Unported, con modulo di richiesta. https://tpas.fbk.eu/download
- Il file già usato dal programma è dichiarato CC BY-NC 4.0, solo ricerca.
- L'archivio Sketch Engine nel repo resta LICENSE_UNKNOWN.
- Il sito UniPV non si è aperto (errore SSL): non verificato.
- Esito: incerto. Non va promosso. Qui non è stata aggiunta nessuna regola che lo usi. La scheda già presente non ha tolto l'errore di «ascolta».

## Cosa non è stato toccato

Nessuna finestra nuova. In Mix, sul tema scuro già in uso, una riga legge il risultato già misurato e non accende Stanza. Non è stato generato un libro. Non sono stati usati un gold set né i semi come verità linguistica.
