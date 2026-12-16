# Schema minimo dello store

Il progetto vivo non è in questo ZIP. È un file grande, `studio/data/project.json`.

Per una prova fuori dal vivo, `project_store.data_dir` legge la variabile `TRACEGEN_DATA_DIR` solo se nessuno ha già spostato la cartella. Il test interno usa invece `temporary_data_dir`, che rimette la cartella com'era.

Un progetto minimo ha: `phrases` (lista), `aliases` (dizionario per id di frase), `tokens` (lista), `pipeline` (P1–P6).

La frase dei 122 porta `staging_lot` = `alias_b001_01`, `status` = `candidato`, `preview_state` = `candidato`, `productive` = falso, `human_approved` = falso. Testo e id non sono stati riscritti.

Il pool si costruisce in `split_service.rebuild_tokens`. Per ogni frase chiama `staging_pool_reason(scheda, frase)` prima di ogni altro sì. Se il motivo non è vuoto, non nasce nessun token.
