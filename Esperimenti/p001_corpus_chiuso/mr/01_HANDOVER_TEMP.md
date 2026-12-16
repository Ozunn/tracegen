# Handover temporaneo — P001

## Stato
All'inizio la Libreria era in revisione e i 1000 candidati stavano in `Must review/da smistare`, senza lo ZIP annunciato e senza REPORT.json. Quei file sono stati spostati in `Esperimenti/p001_corpus_chiuso/input/`. La libreria viva non è stata riscritta: l'hash di `studio/data/project.json` è uguale prima e dopo la misura.

## Cosa è stato misurato
1000 frasi, 4000 occorrenze, 291 forme. 800 riflessioni e 200 consigli. Lunghezze: 200 da 3 parole, 600 da 4, 200 da 5. Le 200 da 5 parole portano il rettangolo e restano fuori dal perimetro dei 4 simboli, ma non coincidono con i 200 consigli: i consigli sono 50 da 3 parole, 100 da 4 e 50 da 5.

Ogni blocco da 25 frasi è un prodotto pieno. Unendo i blocchi della stessa firma i prodotti diventano molto più grandi del corpus: 11840 contro 200 (3 parole), 5702400 contro 600 (4 parole), 1161216 contro 200 (5 parole). Esempio di frase estranea: «ascoltare comporta attenzione». Non è nel corpus, ma il percorso linguistico la accetta lo stesso.

La copertura massima senza frasi estranee, dimostrata sui sottoinsiemi, è 25 frasi. Per la firma da 4 parole (24 blocchi) non si è enumerato 2^24: ogni coppia ha un intruso che nessun altro blocco contiene, quindi nessun insieme di due o più blocchi è chiuso.

## Porte
Mix non scorre l'elenco delle 173 porte. Legge la categoria della parola (`morphology.upos`) e la valenza. Sulla forma «accogli» la porta è OBSERVED = VERB: entra. Cambiando la categoria in NOME, non entra più. Una porta che Mix non consulta, anche se alterata, non cambia l'esito. Non si è letto alcun flag di «libro valido».

Due forme non sono in Morph-it: concediti, empatia. Il filtro imperativo, lasciato acceso sulla libreria, riguarderebbe 165 consigli. Non è stato spento. Nel collaudo quelle frasi restano. Molte forme sono già nella blacklist viva (pazienza, cura, e altre): non sono state tolte. Un filtro del programma non è una pagina stampata: il lettore di carta può comunque comporre la frase se le parole sono sul foglio.

## Target
La forma più affollata su un simbolo ha 90 parole, non 300. Il prodotto 300^k non descrive questo pack. Il target di 100 pagine per circa 300 forme resta invariato e non è dimostrato.

## Domanda per il supervisore
Il corpus non è chiudibile con le regole visibili attuali, salvo isolare ogni blocco con un segno che il lettore vede sul foglio. Le tre strade del contratto (prodotto editoriale compatto, percorso visibile, oppure revisione del target) sono una scelta dell'autore. Non ne è stata applicata nessuna.

Il rettangolo è disegnato solo nel collaudo, come rettangolo 2:1, e non è un simbolo del libro.
