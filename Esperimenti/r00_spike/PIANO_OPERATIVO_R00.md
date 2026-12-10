# Piano operativo proposto per completare R00

Stato: bozza in attesa di GO supervisione + autore. Nessuna implementazione produttiva prima del GO.

## Obiettivo di chiusura R00

Congelare il contratto di dominio (G0), le definizioni G1–G3, il profilo lessicale (SLOTTED vs FULL), K(s,d), il segnale cartaceo di stop, e i criteri di accettazione misurabili — con prove riproducibili e decisioni dell'autore registrate.

## Sottogate rimanenti (dopo questa ricerca preliminare)

1. **GO sul piano** (questa consegna) — supervisione GPT + autore.
2. **Formalizzazione congelata** del contratto in Evergreen (non solo proposta spike).
3. **Fixture canoniche F0** firmate (3x2 manuale + negativi) con doppio verificatore.
4. **Decisione segnale cartaceo** (passi / parita / segno tipografico / altro).
5. **Must review finale R00** dopo implementazione documentale/test minimi approvati.
6. **Supervisione GO R00** prima di R01.

## Criteri di accettazione misurabili

- [ ] Manifest SHA256 seed integro; baseline_001 immutata e riproducibile.
- [ ] Teorema operativo no-dead-end sul profilo scelto: per ogni (s,d) esiste k in K.
- [ ] Reverse strutturale: zero mancanze sul profilo scelto.
- [ ] Conteggio enum == formula == DFA (su fixture).
- [ ] Z3 UNSAT sui casi dead-end lineari noti; SAT sul circolare ammesso.
- [ ] Almeno 5 controesempi negativi riconosciuti da accettore indipendente.
- [ ] Anti-tautologia: verificatore distinto dal generatore con reject non vuoto.
- [ ] Documento decisioni autore: circolare/lineare, K, SLOTTED/FULL, segnale stop, G3 soft/hard.
- [ ] Requisiti portable GUI elencati (stack non scelto finche R03).
- [ ] Nessun LLM/ML come giudice; nessun corpus R01 acquisito.

## Lavoro ammesso dopo GO (ancora in R00)

- Consolidare `domain`/`grammar` di spike in moduli di specifica (non motore produzione).
- Ampliare fixture originali piccole; property test Hypothesis stabili.
- Redigere contratto Evergreen e changelog decisioni.
- Non avviare ingestione biblioteca; non GUI; non ottimizzatore.

## Fuori perimetro R00

R01 corpus, R02 GF/SimpleNLG produttivi, R03 shell GUI, R04–R10.
