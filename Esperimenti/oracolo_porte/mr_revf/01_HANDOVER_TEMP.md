# Handover temporaneo — Porte REV.F

## Stato iniziale e finale

All'inizio la porta A stampata univa tre elenchi da 100 pezzi. Il programma cercava un verbo dentro il pezzo e teneva la prima lettura. Così «Il volto» e «Il ricordo» finivano tra i predicati, perché volto e ricordo possono anche essere verbi. I pezzi erano stati presi dal PDF, e il ruolo originale (soggetto, predicato, oggetto) si perdeva.

Alla fine la porta A si legge solo dal serbatoio strutturato. Ogni pezzo è analizzato per intero. «Il volto» e «Il ricordo» restano gruppi nominali e stanno tra i soggetti. I numeri locali ricominciano da 1. Lo snapshot è congelato e il PDF stampa quello stesso elenco.

## Come decide il programma

1. Guarda tutte le letture della parola, non la prima.
2. Se un articolo chiude un gruppo nominale, la lettura verbale della stessa parola non fa da predicato. È il caso di «Il ricordo»: ricordo può voler dire «io ricordo», ma «Il ricordo» è un nome.
3. Se lo stesso pezzo ammette due analisi complete, il risultato è dubbio. Il dubbio non passa.
4. Soggetto, predicato e oggetto devono andare d'accordo per persona e numero.
5. L'oggetto deve essere un argomento del verbo. Se la scheda del verbo manca, il pezzo non passa. Se la scheda c'è ma il senso conosciuto contraddice l'oggetto, il pezzo non passa. Se il senso non si può controllare, resta sconosciuto: non viene chiamato un successo del senso.

Fonti usate: Universal Dependencies per l'italiano (soggetto, oggetto, articolo) e la guida T-PAS per gli argomenti del verbo. La scheda T-PAS è già sul computer, licenza CC BY-NC 4.0, e non è stata messa in questo pacchetto. L'estratto morfologico riguarda solo le 108 forme usate: Morph-it è CC-BY-SA 2.0, Flexit è MIT.

## Numeri

- Soggetti tenuti: 42. Predicati: 18. Oggetti: 29.
- Incroci: 42 × 18 × 29 = 21924. Testi distinti: 21924.
- Errori formali: 0. Dubbi formali: 0. Sensi contraddetti: 0.
- Sensi verificati: 0. Sensi sconosciuti: 21924.
- Parole nei tre elenchi: 205. Forme diverse: 109. Non è 300.
- Dieci predicati su diciotto contengono ancora «a volte», perché nel serbatoio non esiste la frase senza quell'avverbio. Non sono stati aggiunti per riempire la pagina.
- Tredici verbi sono usciti perché non hanno scheda: abbozzare, adombrare, affiorare, contraddistinguere, custodire, delineare, dischiudere, disvelare, documentare, illuminare, racchiudere, testimoniare, tratteggiare.

Hash snapshot: `9b6097415fbbe79d88643771462cb256885a80725f03b4b3f251b401e606b180`
Hash dei 21924 giudizi: `d73099b2323345b57d96272b18d2b0ed9c262296ab2a43f592f4fadbbc773b59`

## Controesempi, tutti rifiutati

- Un dubbio sincero Il volto le nostre priorità.
- Un dubbio sincero Il ricordo le nostre priorità.
- può gradualmente mettere in risalto Il volto a volte può affinarsi.
- Un dubbio sincero può mettere in discussione a volte può affinarsi.
- Un dubbio sincero un aspetto del carattere. le nostre priorità.

La frase che la finestra mostra con i numeri 1, 1, 1 è: «La biografia conserva a volte un'affinità.» Il senso di questa frase non è verificato.

## Cosa contestare

Fatto: il ruolo dei pezzi della porta A è stato ricontrollato su tutti gli incroci.
Ipotesi: i nomi astratti del serbatoio non compaiono negli esempi dei tipi T-PAS, e per questo il senso resta sconosciuto su tutti i 21924 incroci.
Limite: le porte B, C, D ed E usano ancora il vecchio controllo e non sono state allargate.
Proposta al supervisore: dire se un dominio formalmente pulito, con il senso tutto sconosciuto, è la correzione attesa, oppure se la porta non deve crescere finché una parte del senso è davvero confermata.

Non è il libro. Non è una regola. Non certifica nulla sulla vita di chi legge.
