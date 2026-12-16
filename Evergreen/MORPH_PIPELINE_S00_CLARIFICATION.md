# Chiarimento morfologia — Prompt 032 REV.B (FIX 05)

## Domanda del supervisore
Il Must Review S00 non includeva modifiche a `lmp/unifier.py` e `lmp/morph_map.py`.
I bug precedenti (es. bypass mood) sono stati corretti, aggirati, o esclusi?

## Verdetto empirico
| Componente | Stato nel Must Review S00 / REV.B | Esito |
|---|---|---|
| `lmp/unifier.py` | **NON modificato** | Bug noti **non corretti** in quel file |
| `lmp/morph_map.py` | **NON modificato** | Mapping LMP storico invariato |
| `symbolic/morph_lock.py` | **Usato da S00** | Pipeline S00 **aggira** unifier/morph_map |

## Evidenze
- S00 verifica letture con `morph_lock.has_required_reading` / `lock_word`
  direttamente su SQLite Morph-it (`tag` grezzo, sottostringhe richieste).
- `verify_trace` / `build_book` / test S00 non importano `lmp.unifier`.
- Quindi: **aggiramento intenzionale di perimetro**, non correzione del bug LMP.

## Cosa NON si puo' dichiarare
- Non si puo' dichiarare «bug unifier corretti» solo perche' S00 passa.
- Non si puo' dichiarare morph_map riparato senza diff su quel file.

## Test
- `symbolic/tests_s00.py` e `tests_revb.py` usano morph_lock / fixture.
- Test LMP storici su unifier restano responsabilita' del pacchetto LMP,
  fuori dal gate S00 salvo mandato esplicito.

## Riproducibilita'
- Fixture ridotta: `symbolic/fixtures/morphit_s00/` (CC BY-SA 2.0 / LGPL).
- DB completo: `p3c/data/morphit_048.sqlite` per integrazione.
