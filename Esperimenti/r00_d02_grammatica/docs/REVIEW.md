# REVIEW D02-C — parole semplici

**Esito: PARTIAL. Non auto-approvato. STOP.**

1. Roadmap: R00 PARTIAL, D02 PARTIAL (ciclo C), D03/D04/R01 no.
2. Difetti D02-B: molti corretti in codice (articoli, input, valenze, GF reale, mutazioni, fixture); letterario unità intere ancora 0/35.
3. Laboratorio riproducibile da ZIP in profilo REVIEW_FIXTURE (con NLTK dichiarato).
4. Articoli: regole allomorfia su parola successiva (il/lo/l', i/gli, …).
5. Input: residui non autorizzati → rifiuto; niente FULL_SEQUENCE silenzioso.
6. Valenze: più frame per lemma in `frames.jsonl`.
7. Articulate: decomposizione + parsing sul sottoinsieme dichiarato (es. nel+silenzio).
8. Nuove costruzioni: C1–C5 (negazione, copula, PP, modalità, coordinazione).
9. Composizione: 6/7 SUPPORTED nella matrice sperimentale.
10. GF reali: 312 superfici distinte.
11. Verifica indipendente sample: 77/80 G1 sul batch GF; regressioni 9+8 fp0.
12. Mutazioni sistematiche: 16.
13. FP=0 FN=0 sul set regressioni C.
14. UNKNOWN/TIMEOUT regressioni: 0; letterario spesso OOD/REJECTED.
15. Pensieri autentici interi: 0/35; estratto *Il cielo dura.* sì.
16. Ostacoli: lessico mancante, ortografia/punteggiatura letteraria, costruzioni fuori CNL.
17. Sì, più ricche (negazione, copula, PP, modalità, contrasto).
18. Frame, Neg, PP, Conj utili alla futura matrice.
19. Aperti: unità letterarie, C6–C8 generali, accordo GF↔NLTK su tutte le famiglie, T-PAS.
20. Pronti tecnicamente a *preparare* D03? Interfacce frame sì; **non autorizzati** ad avviare D03.
