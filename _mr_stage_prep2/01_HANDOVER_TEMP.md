# Handover temporaneo — PREP.2

## Stato iniziale vs finale
Iniziale: contratto v1 (percentuali invertite), residual scan Libreria, OCR B0 debole.
Finale: contratto v2 vigente (80 riflessioni / 20 consigli sul libro); spike B0–B3 su 111 casi;
specifiche ORIGINAL_READY e ricalibrazione Rastrello/Revisione; Must Review v2.

## Cosa e' cambiato
- Adottato Evergreen/CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20.md v2; v1 in archive_contracts.
- Spike isolato studio/spikes/sanify_prep2 (vendor non nel runtime).
- Evidenza: B2 >> B0 su calib; RapidFuzz non migliora B2 qui.
- Spec canali FONTE_DERIVATA / PILASTRO_ORIGINALE.

## Decisioni
FATTI: B2 63/85 exact; 0 false repair su truncations; meta 22/22; digit 20/23; split 6/24.
IPOTESI: split residui richiedono euristiche di scansione/contesto, non Morph-only.
PROPOSTA: GO sanify solo dopo freeze rubrica; AUTO_SAFE stretto.
LIMITI: calib sintetica; niente hold-out; LT/Lingua/Tesseract NOT_TESTED.

## Invarianti rispettati
Niente LLM runtime; niente fine-tuning; niente Alias/GUI; niente B000/blacklist/Lock live.

## Contestare prioritariamente
1) Sufficienza B2 per AUTO_SAFE digit Morph univoco.
2) Split KEEP come falso sospeso vs prudenza corretta.
3) Quota 80/20 sul libro vs sul corpus Alias.
