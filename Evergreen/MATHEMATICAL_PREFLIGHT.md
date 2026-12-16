# MATHEMATICAL_PREFLIGHT

Diagnosi matematica **prima** del solutore pagine.

## Attivo (Prompt 032+)
Per famiglie fattorizzabili e pagine monotipo: vedi
`PAGE_DIVERSITY_PREFLIGHT.md` e `FACTORIZABLE_FAMILY_SPEC.md`.
Il nucleo all-start sotto resta **storico** (direzione superata).

## Nucleo all-start (`all_start_core`) — STORICO
Sul catalogo finito con all-start obbligatorio (non attivo come prodotto):

1. Siano attive le formulazioni A
2. Parole = unione delle forme in A; inizi = prime forme di A
3. Bloccate = parole che non sono inizi
4. Riduci A alle sole formulazioni le cui forme sono tutte inizi
5. Ripeti fino a punto fisso

**Correttezza:** se una formulazione usa una forma bloccata, quella forma non puo' comparire su nessuna pagina all-start; quindi la formulazione non puo' appartenere al catalogo operativo chiuso sotto all-start. Iterando si ottiene il massimo sottoinsieme di formulazioni chiuso rispetto a "ogni forma e' anche un inizio".

Questo nucleo e' **necessario** nel dominio finito; **non** certifica la copertura delle pagine.

## Capacita' (necessarie, non sufficienti)
Con P pagine, d parole/pagina, r max pagine per parola, K continuazioni/pagina:

- `D >= ceil(P * d / r)`
- per ogni contesto aperto: almeno `ceil(P * K / min(r, P))` continuazioni differenti

Esempio storico (stima prudente d=60): P=100, r=25, d=60 → D≥240; K=1 → ≥4 alternative; K=2 → ≥8.

Esempio **target prodotto attivo** (chiarimento 11/12/2026, d≈300): P=100, r=25, d=300 → occorrenze=30000 → D≥ceil(30000/25)=**1200**; K=1 → ≥4 alternative (stesso schema b); con r=1 → D≥30000. Ricalcolare sempre se cambiano P, d, r, K.

## Dimostrazione del limite (conteggio)
Siano P pagine, densita d, massimo r pagine per parola, K continuazioni richieste per pagina.

- Occorrenze totali = P·d. Ogni parola appare al piu' r volte ⇒ servono almeno ceil(P·d/r) parole differenti.
- Per un contesto aperto: sulle P pagine servono P·K uscite. Una stessa continuazione puo' coprire al piu' min(r,P) pagine ⇒ servono almeno ceil(P·K/min(r,P)) continuazioni differenti.

Questi limiti sono **necessari**. Non dimostrano fattibilita' (mancano all-start, unicita' pagine, policy).

## Esito 029 (riprodotto)
88 formulazioni, 319 parole differenti, 33 inizi → nucleo all-start = **0** formulazioni.
