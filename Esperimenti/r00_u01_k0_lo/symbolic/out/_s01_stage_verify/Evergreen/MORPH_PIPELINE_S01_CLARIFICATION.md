# Chiarimento morfologia — Prompt 033 / S01

## unifier / morph_map
| Componente | Stato | Esito |
|---|---|---|
| `lmp/unifier.py` | **NON modificato in S01** | Bug noti **non corretti** |
| `lmp/morph_map.py` | **NON modificato in S01** | Invariato |
| `symbolic/morph_lock.py` + `morph_tags.py` | **Usati da S00/S01** | Pipeline simbolica **esclude formalmente** unifier/morph_map |

Non si dichiara riparato codice non toccato.

## Matching
- Tag Morph-it 0.4.8 parsati in tratti (pos/mood/tense/person/number/gender).
- Lucchetto ruolo via `ROLE_SPECS` strutturato; sottostringhe solo fallback legacy.
- Forma assente in Morph-it → **UNKNOWN** (sconosciuta).
- Letture presenti ma ruolo errato → **FAIL** (incompatibile).

## Livelli distinti
MORFOLOGIA · SCHEMA · ACCORDI/MORFOSINTASSI · VALENZA (T-PAS sperimentale) ·
COMPATIBILITA LESSICALE (famiglia) · SEMANTICA EDITORIALE (S0–S3 umana).
