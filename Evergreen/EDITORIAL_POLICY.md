# EDITORIAL POLICY — L’oracolo delle tracce
Versione 1.2 · 10 dicembre 2026 · documento Evergreen vincolante

Questa policy prevale sulle precedenti politiche di acquisizione in caso di incompatibilità.
Non crea una seconda verità: integra e aggiorna il contratto di prodotto e gli Evergreen.

## 0. Confini Tracegen (D01-F)
- Tracegen **non** traduce e **non** mantiene code di traduzione.
- Acquisire solo testi già disponibili in italiano, preferibilmente traduzioni umane documentate.
- Se un'opera approvata artisticamente non è reperibile in IT con diritti compatibili: escluderla, non inventare traduzioni.
- Approvazione artistica ≠ diritti ≠ approvazione editoriale delle edizioni acquisite ≠ G2 ≠ G3.
- Il generatore deve restare indipendente dalle fonti usate in sviluppo.

## 1. Identità dell’opera
L’oracolo delle tracce è un libro cartaceo di **introspezione**, **contemplazione**, **consapevolezza** e **crescita personale**.
Sensibilità: filosofica, poetica, esistenziale, **olistica** (visione integrata dell’esistenza; non pseudoscienza medica).

**Scala prodotto:** vedi Evergreen `PRODUCT_TARGET_BOOK_SCALE.md` — tascabile, obiettivo 100–200 pagine; densità e design da decidere; i micro-universi sono ricerca, non il prodotto.

**Più poetico che didattico. Più evocativo che prescrittivo. Più incline ad aprire interrogativi che a imporre risposte.**

Non è: manuale religioso; raccolta di insegnamenti morali; raccolta di citazioni; slogans motivazionali; proverbi popolari.

## 2. Riferimenti artistici consolidati (D01-D)
| Pilastro | Ruolo |
|---|---|
| **Tagore** (*Stray Birds*) | poetico, metaforico, esistenziale |
| **Gibran** (*Il Profeta*) | emotivo, umano, filosofico |
| **Laozi** (*Tao Te Ching*) | paradossale, contemplativo, cambiamento |

Completano (con selezione): buddhismo contemplativo (Dhammapada) e Zen (Mumonkan/Wumenguan, Xin Xin Ming) — consapevolezza, presenza, compassione, impermanenza, ascolto, distacco, intuizione, equilibrio, conoscenza di sé.

**APPROVED (edizioni IT attive D02):** Tagore *Uccelli migranti* Taglialatela 1918 (curato in `studio/data/sources/curated/`).  
**APPROVED (capitoli IT):** Laozi *La regola celeste* — Castellani **solo versi di capitolo** (intro OCR esclusa).  
**APPROVED (aforismi PD):** Leonardo da Vinci — Wikisource *Aforismi, novelle e profezie*.  
**AUTHOR_OWNED (tono libro):** `oracolo_riflessioni` — vita, rapporti, psiche, decisioni (non testo Gibran).  
**RIMOSSO dalla pipeline produttiva (decisione autore 2026-12-12):** SuttaCentral Bilara / Giovanni Zappa — non riacquisire.  
**QUARANTINE:** Xin Xin Ming — Heusos (diritti non chiusi).  
**GAP:** Gibran *Il Profeta* IT con diritti compatibili **non acquisito**; non inventare traduzioni; tono coperto da corpus Oracolo.  
**APPROVED (storico EN/ZH, non pipeline IT):** Tagore Stray Birds EN; Gibran Profeta EN; Laozi Legge EN; Xin Xin Ming EN.  
**APPROVED_WITH_EXCLUSIONS (storico):** Dhammapada; Mumonkan/Wumenguan.  
**REJECTED:** Epitteto (IT/EN); Pensieri di Leopardi; Sun Tzu erroneamente come Epitteto; Tatoeba proverbi; OCR Giusti; **Bilara in Libreria produttiva**.

