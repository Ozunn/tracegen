# Valenza S01 — evidenza positiva (REV.C)

**Fonte produttiva:** `symbolic/valence_rules.py` (V2).  
**T-PAS / CoLFIS / PAROLE:** non fondamento produttivo in questo mandato.

## Regola
| Esito | Condizione |
|-------|------------|
| PASS | lemma in `TRANSITIVE_OD_EVIDENCE` (lista documentata) |
| FAIL | lemma in `INTRANSITIVE_NO_OD_LEMMAS` (es. dormire, essere, esistere) |
| UNKNOWN | assenza di evidenza positiva, o nessuna lettura VER |

Assenza dalla blacklist **non** e' PASS.

## Limiti
- Copertura parziale dell'italiano; fenomeni non supportati: clitici OD, dativo, passivo, causativi.
- PASS ≠ accettabilita' di ogni sostantivo; ≠ qualita' editoriale.
