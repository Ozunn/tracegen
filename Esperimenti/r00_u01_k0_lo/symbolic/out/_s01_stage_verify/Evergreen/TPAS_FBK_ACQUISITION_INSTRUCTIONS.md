# Istruzioni autore — acquisizione legittima T-PAS (FBK CC BY 3.0)

S01 **non è bloccato** senza questa acquisizione.
L'archivio Sketch Engine resta `LICENSE_UNKNOWN` e **non** è requisito produttivo.

## Perché
- Pagina FBK: https://tpas.fbk.eu/download — dichiara **CC BY 3.0 Unported**
- Pagina UniPV: https://tpas.unipv.it/download/ — CC BY-NC 4.0 sul sito
- Guida: https://tpas.unipv.it/user-guide/

## Cosa fare (autore)
1. Aprire https://tpas.fbk.eu/download
2. Compilare il form di richiesta FBK (dati conservati da FBK)
3. Scaricare la release ufficiale quando fornita
4. Conservare: URL, data, SHA256 del file, testo licenza ricevuto
5. Consegnare a Cursor il percorso locale del ZIP (non pubblicare credenziali)

## Dopo acquisizione (mandato successivo)
- Verificare SHA e licenza sul file ricevuto
- Se CC BY 3.0 confermata: generare subset produttivo separato da Sketch Engine
- Aggiornare `license_status` e COMPONENT_REGISTRY
- Citare Jezek et al., LREC 2014

## Finché manca
- Valenza T-PAS = **sperimentale / non produttiva**
- UNKNOWN se lemma assente; nessun PASS produttivo da T-PAS
