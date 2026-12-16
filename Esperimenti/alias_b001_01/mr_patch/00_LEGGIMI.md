# Must Review — patch B001.01

15 dicembre 2026. Stato: PARZIALE. Non è il libro. Nessun LOCK, nessun CURRENT, nessuna certificazione. Nessun PDF nuovo.

## Cosa è stato applicato
Il veto del supervisore è collegato al costruttore che alimenta Spezza e Mix. I 122 pensieri restano candidati. Nessuno entra nel libro, nemmeno con una scheda «approvato» e il lucchetto acceso.

## Numeri rifatti
- Testi invariati: 122. Progetto vero non riscritto.
- Ingressi nel pool: 0. Motivo sui 122 veri: STAGING_ONLY.
- Tagli che ricompongono: 122. Contratto verificato: 0. Da revisionare: 122.
- Prove del plico: 13 e 2, da rifare dalla cartella estratta.
- Verdetto separato: `evidence/AUDIT_PATCH.md`, CONFERMATO.

## Dove leggere il codice
- `sources/studio/services/identity_pool.py`: il veto, prima del lucchetto.
- `sources/studio/services/split_service.py`: il costruttore del pool. Guarda la frase salvata prima della scheda.
- `sources/studio/services/project_store.py`: lo store. Aggiunge solo una cartella di prova via variabile d'ambiente, per non toccare il progetto vero.
- `studio/services/alias_staging_guard.py` e `metro_safety.py`: byte identici al plico. Non riscritti.
- `replay/baseline/`: metro vecchio, solo per i controesempi. Non installarlo.

## Non fatto
L'annullamento del lotto non è stato eseguito. Non è dimostrato che non rimetta una fotografia vecchia.
Il senso delle frasi non è giudicato. Il riconoscimento del verbo non è un contratto.
