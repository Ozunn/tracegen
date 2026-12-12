# 06 — Testa (schede) e coda (Qualità)

## Accordo autore

> La semantica va gestita nella testa (schede), ma anche nella coda (Qualità).  
> Non delegare tutto alle schede; la botta finale in Qualità.  
> Le schede = grosso del lavoro geometrico della matrice.

## Separazione dei livelli (contratto Qualità)

Da [`Evergreen/CONTRATTO_PIPELINE_EDITORIALE.md`](../../Evergreen/CONTRATTO_PIPELINE_EDITORIALE.md) §06:

Separare: matematica · morfologia · sintassi · valenza · compatibilità lessicale · semantica · qualità artistica.  
PASS_SCHEMA ≠ certificazione linguistica.  
Giudizio artistico **non** dimostrabile solo con matematica.  
UNKNOWN non promuovere.

GUI: [`studio/qml/stations/QualityPage.qml`](../../studio/qml/stations/QualityPage.qml)  
Servizio: [`studio/services/quality_service.py`](../../studio/services/quality_service.py)

Viste interne prescritte: Panoramica, Pensieri, Simboli, Percorsi, Diagnostica.

## Cosa fa la TESTA (schede)

| Compito | Esempio |
|---|---|
| Geometria tratti | genere/numero/modo |
| Obblighi aperti | serve oggetto dopo imperativo |
| Archi SI/NO | quel+cane SI; tre+cane NO |
| Matrice possibilità | contesto × lettura |
| Escludere dal nucleo | porte UNKNOWN |

**Non** decide da sola: “questa frase è bella / filosoficamente giusta / pubblicabile”.

## Cosa fa la CODA (Qualità)

| Compito | Esempio |
|---|---|
| Verifica prodotto / percorsi | ogni scelta su pagina può concludere |
| FAIL noti sempre visibili | anche se audit a campione |
| Annotazioni S0–S3 / UNKNOWN | merge sicuro; IA≠human-approved |
| Semantica di composizione | senso complessivo del pensiero |
| Policy editoriale residua | rischi, tono, fuori filosofia |
| Link alla stazione causa | diagnosi copiabile |

Soft usage/ergonomics possono alimentare **ranking o alert** in coda, non porte Mix.

## Alias e diritti (né solo testa né solo coda)

- Screening: [`phrase_screening.py`](../../studio/services/phrase_screening.py), [`rights_screening.py`](../../studio/services/rights_screening.py)
- Alias ammessi devono restare nel dominio profilato
- Lock alias ≠ certificato semantico (contratto)

## Anti-pattern da evitare

1. Scheda “piena” di float inventati → falso verde geometrico.
2. Qualità che riduce tutto a “assenza di FAIL campionati”.
3. Mix che usa solo POS e spera che Qualità ripari la rete.
4. LLM runtime come giudice (vietato da AGENTS).

## In parole semplici

Le schede costruiscono le strade percorribili. Qualità controlla se il viaggio ha senso e qualità da libro vero. Servono entrambe; nessuna sostituisce l’altra.
