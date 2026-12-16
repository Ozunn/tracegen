# REVIEW — Prompt 032 REV.B (S00 consolidamento)

## Verdetto
R00 = **PARTIAL**. S00 = **CANDIDATE**. Nessun LOCK. Nessun S01.
Famiglia invariata: `S0_SUPERVISOR_V2S_ADJFP`.

## Fix eseguiti
1. **Percorso**: `verify_trace` non sostituisce mai simboli ricevuti; entry point NEG9 FAIL.
2. **Preflight**: `max_freq <= r_max` sulle pagine reali; caso a/b/c/d con r_max=1 FALLISCE.
3. **NEG**: crash = ERROR/BLOCKED; NEG4 uguaglianza insiemi; NEG8 senza dup pagine; NEG9 full verify.
4. **Linguistica**: meritano = violazione schema 2s (non «errore grammaticale»); morphosyntax vuoto = UNKNOWN.
5. **Morph**: unifier/morph_map **non corretti**; S00 usa morph_lock (aggiramento documentato).
6. **PDF**: simboli vettoriali; Unicode via font sistema; no page_id sulle pagine lettore; render PNG.
7. **Lab GUI**: lessici + d/r, verifica esperimento senza toccare CURRENT; annotazioni preservate.
8. **Evergreen**: CONTRATTO allineato; storico in archive_contracts.
9. **Riproducibilita'**: fixture Morph-it S00 + test 1296 + GUI evidence.

## Limiti residui
- Certificazione editoriale umana ancora UNKNOWN.
- Scala 100×60 non dimostrata.
- Estrazione testo nativa Qt sul PDF puo' essere incompleta; verita' Unicode = draw log + render.
- Lab non e' ancora GUI produttiva R04.
