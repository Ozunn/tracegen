# Licenze Desktop Research Studio

## PySide6 / Qt
- PySide6 6.8.x sotto **LGPLv3** (opzione open source Qt).
- Installazione **solo** in `.venv_tracegen` (non globale).
- Distribuzione portable futura: preferire **onedir/standalone** (librerie sostituibili),
  non onefile, per agevolare obblighi di relinking LGPL.
- Allegare testo LGPL e offerta del corresponding source Qt/PySide6 in distribuzione.

## Tracegen
- Codice proprietario Alter-Eco / progetto Tracegen, separato dalle librerie Qt.

## Nota
Questo gate consegna avvio desktop via `Avvia_Tracegen.cmd` + venv.
`Tracegen.exe` / EXE_READY: non dichiarato senza build portable verificata.
