# DESKTOP EDITORIAL STUDIO SPEC — Tracegen (supersede 023)

Versione 2.0 · 11/12/2026 · Mandato 035 REV.A

## Ruolo
Applicazione **desktop Windows locale** = **Editorial Studio** (pipeline P1–P6).
**Non** e' la GUI produttiva R04 commerciale.
La specifica a 10 sezioni Research Studio (023) e' **SUPERSEDED**.

## Tecnologia
- Python 3.11 + **PySide6** + **Qt Quick / QML**
- Entry: `app/main.py` → `studio/main.py` (Avvia_Tracegen.vbs)
- Vecchia GUI Widgets: **non accessibile** (codice storico in repo/Git, non dal launcher)

## UX — sei stazioni
1 Libreria · 2 Alias · 3 Spezza · 4 Mix · 5 Qualita' · 6 Libro  
Tema: graphite scuro, accenti salvia, testo avorio, carta chiara nel libro.

## Motore
Servizi Python in `studio/services/` + riuso `symbolic/*` (verify, famiglie, Morph-it).
CURRENT protetto; promozione non automatica.
Nessun LLM runtime.

## Riferimento canonico
`Evergreen/MANDATO_035_PIPELINE_GUI.md` (= REV.A)  
`Piani/03_Tecnica/16_PIPELINE_GUI.md`
