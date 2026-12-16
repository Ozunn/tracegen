# Tracegen – modello numerico D, esperimento P001

NON è una decisione editoriale, una certificazione o una promozione CURRENT. Non altera Tracegen o il patrimonio live. Tutte le frasi sono candidati P001, incluse quelle nascoste dal Rastrello: la prova è matematica, non di eleggibilità o bellezza.

## Due libri A5 completi
- D1: scegli 00–99 e 0–9, una scelta per area; accosta i numeri, conserva gli zeri. Per k=742 cerca 0742 e 1742. Due frammenti, nessuna somma, nessun mescolamento di chiavi. 43 pagine, 2.000 voci, 50 per pagina di dizionario. Funziona per qualsiasi corpus di 1.000 pensieri distinti; 15.000 richiedono un diverso dominio di selezione e una nuova impaginazione.
- D3: scegli scheda 00–39 e due cifre 1–5, prima di vedere le parole. Cerca una sola scheda. Sostituisci A e B con le rispettive parole, mantieni i termini fissi. Maiuscola iniziale e punto. 22 pagine, 40 schede, 480 occorrenze nei domini/fissi, 291 forme distinte nel pack. Funziona per P001 perché ogni gruppo è un prodotto chiuso 5×5; non per un corpus arbitrario.

D2 (non impaginato): indice di chiavi e dizionario di token o chunk deduplicati. 1.000 righe di indice, 291 forme e 4.000 riferimenti a parole, oppure 451 chunk distinti per banca (173 A + 278 B) e 2.000 riferimenti a chunk. Più compatto potenzialmente, più passaggi per il lettore.

## Replay
Python standard library: `python verify.py`. Verifica il file decoder.json congelato contro il CSV, esaustivamente. `python build_data.py` ricrea il decoder e il report deterministici (seed 20261214). Gli script PDF richiedono reportlab e DejaVu Sans/Serif installati; percorsi font Linux da adattare su Windows. Font non inclusi. PDF già pronti per la lettura.

Risultati eseguiti: D1 e D3, 1.000 chiavi valide, 1.000 testi esatti distinti, 0 estranei e mancanti, 800 riflessioni e 200 consigli secondo P001. Verificati anche 2.000 indirizzi/frammenti fisici D1 e tutte le 40 schede D3 via estrazione PDF posizionale; render di pagine campione ispezionati. Nessun test di usabilità su lettori reali, nessuna prova di tipografia a 300 forme distinte per pagina.

## Riferimenti
- Donald Knuth, ranking/unranking, basi miste: https://cs.stanford.edu/~knuth/papers/poly-Bernoulli.pdf
- Carnegie Mellon, enumerazione: https://www.cs.cmu.edu/~cdm/resources/15-enumeration.pdf
- Codebook numerati: https://www.ww1ciphers.com/chapter/general-ordered-one-part-codebooks

Non si tratta di una cifra segreta o di un oracolo predittivo: solo consultazione indicizzata.
