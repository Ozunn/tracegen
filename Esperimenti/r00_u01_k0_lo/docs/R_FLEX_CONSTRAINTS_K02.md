# Vincoli R_FLEX (K0.2) — dominio circoscritto

Ipotesi di lavoro, **non** dimostrata per tutta la lingua italiana.

## Fonti consultate
- Treccani, *Soggetto* (Enciclopedia dell'Italiano): ordine non marcato SVO; VS possibile per ragioni pragmatiche; con inaccusativi VS puo' essere non marcato.
- Treccani, *Ordine degli elementi*: VS con inaccusativi spesso non pragmaticamente marcato.
- Treccani, *Sintagma verbale*: accordo soggetto-verbo; avverbiali frasali a posizione relativamente libera.
- NLTK CCG howto: spike soltanto; assenza di parse CCG ≠ sgrammaticatezza.

## Condizioni effettive nel motore K0.2
1. Multinsieme categorie da letture validate: INDEF + V1 + ADV.
2. Lettura V1: `combinatory_type = S\NP`, frame intransitivo `*:F_V1`.
3. Accordo: verbo 3a persona, numero Sg (soggetto indefinito 3sg).
4. Lettura dichiarativa.
5. Capacita d'ordine del verbo (`SV`, eventualmente `VS`).
6. Avverbiale temporale con sense TIME e scope clausale.
7. Semantica: `AT(ADV_SENSE, VERB_SENSE(SUBJ_SENSE))`.
8. G3_FORMAL: lunghezza >= 3, almeno 2 forme distinte in traccia K0.

## Classificazione ordini (candidato storico)
| Sequenza | Mark | Note |
|---|---|---|
| tutto cambia oggi | UNMARKED | SV+ADV |
| tutto oggi cambia | MARKED_BUT_LICENSED | ADV mediale |
| cambia tutto oggi | MARKED_BUT_LICENSED | VS (piu naturale se inaccusativo) |
| cambia oggi tutto | MARKED_BUT_LICENSED | VS+ADV |
| oggi tutto cambia | MARKED_BUT_LICENSED | ADV iniziale |
| oggi cambia tutto | MARKED_BUT_LICENSED | ADV iniziale + VS |

Nessuna whitelist di stringhe: l'accettazione deriva da proprieta lessicali + regole.