## 3. Obiettivo letterario
Produrre in futuro **pensieri originali** tramite il sistema deterministico Tracegen.
Le fonti servono a studiare **concetti**, **strutture grammaticali** e **retoriche**, non a ristampare frasi esistenti.
La voce finale appartiene all’Oracolo, non alle fonti.

## 4. Ambienti e livelli di biblioteca
**A. Preparazione editoriale esterna** — originali, traduzioni, licenze, decisioni (non runtime del motore).  
**B. Tracegen_core** — solo italiano: import, normalizzazione, morfologia, futuro combinatorio.

Livelli:
1. **SOURCE_LIBRARY** — testi originali autentici (esterni al runtime).
2. **ITALIAN_CORPUS / ITALIAN_REFERENCE** — candidati IT ingeriti (non auto-approvati).
3. **GRAMMAR_LIBRARY** — strutture morfologiche/sintattiche (documentata; D02 successiva).
4. **CONCEPT_LIBRARY** — significati e retoriche astratte (documentata; non D03).

## 5. Distinzioni obbligatorie
| Livello | Significato |
|---|---|
| Autenticità documentale | Il testo corrisponde alla fonte |
| Ammissibilità giuridica | Uso legale per gli scopi dichiarati (fail-closed) |
| Pertinenza editoriale | Coerenza artistica (proposta) |
| Approvazione autoriale | Solo autore + supervisore GPT |
| Approvazione traduzione | Separata; inizia PENDING_TRANSLATION_REVIEW |

Approvazione artistica ≠ integrità documentale ≠ diritti ≠ G2 ≠ G3 ≠ approvazione traduzioni.

## 6. Diritti
Incertezza → **RIGHTS_UNKNOWN**, non ADMISSIBLE.
US PD Gutenberg ≠ automaticamente PD Italia/UE. Verificare opera, traduzione, edizione, trascrizione.
L’approvazione artistica non modifica i diritti di terzi.

## 7. Esclusione (invariata + consolidata)
Proverbi inflazionati; motivazionali; slogan; banalità; moralismo; discriminazioni; colpevolizzazione della sofferenza; isolamento; prescrizioni dannose; promesse di guarigione; pseudoscienza; dogmatismo; proselitismo; culto ricchezza/successo; stoicismo prescrittivo respinto dall’autore.

## 8. Neutralità confessionale e dignità umana
Fonte religiosa studiabile; formulazioni finali non impongono una fede.
Rispetto della dignità umana.

## 9. Decisioni tecniche preservate
Matrice; apertura casuale; bidirezionalità; rivisitazione; memoria occorrenze; grammatiche sovrapposte; ancore/punti; raggiungibilità inevitabile; CEGIS/SyGuS; Pareto; E01–E13; G0–G3. Non implementate in questo ciclo.

## 10. Ipotesi — EDITORIAL_SIMPLICITY_AND_EMERGENCE (probe K0.6 / 019)
Stato: **IPOTESI AUTORIALE IN PROVA SPERIMENTALE** (expansion probe; K1 ufficiale NON avviato). Non modifica il contratto matematico, la roadmap R00–R10, le dieci fonti U01, né il minimo di tre parole.

Osservazione: il valore dell'Oracolo può dipendere dall'esperienza della risposta che si compone progressivamente. Il pensiero finale non deve necessariamente essere complesso.

Direzioni di studio ammesse in futuro (non ora):
- pensieri originali; inviti contemplativi; esortazioni; affermazioni brevi;
- possibilità; risposte aperte; formulazioni introspettive.

La biblioteca letteraria esistente resta patrimonio di riferimento e ispirazione.
Riferimento solo per studio dell'esperienza d'uso (non testo da copiare):
https://www.hachettebookgroup.com/titles/carol-bolt/the-book-of-answers/9780316449915/
Vietato copiare testi dal *Book of Answers*.

Proposta per K1 (da valutare, non avviare ora): confrontare strategia **source-driven** e strategia **authorial-driven** (concetti originali progettati per il linguaggio combinatorio).
Tre parole restano minimo editoriale, non massimo.
