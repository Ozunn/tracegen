# Mappa delle prove

| Criterio | Esito | Prova | Come rifarla | Limite |
|---|---|---|---|---|
| 13 prove del plico | PASS | `replay/test_patch.py` | dalla cartella estratta: `python -X utf8 replay/test_patch.py` | Store in memoria, non il database |
| 2 prove del metro | PASS | `replay/test_metro_safety.py` | stesso modo | Letture sintetiche, non Morph-it |
| 122 veri fuori dal pool | PASS | `evidence/AUDIT_PATCH.md` | `studio/tests/test_alias_b001_patch.py` nel progetto, non in questo ZIP da solo | Serve il progetto vero, in copia |
| Scheda approvata e lucchetto | 0 ingressi | stesso test | crea la scheda nella copia, non nel vivo | La scheda da sola, senza la frase, può risultare eleggibile |
| Libreria | 122 in vista, 0 ammesse | `evidence/libreria_candidati.png` | filtro `alias_b001_01` | L'autore non l'ha aperta qui |
| Spezza | 122 tagli, 0 parole | `evidence/spezza_proposta.png` | stesso filtro | Da revisionare, contratto non provato |
| Moduli GPT | byte identici | impronte nel checks | confrontare con il plico | — |
| Libro | NON FATTO | — | — | Nessun PDF |

Prova Windows, rifatta dal coordinatore prima di questo ZIP: pool_in 0, STAGING_ONLY 122, NON_ELIGIBLE_STATE 2 (frasi finte di controllo), recomposes 122, contract_verified 0, needs_review 122, impronta del progetto vivo uguale.
