# Mappa delle prove

Baseline: `84d27335f63e605d12f5f387d2e44d08990425ac`.
Il commit di questa consegna è quello che contiene questi file. Lo SHA completo è nel README del Must Review.

| Prova | Percorso | Funzione | Comando |
|---|---|---|---|
| Calcolo della riga | `studio/services/page_fit.py` | `text_fit`, `choice_fit` | `.venv_tracegen\Scripts\python.exe -X utf8 -m unittest studio.tests.test_page_fit` |
| Fixture e libro | `Esperimenti/tg_scale_03/run_d01.py` | `main` | `.venv_tracegen\Scripts\python.exe -X utf8 Esperimenti\tg_scale_03\run_d01.py` |
| Renderer ufficiale | `Storico_fuori_repo/mandato_definitivo_24_porte/tools/render_book.py` | `pack_lines` | chiamato da `run_d01.py` |
| Renderer del libro | `Esperimenti/alias_b001_01/prova_positiva/replay/render_diagnostic.py` | stesso calcolo | chiamato da `studio/services/scale_diagnostic.py` `render` |
| Collegamento Libro | `studio/services/scale_diagnostic.py` | `publish`, `export_active` | dopo il job, la stazione Libro legge `Esperimenti/active_diagnostic.json` |
| Controllo del PDF | `Esperimenti/tg_scale_03/evidence/geometria.json` | audit | prodotto da `run_d01.py` |
| Foto della stazione | `Esperimenti/tg_scale_03/evidence/libro_scale.png` | `grab_libro.py` | `.venv_tracegen\Scripts\python.exe -X utf8 Esperimenti\tg_scale_03\grab_libro.py` |

Le fixture 20, 50, 80 e 100 sono in `Esperimenti/tg_scale_03/fixture/`.
La stampa del dominio vero 50×50×44 ripetuta sulle 24 porte, solo per obbligo del renderer ufficiale che non accetta porte vuote, è in `Esperimenti/tg_scale_03/prova_geometrica_50/`. Non è il libro: le porte del libro non ripetono gli stessi pezzi.
Il libro è `Esperimenti/tg_scale_03/job/Oracolo_TG_SCALE_03_DIAGNOSTICO.pdf`, hash `40337592c1db580532971abd0371c6dac78c4d41d631af8c0fc3c1e97000763d`.
