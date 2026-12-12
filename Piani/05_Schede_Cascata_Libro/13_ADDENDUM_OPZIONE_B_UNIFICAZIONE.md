# 13 — Addendum: Opzione B (unificazione / rete Spezza–Mix)

**Data:** 2026-12-12  
**Stato:** RICERCA CONCLUSA — proposta architetturale; **non** LOCK; **non** implementazione completa.  
**Checklist:** citato in [`11_CHECKLIST_AVANZAMENTO.md`](11_CHECKLIST_AVANZAMENTO.md).  
**Studi:** esplorazione codice locale + ricerca web (GF, DELPH-IN/ACE, OpenCCG, LTAG, T-PAS, RosaeNLG).

## Domanda

Come far sì che Spezza/Mix **consumino** le schede LMP con un motore di unificazione “serio”
(opzione B), invece di lasciare le schede come museo?

## TEOREMA

Per Tracegen (percorso simbolico corto, Windows portable, no LLM runtime, densità
≥100×~300) **non** serve un realizzatore HPSG/LTAG wide-coverage come motore libro.
Serve: **automa di percorso** + **unificatore a tratti (HPSG-lite)** + **porte di valenza**
(T-PAS-like) che filtrano le forme ammissibili. UNKNOWN ≠ PASS produttivo.

## EVIDENZA — codice Tracegen

- Mix/Spezza già usano: blacklist, `morph_lock`, famiglie A/B, `verify_trace` / valenza.
- Schede/porte LMP (Vocabolario) **non** entrano ancora nel pool Mix.
- `lmp/unifier.py` (lab) = prototipo multi-lettura (UPOS/mood); non cablato in Studio.
- Cascata documentata in [`05_Cascata_pipeline.md`](05_Cascata_pipeline.md).

## EVIDENZA — stato dell’arte

| Sistema | Windows | IT | Ruolo per Tracegen |
|---|---|---|---|
| GF + RGL italiano | Sì | Sì | Frammenti certificati (opzionale) |
| ACE + ERG (DELPH-IN) | No ufficiale | EN | Solo lab esterno; non runtime prodotto |
| OpenCCG | Sì (Java) | Quasi zero IT | Scartare come motore |
| LTAG / GenI | Fragile | Storico | Ispirazione, non dipendenza |
| RosaeNLG | Sì | Morfo | Deprecato; non architettura percorso |

Fonti: grammaticalframework.org; sweaglesw.org/linguistics/ace; tpas.fbk.eu;
ACL Anthology (Kay chart gen; Carroll&Oepen; T-PAS LREC; SemLink).

## PROPOSTA — B realistica a strati (scelta oggettiva)

```
0 Blacklist (già)
1 Lucchetto Morph → Spezza/Mix (già parziale; estendere)
2 Unificatore Studio: solo OBSERVED / VALIDATED_SOURCE; UNKNOWN non inventa
3 Valenza come obblighi di stato (T-PAS / proxy UD)
4 GF PGF solo per costruzioni certificate (opzionale)
5 Gate editoriale umano / regole Qualità (fase 5) — mai LLM runtime
```

Ordine di cablaggio concreto:
1. Attaccare scheda LMP ai token Spezza  
2. Filtrare pool Mix sulle porte dure note  
3. Promuovere unifier lab → modulo Studio  
4. Tenere `verify_trace` come verifica indipendente  

## LIMITE

- Nessun sistema open offre oggi IT + Windows + deep realization wide-coverage a densità libro.
- T-PAS non copre tutti i verbi → molte porte valenza restano UNKNOWN.
- Priorità **aggiornata 2026-12-12**: prima ridurre UNKNOWN **riempibili** nelle schede
  (anagrafe, Morph, UniMorph, T-PAS, N/A onesto); poi riprendere cablaggio fase 4.

## In parole semplici

La “grammatica magica completa” non esiste pronta. La strada seria è collegare le schede
a Spezza/Mix a strati, con regole chiare. Prima però le schede devono mostrare meno
«non so» inutili: dove sappiamo, scriviamo; dove non si applica, lo diciamo; dove manca
la fonte, resta UNKNOWN senza inventare.
