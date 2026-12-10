# Baseline 001 — prova riproducibile 09/12/2026

Eseguire `python baseline.py` (solo stdlib). Rigenera results.json. A: 6 pagine, 4 forme per pagina, tutte le lunghezze 1–6, circolare, entrambe le direzioni. B: le stesse dimensioni, solo lunghezze pari 2/4/6, alternanza V/A; un avverbio isolato è controesempio per stop a una parola. La prova B è intenzionalmente più restrittiva di quella ipotizzata nella chat precedente: non pretende validità delle lunghezze dispari. C: la cerniera isolata “significa” non funziona come enunciato autonomo.

Lo script controlla enumerazione, conteggi, inversione, assenza di rivisite e parità dei tipi per B. Assume l'assegnazione manuale dei tipi; non esegue un parser, non valida morfologia, valenza, semantica, punteggiatura o qualità. Non è il motore Tracegen. Le parole sono esempi non approvati. Risultati realmente riprodotti in questo pacchetto; non usare numeri della chat come evidenza di test non presenti. A: 65.496 sequenze; B pari: 52.416. Zero inversi mancanti nel modello. Qualità universale NON TESTED.

## Nota di compatibilità v0.2
Artefatti storici invariati. Il nuovo contratto esclude k=1, quindi A non è un test di accettazione: rimuovendo i 24 percorsi a parola singola il conteggio teorico A è 65.472 (non nuovo test di qualità). B resta una baseline ristretta. R00 dovrà definire chiusure e testare assenza di vicoli ciechi; nessuno dei due modelli dimostra il nuovo requisito editoriale.
