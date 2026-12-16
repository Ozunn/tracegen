# Passaggio — modello numerico D

## Fatto

Il pacchetto del supervisore è stato letto per intero ed eseguito. `verify.py` con UTF-8 conferma 1000 chiavi legali per D1 e per D3, testi uguali al CSV, 0 estranei, 0 mancanti, 800/200. Lo stesso script, letto con la codifica di Windows (cp1252), fallisce: `creatività` diventa una parola storpiata e il confronto col CSV non torna. Il file del supervisore non è stato modificato. Il codice di Tracegen legge il decoder con `encoding="utf-8"`.

I due PDF del supervisore sono stati riletti dalle posizioni delle parole, non dal generatore. D1: 2000 indirizzi, 1000 pensieri esatti. D3: 40 schede. Dieci schede iniziano con lo spazio variabile: la maiuscola sta sulla parola scelta, non sulla parentesi `[A]`. Con quella regola, anche il PDF D3 ricostruisce i 1000 pensieri.

Tracegen ha stampato i propri PDF A5, carta chiara, e li ha riletti con lo stesso controllo: di nuovo 1000/0/0 e 800/200. D1 ha 43 pagine, D3 ne ha 22. Una pagina di etichette finte non esce dal foglio.

Nella finestra scura, pulsante Oracolo: si scelgono 74 e 2, si conserva la chiave 742, e solo dopo compaiono i due pezzi e la frase «Concediti una parentesi per ascoltarti.». In D3, scheda 11 con A1 e B1, la scheda è vuota di parole finché non si preme Apri. Poi esce «Ascoltare richiede attenzione.».

## Confronto

D1 chiede 2 ricerche, su due elenchi ordinati. Occupa 43 pagine perché stampa 2000 pezzi, anche se molti si ripetono.

D2, sul corpus vero: 1000 righe di indice e 291 forme (26 pagine se si stampano 50 righe a pagina) oppure 451 pezzi distinti (30 pagine). Le ricerche diventano circa 5 se si cerca ogni parola, oppure 3 se si cercano i due pezzi. Più compatto di D1, più passaggi. Non è stato impaginato.

D3 chiede 3 letture ma sulla stessa scheda. 22 pagine. La scheda più ricca ha 13 forme diverse. Funziona perché ogni gruppo di P001 è un prodotto chiuso 5×5. Non è stato fuso con un altro gruppo.

Se il lettore somma 74 e 2 ottiene 76, e la frase è un'altra frase vera («Il dolore non spiega tutto.»). Su 1000 chiavi, 990 cambiano pensiero in silenzio e 10 restano uguali. Se sposta lo zero in fondo, 99 chiavi su 100 cadono su un pensiero diverso. Se scambia le due banche, nessuna frase resta nel corpus. Se apre la scheda successiva con le stesse cifre, su 975 coppie il testo non coincide mai. Sono errori di procedura, non un conteggio di lettori veri.

## Scala

Mille è il corpus reale. 5000, 10000 e 15000 sono etichette, non frasi italiane. Le pagine (203, 403, 604 per D1; 106, 211, 316 per D3) applicano la stessa densità misurata sui libri veri. Non sono stati stampati quei libri di etichette. Il rapporto 80/20 torna perché quei numeri sono divisibili per 5. 10007 non si divide in due aree esatte: o resta un buco, o un pensiero riceve due numeri. Non è stato scelto.

## Limite

La blacklist della libreria non è stata spenta e non è stata applicata a questa edizione. Toglierla dai 1000 pensieri aprirebbe buchi: sarebbe un'altra edizione, non un ritocco silenzioso. La libreria viva e CURRENT non sono stati toccati. Nessuna regola è stata adottata.
