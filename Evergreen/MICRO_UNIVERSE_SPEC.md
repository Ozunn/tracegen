# MICRO_UNIVERSE_SPEC — U01

Laboratorio: `Esperimenti/r00_u01_microuniverso`.

## Dominio
- V: vocabolario finito CANDIDATE (`data/VOCABULARY_U01.jsonl`)
- G: grammatica chiusa enumerabile (`grammar/g1_u01.py`)
- M: semantica tipizzata G2 (`semantics/g2_engine.py`)
- E: policy formale G3 minima (incompletezza, degeneri, tautologie modello)
- L: linguaggio finito enumerato dalle regole (non whitelist delle 10 frasi)

## Profili
- P0 controllo guidato (non libro finale)
- P1 anello direzionale
- P2 adiacenza bidirezionale
- P3 apertura libera (obiettivo autoriale)

## Esito U01.1
- 10 fonti documentate; 10 astrazioni compositive; 10 riformulazioni G1-PASS
- Accordo copula/genere corretto nei test U01
- Controllo GPT: 336 sequenze len3; 10 accettate
- P0: M4 dimostrata sul candidato `il cielo dura`
- P1/P3: M4 fallisce (controesempi: avvio da verbo/nome fuori ordine SVO)
- LOCK: non proposto
