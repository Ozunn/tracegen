# D02-B — risposte in parole semplici

1. Roadmap: R00-D02-B (consolidamento grammatica). R00 PARTIAL.
2. G1 precedente: blacklist di frasi note + PASS se c’era un verbo.
3. Blacklist: eliminate dal motore.
4. Errori: albero Feature Grammar su tutta la frase + unificazione NUM/PER/GEN/VAL.
5. GF: sì, *aprono* con paradigma BeschIta `aprire_102`.
6. NLTK Feature Grammar: sì, utile come motore di unificazione indipendente.
7. Architettura: Morph-it + FG (verifica) + GF RGL (generazione/parsing RGL).
8. Intera frase: sì; token finali orfani → FAIL.
9. Concordanza: feature condivise soggetto-verbo e Det-N.
10. Multifunzione: tutte le letture Morph-it; restano quelle unificabili.
11. Articulate: preposizioni articolate, elisioni, inf+clitico verificato.
12. Costruzioni VERIFIED_IN_DOMAIN: 3 (S, VP-V2, NP-Det-N) + GF TESTED.
13. Generate: 960.
14. Mutazioni: 12/12.
15. Falsi positivi (regressioni/storico): 0.
16. Falsi negativi su set storici PASS: 0.
17. Corpus letterario: 35 OOD; TIMEOUT: 0 nei test principali.
18. Copertura: alta nel dominio artificiale; bassa sul letterario autentico.
19. Pensieri autentici riconosciuti sintatticamente: 0/35 (Level A).
20. Restano: Level B/C, lessico/valenze, subordinate.
21. Matrice: sì, alberi/feature/alternative pronti come input futuri.
22. D03: non ancora (serve supervisione; semantica non avviata).
