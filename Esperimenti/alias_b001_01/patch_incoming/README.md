# Tracegen B001.01 — patch mirata GPT
15 dicembre 2026. Non è una pubblicazione, non è un via libera produttivo.

Baseline ufficiale: MustReview_ALIAS_B001_01_20261215_185042.zip,
SHA256 5e1cbca1e0a12ebc6cdee88d2ecbda5a308d3843734f6b8f7785f2daad098e85.
Sorgente base alias_b001_staging.py SHA256 7fb5a52d26475ccf2d574a3ac18cdb140367af52418f83fc7e2c5ecb09a9abf6.

## Esecuzione autonoma (dalla cartella estratta)
```
python -X utf8 replay/test_patch.py
python -X utf8 replay/test_metro_safety.py
```
13 + 2 test unittest eseguiti da GPT. Il primo usa il modulo reale dello staging e uno store in memoria; il secondo usa il metro originale con letture morfologiche sintetiche. Non sono test Windows, del database, né della GUI viva. `replay/baseline/` contiene i tre sorgenti originali esclusivamente per riprodurre i controesempi: NON installarli. Nessun dato NC o modello aggiunto.

## Cosa copiare
- `studio/services/alias_staging_guard.py` e `metro_safety.py`: nuovi moduli puri.
- `staging.patch`: diff mirato sul sorgente attivo di B001.01. In alternativa il file intero già modificato `studio/services/alias_b001_staging.py`, solo se baseline coincide (normalizzare LF per il confronto, non alterare byte dei JSONL). Se diverge, integrare semanticamente il diff, non sovrascrivere.
- `Esperimenti/alias_b001_01/incoming/source_index.json`: indice congelato dei 928 record originali. È verificato per hash di byte, non trascrivere/risalvare. Gli altri due JSONL nella stessa cartella sono solo replay esatto: verificare hash, non sostituire i record già importati.

Il guard aggiunge un veto, NON sostituisce le regole preesistenti di eleggibilità. Serve collegarlo a `identity_pool.py` e ai suoi chiamanti. Quel file attuale e il vero store NON erano nel Must Review. Non dichiarare la patch integrata finché il gate reale non è testato. Questo indice riguarda esclusivamente B001; per altri lotti servirà una registrazione di manifest per lotto, senza importare lo schema fisso 928 come regola generale.

Leggere `MANDATO_CURSOR.md`. Tutti i 122 restano candidati, nessun cambio di testo, nessuna approvazione, nessun LLM runtime. L'indice controlla coerenza di provenienza con la fonte congelata, non certifica i diritti. Non alterare gli stati correnti di materiale estraneo al lotto.
