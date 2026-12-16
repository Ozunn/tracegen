# Domande per il supervisore

## 1. La blacklist delle parole non e' un divieto di frase

Problema: il registro esclude forme per classi del setaccio (imperativo, condizionale, e anche «delle», «che», «al» segnate come nomi propri). L'unica voce di oscenita' trovata nei mille testi e' la parola «due».

Se si cancella ogni frase che contiene una di queste forme, si buttano centinaia di pensieri per un motivo che non e' la frase.

File: `studio/services/exclusion_registry.py`, `studio/services/pack_intake.py`.

Decisione chiesta: quali codici del registro possono vietare una frase intera, e quali restano solo un filtro del vocabolario.

## 2. Pagina da 50 frammenti

Un dominio 50×50×44 e' stato verificato senza rifiuti formali e senza rifiuti semantici noti. Non e' stato stampato: la pagina attuale del libro e' stata riempita con circa 20 frammenti per ruolo, e sei porte cosi' fatte mettono piu' parole nel volume di una sola porta da 50.

Decisione chiesta: la geometria deve restare quella del riferimento, anche se ci stanno meno di 50 righe, oppure si puo' provare un riempimento piu' fitto senza cambiare carattere e margini.

## 3. Senso non deciso

Nel dominio stampato il giudice formale accetta gli incroci e il senso resta sconosciuto. I rifiuti semantici noti sono stati tolti. Le frasi non sono ammesse.

Decisione chiesta: un diagnostico puo' continuare a mostrare gli incroci con senso sconosciuto, come ora, finche' non c'e' una firma.

## 4. Porte D ed E

Nel pilota annotato il centro di D e' solo «contribuisce a» e il centro di E e' solo «prima di». Un solo centro non riempie una pagina. Non sono state forzate nella struttura nome-verbo-oggetto.

Decisione chiesta: descrivere i quadri reali prima di scrivere un giudice nuovo. Il codice «D» del vecchio giudice e' un imperativo, non la porta D del libro.
