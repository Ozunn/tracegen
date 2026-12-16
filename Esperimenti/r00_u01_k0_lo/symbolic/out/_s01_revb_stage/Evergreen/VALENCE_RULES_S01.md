# Valenza S01 — regole originali documentate

**Fonte produttiva:** `symbolic/valence_rules.py` (non T-PAS).  
**T-PAS:** LICENSE_UNKNOWN → solo sperimentale / UNKNOWN; acquisizione FBK opzionale dall'autore.

## Frame dichiarato
`V.ind.pres.2s + ADV + ADJ.fp + NOUN.fp`  
Lo slot cerchio è interpretato come oggetto nominale tipico del verbo (OD).

## Esiti
| Esito | Significato |
|-------|-------------|
| PASS | lemma verbale non in lista intransitivi noti → frame OD euristico |
| FAIL | lemma in `INTRANSITIVE_NO_OD_LEMMAS` (es. dormire) |
| UNKNOWN | forma assente o senza lettura VER |

## Distinzioni obbligatorie
- FAIL valenziale ≠ giudizio editoriale
- PASS schema / PASS_MACHINE ≠ compatibilità linguistica integrale
- PASS valenziale ≠ ogni sostantivo semanticamente accettabile

## Controesempi minimi
- `meriti` + OD → PASS (euristico)
- `dormi` + OD → FAIL
- forma sconosciuta → UNKNOWN
