# Resoconto in parole semplici — D02

1. **Dove siamo?** R00-D02 (grammatica). R00 resta PARTIAL. D03 e R01 non partono.

2. **Problemi D01 risolti?** Tagore pulito (sottoinsieme verificato); ID Bilara conservati; Laozi 44 invalidati e sostituiti da campioni capitolo; Heusos resta quarantena; PENDING non produttivo; regressioni lingua; Morph-it riproducibile.

3. **Fonti italiane?** Tagore Taglialatela (APPROVED), Zappa Bilara (APPROVED_WITH_EXCLUSIONS), Castellani campioni (APPROVED_WITH_EXCLUSIONS). Fixture originali separate.

4. **GF RGL funziona?** Si: compila PGF, genera *il tempo cura le ferite*, analizza alberi con `mkCl`/`mkNP`/`mkVP` (non piu stringhe concatenate).

5. **Cosa riconosce di nuovo?** Dichiarative transitive/intransitive nel lessico controllato; rifiuta *il ogni…*, *la un*, accordi sbagliati.

6. **Parole articolate?** `nell'acqua` resta una scelta stampata; dentro: in+la+acqua. Se manca pezzo → PARTIAL / UNKNOWN.

7. **Multifunzione?** `cura` nome o verbo: si tengono entrambe le letture; il contesto decide nel dominio supportato.

8. **Strutture che funzionano?** NP-V-NP, NP-V, Det-N, Adj-CN base, generazione controllata.

9. **Escluse?** Relative/complete subordinate GF, clitici sistematici, negazione GF completa, tutta l'italiano.

10. **Genera frasi?** Si, piccole varianti grammaticali (*la memoria custodisce ricordi*). Non sono aforismi certificati.

11. **G1 vede errori vecchi?** Si, 0 falsi positivi sulle regressioni e sull'held-out.

12. **Nuovi errori?** Limite RGL *apriscono*≠*aprono*; frammenti articolati non devono diventare PASS; francese corto non deve mascherare *la un*.

13. **Quanto del corpus autentico?** Morfologia ~94% media; parsing GF completo solo sul lessico controllato, non su tutto Tagore/Zappa.

14. **Benchmark?** 30 frasi DEV/VAL/HELD_OUT + coppie minime; held-out congelato; non e' prova universale.

15. **Grammatiche sovrapposte future?** Si come direzione: alberi/feature/ambiguita sono il pezzo linguistico necessario.

16. **Salvagente multidimensionale?** Preparati campi (occorrenze, feature, costruzioni, OPEN/CLOSED/DEAD/UNKNOWN); tensore non ancora costruito.

17. **D03?** Semantica simbolica/concetti; allargare costruzioni senza fingere completezza.

18. **Vicini al generatore vero?** Un passo avanti sulla *grammatica*; lontano dal libro completo e dalla sintesi combinatoria D04–D05.
