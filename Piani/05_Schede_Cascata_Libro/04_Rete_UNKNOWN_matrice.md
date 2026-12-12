# 04 — Rete geometrica, UNKNOWN, matrice

## Idea centrale (concordata)

Se le schede sono fatte bene, **la rete emerge**.  
Mix può muovere i cursori: matcherà sempre **dentro** gli archi ammessi.

Esempio autore: **cane** con **quel** sì, con **tre** no, con **Troverai** sì —  
non come “amicizia tra stringhe”, ma come:

| Stato aperto | Parola successiva | Esito |
|---|---|---|
| DET masc.sg + serve NOUN | cane (NOUN m.sg) | SI |
| NUM + serve NOUN.pl | cane (m.sg) | NO |
| VERB Imp + serve oggetto | cane (NOUN) | SI (se chiude l’obbligo) |

Formalismo: transizione `(stato, w)` considera **tutte** le letture R(w); conflitto elimina **solo** quella lettura.  
Riferimento: LMP_SPEC §4; lab [`lmp/unifier.py`](../../Esperimenti/r00_u01_k0_lo/lmp/unifier.py) (prototipo: oggi sottile — UPOS/mood; va allargato alle porte, non sostituito alla leggera).

## Parole = oggetti matematici

Tupla tipizzata, non vettore medio:

`(forma, letture[], tratti tipizzati, stati fatto, provenance, validation_status)`

Stati fatto (SPEC): OBSERVED · DERIVED · INFERRED · UNKNOWN · CONFLICT · NOT_APPLICABLE  
(+ validation_status, commercial_use_status).

Contratto: [`Evergreen/INTEGRAL_PROFILING_CONTRACT.md`](../../Evergreen/INTEGRAL_PROFILING_CONTRACT.md)  
— UNKNOWN ≠ validato; non inventare; incompleta ≠ VALIDATED.

## Come risolvere gli UNKNOWN (senza inventare)

1. **Classificare campi**: duro (match) / semi-duro / soft.
2. **Import da fonti** con evidence_id e licenza (G2).
3. **DERIVED** solo con mapping documentato (es. tag Morph → UniMorph).
4. **NOT_APPLICABLE + motivo** quando il campo non riguarda la lettura (chiude buchi “finti”).
5. **UNKNOWN duro** → quella lettura **fuori** dal nucleo stampabile finché non chiusa.
6. Soft UNKNOWN → non blocca la rete; può limitare ranking.

Report attuale: ~8074 OBSERVED, ~166829 UNKNOWN, 0 NOT_APPLICABLE — segno che manca ancora la classificazione N/A e il nucleo porte.

## Libro = matrice (sparsa)

Non griglia 173×N tutta piena.

- Righe ≈ **letture** (o formulazioni)
- Colonne ≈ **contesti aperti / tratti / transizioni**
- Cella ≈ riferimenti a letture + vincoli; UNKNOWN non autorizza arco
- Relazioni inverse; DFA solo se equivalenza dimostrata
- Preflight / bound: LMP_SPEC §6–7; [`Evergreen/MATHEMATICAL_PREFLIGHT.md`](../../Evergreen/MATHEMATICAL_PREFLIGHT.md); [`lmp/capacity_lmp.py`](../../Esperimenti/r00_u01_k0_lo/lmp/capacity_lmp.py)

Esempio storico bound 100×60 r=25 K=1: D≥240, b≥4, F≥3840.  
Esempio target prodotto 100×300 r=25 K=1: D≥1200, b≥4 (stesso schema); r=1 → D≥30000 — **necessario non sufficiente**.

## Concatenabilità lettore (percorso simbolico)

Ogni prefisso aperto raggiungibile deve avere continuazione ammissibile sulle pagine (K), senza aggiungere/riordinare/correggere.  
Contratti:

- [`Evergreen/SYMBOLIC_PATH_CONTRACT.md`](../../Evergreen/SYMBOLIC_PATH_CONTRACT.md)
- [`Evergreen/FACTORIZABLE_FAMILY_SPEC.md`](../../Evergreen/FACTORIZABLE_FAMILY_SPEC.md)
- [`Evergreen/PAGE_DIVERSITY_CONTRACT.md`](../../Evergreen/PAGE_DIVERSITY_CONTRACT.md)
- Verify lab: [`symbolic/verify_trace.py`](../../Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py), [`morph_lock.py`](../../Esperimenti/r00_u01_k0_lo/symbolic/morph_lock.py)

Espandere lessico = migliorare il **grafo di continuazioni**, non solo N forme lock-pass isolate.

## Sintesi CP-SAT (dopo, non prima)

Quando nucleo + catalogo sentieri esistono: discovery unificato (y_t, u_w, x_pw, …) — LMP_SPEC §8;  
[`lexmath/discovery_cpsat.py`](../../Esperimenti/r00_u01_k0_lo/lexmath/discovery_cpsat.py).  
Verificatore **indipendente** sul libro stampato, non sui booleani del solver.

## In parole semplici

Ogni parola ha risposte oneste. Da quelle risposte nascono strade sì/no. Il libro è una scelta di strade che non si chiudono a vicolo cieco. Se non sappiamo una risposta obbligatoria, quella parola non entra ancora nel motore — non inventiamo.
