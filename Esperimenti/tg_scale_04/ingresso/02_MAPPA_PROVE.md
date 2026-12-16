# Mappa delle prove

Baseline: `bcc9b936198ec66c8ba3e633ec52dd7eedf0a23e`.
Commit di questa consegna: `7c6cb214c5985c6f03b9543b4abe9cb641ca369e`.

| Prova | Percorso | Funzione | Comando |
|---|---|---|---|
| Ingresso dei pack | `studio/services/pack_intake.py` | `load_pack`, `import_onto` | `.venv_tracegen\Scripts\python.exe -X utf8 -m unittest studio.tests.test_tg_scale_04` |
| Giornale | `studio/services/alias_lot_journal.py` | `import_rows`, `undo` | lo stesso test |
| Tagli | `studio/services/flex_split.py` | `exact_cuts` | lo stesso test, contro `Esperimenti/tg_scale_04/oracle/split_reference.py` |
| Registro | `studio/services/flex_pool.py` | `register` | `Esperimenti\tg_scale_04\run_d02.py` |
| Resa e PDF | `Esperimenti/tg_scale_04/run_d02.py` | `main` | `.venv_tracegen\Scripts\python.exe -X utf8 Esperimenti\tg_scale_04\run_d02.py` |
| Foto | `Esperimenti/tg_scale_04/evidence/libro_scale.png` | `grab_libro.py` | `.venv_tracegen\Scripts\python.exe -X utf8 Esperimenti\tg_scale_04\grab_libro.py` |

Il PDF ha impronta `9f0a505f00f065bacc7c5c3ea0674a716f4ea0d826d1f1edde667893f675a41a`.
I conteggi sono in `Esperimenti/tg_scale_04/evidence/`.
