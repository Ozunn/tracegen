# 05 — Cascata pipeline (il pezzo mancante)

## Principio

Se Spezza / Mix / Qualità / Libro **non** consumano lo stesso insieme  
`ammessa + profilo (porte chiuse) + unificazione`,  
le schede restano un museo.

## Sette stazioni (GUI attiva)

Vocabolario → Libreria → Alias → Spezza → Mix → Qualità → Libro  
(+ Impostazioni non produttiva).  
Spec: [`Evergreen/DESKTOP_RESEARCH_STUDIO_SPEC.md`](../../Evergreen/DESKTOP_RESEARCH_STUDIO_SPEC.md),  
[`Evergreen/CONTRATTO_PIPELINE_EDITORIALE.md`](../../Evergreen/CONTRATTO_PIPELINE_EDITORIALE.md),  
[`AGENTS.md`](../../AGENTS.md) §20b.

## Cosa deve “piovere” stazione per stazione

| Stazione | Input da a monte | Uso schede / rete | Output a valle |
|---|---|---|---|
| **Vocabolario** | Morph-it | Setaccio; profili su ammesse; elenco domande | Patrimonio ammesso + schede |
| **Libreria** | Frasi import | Screening; diritti; non bypassa setaccio forme | Sorgenti ammesse |
| **Alias** | Frasi + riscritture | Ogni token alias ∈ ammesse; profilo anche sugli alias | Alias eleggibili |
| **Spezza** | Alias / pool | Ruoli/simboli solo su forme profilate lock-pass **e** porte dure OK | Famiglie / pool Mix |
| **Mix** | Pool + cursori | Allocazione **solo** sotto archi SI; max_occ; diversità; feasibility | Snapshot pagine |
| **Qualità** | Stesso snapshot | Verifica prodotto; diagnostica FAIL/UNKNOWN; botta semantico-artistica | Annotazioni / PASS qualificati |
| **Libro** | Snapshot validato per consulto | Manifest fedele; PDF stesse parole | Libro / PDF A5 |

## Gap attuale (036)

Codice Mix rilevante (oggi **senza** import LMP):

- [`studio/services/mix_engine.py`](../../studio/services/mix_engine.py)
- [`studio/services/mix_allocator.py`](../../studio/services/mix_allocator.py)
- [`studio/services/mix_feasibility.py`](../../studio/services/mix_feasibility.py)
- [`studio/services/mix_diversity.py`](../../studio/services/mix_diversity.py)
- [`studio/services/mix_verify.py`](../../studio/services/mix_verify.py)
- [`studio/services/layout_verifier.py`](../../studio/services/layout_verifier.py)
- [`studio/services/guardian.py`](../../studio/services/guardian.py)

Lab da collegare (non riscrivere da zero):

- `lmp/unifier.py`, `lmp/profile_lmp.py`, `symbolic/morph_lock.py`, `symbolic/verify_trace.py`
- valence: `symbolic/valence_rules.py` (+ S02); T-PAS solo se licenza OK

## Regole di cascata (contratto interno di questo piano)

1. Solo forme **non blacklisted** nei pool produttivi.
2. Ogni candidata Mix ha scheda; porte dure chiuse o N/A; altrimenti fuori nucleo.
3. Match percorso = unificazione/letture, non solo etichetta VERB/ADV/….
4. Verifica indipendente sugli stessi vincoli (Guardian + layout_verifier + quality).
5. Alias: diritti/identità **e** compatibilità di percorso.
6. Snapshot immutabile condiviso Mix → Qualità → Libro.
7. Campionamento = audit, non prova integrale (contratto Qualità).

## Tipografia, layout, PDF (non dimenticare nella cascata)

La rete lessicale non basta se la pagina non regge fisicamente le forme.

- Misura reale token: Qt `QFontMetricsF` (motivi in `07`; URL in `10`).
- Verifica indipendente: [`layout_verifier.py`](../../studio/services/layout_verifier.py) — LAYOUT_VALID distinto da LINGUISTIC_RULES_VALID e PDF_VALID (lezione 036 REV.A).
- Export PDF A5 dalle **stesse** parole del manifest (niente clip/centratura che spezza grafie).
- Soft LMP `ergonomics.font_advance_mm` / ink bounds: utili in coda layout, **non** come porte di accordo.

Se densità Mix sale e il PDF fallisce, l’ostacolo è tipografico: diagnosticarlo separato da “pool troppo piccolo” o “porte UNKNOWN”.

## Fill sensato del libro

Ordine logico:

1. Dominio ammesse abbastanza ricco **e** connesso (grado uscite ≥ b richiesto).
2. Mix rispetta densità, max_occ, unicità pagina, K-continuazioni.
3. Se densità alta fallisce: diagnosticare **quale** vincolo (pool, porte, layout, diritti) — non abbassare target in silenzio.
4. Feasibility astratta ≠ fattibilità linguistica (lezione 036 REV.A).

## In parole semplici

Ogni stazione deve usare le stesse regole sulle stesse parole ammesse. Se Mix non “vede” le schede, riempire il libro è un tiro a indovinare. La cascata è il cavo che collega la testa al libro.
