# 01 — Diagnosi e obiettivi

## Problema riconosciuto (cause certe)

1. **LMP e schede profilo** esistono come contratto e laboratorio R00 (`Evergreen/LMP/`, `Esperimenti/.../lmp/`), ma **non alimentano** la cascata Editorial Studio usata in Mandato 036.
2. **Mix 036** usa soprattutto ruolo grezzo (VERB/ADV/ADJ/NOUN) + `morph_lock` + verifica spesso a campione — **non** la rete da schede/unificazione LMP.
3. **Vocabolario** è Morph-it + blacklist (whitelist attiva di fatto ignorata in `vocab_service.py`); manca un setaccio editoriale intenzionale “per questo libro”.
4. **UNKNOWN** sulle schede (~167k vs ~8k OBSERVED nel report) non sono “risolvibili inventando”; vanno chiusi con fonti, N/A o esclusione dal nucleo operativo.
5. **Fill libro** (densità / pagine) senza rete di continuazioni produce colli di bottiglia lessicali e rischi di vicoli ciechi sul percorso lettore.

## Obiettivo del piano (prodotto)

Costruire le condizioni perché:

- le **parole ammesse** siano oggetti con proprietà funzionali;
- da quelle proprietà emerga una **rete di possibilità** (archi SI/NO su stati aperti);
- **Mix** possa muovere i cursori solo dentro quella rete;
- **Qualità** dia la botta finale semantico-editoriale (non certificare tutto in scheda);
- il libro si riempia in modo **sensato e verificabile**, non gonfiato.

Target prodotto attivo (chiarimento 11/12/2026): ≥100 pagine × **~300** forme distinte/pagina  
→ [`Evergreen/PRODUCT_TARGET_BOOK_SCALE.md`](../../Evergreen/PRODUCT_TARGET_BOOK_SCALE.md) v1.1  
→ [`Evergreen/CHIARIMENTO_DENSITA_E_METODO_20261211.md`](../../Evergreen/CHIARIMENTO_DENSITA_E_METODO_20261211.md)  
→ (~60 = stima prudente GPT storica / prove intermedie, non tetto)  
→ non abbassare di nascosto; se impossibile, mostrare massimo dimostrato e ostacoli.

## Verdetti della chiacchierata (da non dimenticare)

| Tesi | Verdetto |
|---|---|
| Schede sacre | Sì |
| LMP su tutte le ammesse (alias inclusi) | Sì |
| Solo “oltre alias” | No (troppo ristretto) |
| Setaccio prima delle schede | Sì (priorità) |
| Due tab Vocabolario (lista + profili) | Sì |
| Cascata obbligatoria | Sì (altrimenti museo) |
| Poi più sorgenti se incoraggia | Sì |
| Tutte le 173 = porte SI/NO | No: solo nucleo geometrico |
| SI/NO su coppia di stringhe | No: SI/NO su (stato, lettura) |
| Inventare UNKNOWN | Vietato |
| Testa schede / coda Qualità | Sì |

## Contesto 036 / REV.A (non cancellare)

- Mandato: [`Evergreen/MANDATO_036_PIPELINE_A5.md`](../../Evergreen/MANDATO_036_PIPELINE_A5.md)
- Addendum STOP-B: [`Evergreen/MANDATO_036_REVA_ADDENDUM.md`](../../Evergreen/MANDATO_036_REVA_ADDENDUM.md)
- Nessun LOCK, nessuna certificazione, nessuna promozione CURRENT, S03 chiusa.
- 104×2 = INVALID_DIAGNOSTIC; astratto 100×60 FEASIBLE; linguistico su pool lock ancora limitato.

## Cosa “sistemare” (perimetro)

| Area | Fuori / incompleto oggi | Destino |
|---|---|---|
| Setaccio editoriale | Classifiche strutturali sì; ammesse sensate incomplete | Fase 1 |
| Schede LMP in GUI | Lab sì; `studio/` no | Fase 2 UI + dati |
| Unificatore / rete | Prototipo `lmp/unifier.py` sottile | Fase 2–3 motore |
| Cascata Mix | Non consuma profili LMP | Fase 3 |
| Qualità semantica | Viste sì; botta finale non legata a schede | Fase 3–4 |
| Sorgenti extra | Quasi tutte STUDIED | Solo dopo prova incoraggiante |
| Matrice / preflight / CP-SAT | Lab / SPEC | Dopo nucleo porte chiuso |

## Livelli da non confondere

- **Matematica** (D, b, F, densità, max_occ)
- **Linguistica** (accordi, valenza, letture)
- **Editoriale** (policy, alias, diritti, qualità artistica)
- **Prodotto** (GUI 7 stazioni, PDF A5, libro unico)

Riferimento: [`AGENTS.md`](../../AGENTS.md) §§ 19–20n, 23–24.

## In parole semplici

Abbiamo una fabbrica del libro (GUI) e un laboratorio di schede/matematica che non si parlano abbastanza. Questo piano serve a ricollegarli nell’ordine giusto, senza inventare proprietà e senza certificare il libro troppo presto.
