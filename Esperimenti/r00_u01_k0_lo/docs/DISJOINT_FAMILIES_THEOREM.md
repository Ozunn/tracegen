# Teorema delle famiglie disgiunte (dominio K0.4)

## Dominio
1. Ogni chiusura ha lunghezza esatta 3.
2. Ogni chiusura usa un soggetto, un verbo e un avverbiale.
3. Le famiglie operative SUBJECT, VERB, ADVERBIAL sono disgiunte.
4. Profilo P3: scelta libera fra le occorrenze residue.
5. Non sono ammesse chiusure di lunghezza > 3.

## Enunciato
Per N ≥ 4 occorrenze etichettate nelle tre famiglie disgiunte, M4 fallisce.

## Argomento
- Per pigeonhole, fra 4 occorrenze almeno una famiglia compare almeno due volte.
- In P3 il lettore puo' costruire prefissi che non formano mai un triplo S+V+A legale entro lunghezza 3 (es. due soggetti prima di completare il triplo).
- Poiche' non esistono chiusure a lunghezza > 3, quei percorsi non recuperano.
- Quindi non ogni percorso massimale chiude → M4_FALSE.

Conferma empirica: ricerca esaustiva su FIRST(L) per N=4 e N=5 → 0 SAT (vedi `EXHAUSTIVE_FIRST_017.json`).

## Non generalizzare a
forme multifunzione; famiglie sovrapposte; chiusure a lunghezza variabile; profili ≠ P3.

## Uso
Evidenza per K1. Non apre K1.
