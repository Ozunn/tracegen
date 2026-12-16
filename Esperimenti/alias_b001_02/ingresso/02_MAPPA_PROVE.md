# Mappa prove

| Criterio | Esito | Prova | Come rifarla | Limite |
| --- | --- | --- | --- | --- |
| 12 prove sul contratto | PASS | `replay/test_contract.py` | Dalla cartella estratta che contiene `patch/` e `data/`, `python -X utf8 replay/test_contract.py` | Non giudica il senso |
| 10 prove sulla forma | PASS | `replay/test_argument_shape.py` | `python -X utf8 replay/test_argument_shape.py` | Lessico minimo interno al test |
| Macchina 10 / 0 / 10 | CONFERMATO | `evidence/AUDIT_SBLOCCO.md` sezione 2 | Rilettura di `judgments` sul pilota, sola lettura | Non è ammissione |
| Contratto annotato 20 | CONFERMATO | stesso audit | Non convertirlo in via libera | Annotazione, non macchina |
| Proposta GPT 16 e 4 su D | CONFERMATO | stesso audit | Etichetta già scritta, non rifatta dall'audit | Non è la firma dell'autore |
| Autore assente, ammesse 0 | CONFERMATO | stesso audit | `human_approved` falso, `production_allowed` falso | Decisioni non inventate |
| B 1-1-2 e B 2-1-2 indecise | CONFERMATO, non un successo | audit sezione 3 | Motivo `scheda_o_reggenza` | «Cura» è nome e verbo |
| «dipende la volontà» indecisa | CONFERMATO, non un successo | audit sezione 3 | Era un rifiuto | Non è una promozione |
| PDF 100 pagine, impronta d7b80186… | CONFERMATO | `evidence/Oracolo_B001_01_DIAGNOSTICO.pdf` e `evidence/snapshot_diagnostico.json` | Hash dei byte e conteggio pagine | Diagnostico, 19 porte vuote |
| Impronta vecchia 54fd5e8e | NON è la prova di oggi | `evidence/pdf_audit.json` | Non usarla | Foglio del plico |
| 42 assenti dal vivo | CONFERMATO | `evidence/reserve_42.json`, audit sezione 5 | Confronto id e testi, sola lettura | Giornale di undo unico |
| Progetto vivo invariato | CONFERMATO | audit: `d1442a02…` | Non ricalcolare i token sul vivo | Undo vivo non eseguito |
| Quattro letture in Qualità, tema scuro | VISTO | `evidence/qualita_quattro_letture.png` | La riga «Resoconto precedente» non è questo pilota | Una foto non è tutto il flusso |
| Libro diagnostico | VISTO | `evidence/libro_anteprima.png` | Fascia «non versione ufficiale» | Non è CURRENT |
| File sotto 400 righe | CONFERMATO | audit sezione 7 | Conteggio righe | I più alti: 359 e 356 |
| Guida di ogni finestra | PRESENTE | `evidence/COME_FUNZIONA_OGGI.md` e `.pdf`, foto in `evidence/schede_gui/` | Anche su https://github.com/Ozunn/tracegen | Descrive il programma, non chiude il libro |

Sorgenti nello ZIP, con il percorso del programma: `sources/studio/services/` e `sources/studio/qml/stations/QualityPage.qml` e `sources/studio/tests/test_b001_02_integrate.py`.

Il diff completo contro il commit precedente è nel deposito Git, commit `33dc69a`. Questo ZIP non allega l'intero albero: allega i file che tengono i varchi di questa fase. Per il resto: `git clone https://github.com/Ozunn/tracegen.git` e `git checkout 33dc69a`.

Non allegati, e perché: `studio/data/project.json` (database vivo, circa 55 MB, impronta citata dall'audit), ambiente `.venv_tracegen`, zip precedenti, dizionari pesanti, archivio T-PAS completo, `morphit_048.sqlite`.
