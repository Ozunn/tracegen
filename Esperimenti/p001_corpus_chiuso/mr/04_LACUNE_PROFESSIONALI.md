# Cosa manca per un ambiente professionale dei pack

Revisione: 2026-12-14. Questo non è un certificato. È l'elenco di ciò che il programma fa già e di ciò che, a mio giudizio, serve ancora prima di trattare i prossimi pack come materiale da libro.

## Cosa è già vero

- Il pack P001 è una fonte della libreria, non un secondo avvio.
- Le 1000 frasi stanno nello stesso elenco delle 951 che c'erano già. L'origine si chiama P001.
- Si può togliere solo quel pack. Le altre frasi restano. La prova è `studio/tests/test_pack_console.py`.
- Dal pulsante Pack si importa, si toglie, si riempiono le pagine e si può scegliere un altro file csv con le stesse colonne.
- I filtri di sempre sono rimasti accesi. Non ho svuotato la lista nera.
- Le pagine visibili nel Libro sono 12. Non sono certificate. CURRENT non è stato toccato.
- Il corpo è calcolato per farci stare circa 300 parole. Con le 54 di adesso il testo resta dentro il foglio e avanza spazio vuoto: è il posto delle parole che ancora non ci sono.
- Lo zoom va dal 50% al 400%. Ingrandisce il foglio già impaginato. Le parole non si ridispongono. Si può trascinare il foglio quando è più grande della finestra.
- Il libro precedente resta recuperabile con «Libro di prima».

## Cosa si vede, in numeri

- Frasi del pack in elenco: 1000. Nessuna era già presente.
- Nascoste dai filtri: 516, tutte per una parola già in lista nera. Il controllo meccanico della frase le aveva lasciate passare.
- Parole della lista nera che pesano di più: comporta (50 frasi), bisogni (40), confini (30), esplora (30), poi lascia, modifica, ridimensiona, significa, conserva, annulla, scegli, prova (25 ciascuna), contrasti, calma, desideri (20).
- Pagine: 12. Tre percorsi.
  - 3 simboli: 23, 5 e 18 parole.
  - 4 simboli: 14, 54, 15 e 54 parole.
  - 5 simboli, col rettangolo: 5, 26, 8, 7 e 26 parole.
- Senza la lista nera, la pagina più piena di questo pack arrivava a 90 parole. Con i filtri accesi, a 54. Il traguardo resta circa 300. Questo pack non ci arriva.

## Cosa manca, e come lo metterei

1. **Dire in faccia perché una frase non si vede.** Oggi il pannello conta le nascoste. Non elenca «questa frase è fuori perché c'è la parola calma». Un ambiente serio mostra la frase, la parola e il filtro, e chiede all'autore se quella parola deve restare vietata. Non lo deciderei io: «calma» e «comporta» non sembrano parole pericolose, ma stanno nella lista già attiva.

2. **Un'occhiata prima di versare il pack.** L'importazione entra subito in libreria. Prima servirebbe un riepilogo: quante frasi, quanti ruoli, quali parole finirebbero in lista nera, quali simboli, e un tasto «mettile dentro» solo dopo.

3. **La grammatica non chiude le combinazioni nuove.** Spezza registra se la parola è verbo, nome, avverbio o aggettivo. Questo non impedisce al lettore di comporre una frase che non era scritta nel pack, se le parole sono stampate sulla pagina. Un filtro del programma che il lettore di carta non vede non protegge il foglio. Per proteggerlo bisogna non stampare la parola, oppure accettare la combinazione.

4. **Il filtro etico, oggi, è la lista nera della singola parola.** Non legge il senso di una frase nata dall'incrocio. Non c'è un giudice automatico, e non va messo un modello linguistico dentro il programma. Un controllo etico professionale, per questo libro, è una lista di parole e di schemi vietati, visibile, più una lettura umana dei pack prima che diventino pagine. Le combinazioni impreviste restano possibili finché le parole sono sul foglio.

5. **I blocchi non sono scritti sulla pagina.** Il lettore vede un solo mucchio per simbolo. Per questo nascono frasi che il pack non ha scritto. Le alternative restano quelle già aperte: un segno visibile del blocco sulla pagina, accettare le frasi in più, oppure cambiare il traguardo delle 300. Non ne ho scelta una.

6. **Il rettangolo è ancora sulle pagine da cinque parole.** È segnato come sperimentale. Non è un simbolo approvato del libro. Un pack professionale non dovrebbe stamparlo finché l'autore non lo accetta.

7. **Le pagine non passano dal pianificatore del Mix.** Il Mix di produzione vuole percorsi fissi (verbo, avverbio, aggettivo, nome) e una densità scelta a mano. Queste 12 pagine seguono i simboli dichiarati dal pack, dopo i filtri. È il modo giusto per vedere le parole nuove. Non è ancora il motore che costruisce 100 pagine da 300 forme.

8. **Diritti e approvazione.** Le frasi del pack entrano come materiale dell'autore, quindi il controllo diritti non le mette in quarantena. Restano «candidato, non approvato». Questo non è un via libera editoriale e non è una certificazione legale. Un pack futuro va accompagnato da chi l'ha scritto e da cosa si può pubblicare.

9. **Scontro tra due pack.** Se lo stesso identificativo torna con un testo diverso, oggi la frase già entrata non viene sovrascritta. Manca un avviso chiaro di conflitto, frase per frase, prima di tenere la vecchia.

10. **Per arrivare a 300 parole a pagina** non basta rimescolare queste mille. Servono molti più modi diversi sulla stessa pagina-simbolo, e strutture intere, non sinonimi sparsi. Il gruppo senza frasi estranee, misurato prima, copre 25 frasi. P002 deve nascere già sapendo questo.

## Parere

L'app adesso è un posto ospitale per i prossimi file: una fonte, un elenco, i filtri, la possibilità di togliere un solo pack, e delle pagine vere da sfogliare. Non è ancora a prova di bomba. La bomba più vicina è la lista nera, che sta zittendo metà del pack su parole ordinarie, senza spiegarlo frase per frase. La seconda è che il foglio può ancora far leggere incroci non scritti. La terza è che 54 non è 300, e non lo diventa filtrando meglio: servono più parole diverse, costruite come strutture chiuse.
