# SOURCE_INTEGRITY_REPORT — D01-D

Data: 2026-12-10 · cycle R00-D01-D

## Tabella comparativa

| Opera | Unità attese | Unità acquisite | Unità linguistiche | Mancanti | Duplicati | Paratesti rimossi | Esito | Limitazioni |
|---|---:|---:|---:|---|---|---|---|---|
| Tagore — Stray Birds | 326 | 326 | 326 | nessuno | no | licenza Gutenberg + trailer | **COMPLETO** | Autore-traduttore BN→EN (self) |
| Gibran — The Prophet | 28 | 28 | 28 | nessuno | no | licenza Gutenberg; illustration marker | **COMPLETO** | Capitoli via cue (edizione PG senza titoli body) |
| Laozi — Tao Te Ching (Legge) | 81 | 81 | 81 | nessuno (dopo fix) | no | licenza Gutenberg | **COMPLETO** | Traduzione EN; non testo cinese |
| Dhammapada (Sujato) | 423 | 423 | 423 | nessuno | no | coda «Sayings… complete» separata | **COMPLETO** | Traduzione EN CC0 |
| Faith in Mind EN | 1 poema | 1 | 1 | n/a | — | — | **OK come poema** | Segmentazione aforistica non forzata; **RIGHTS_UNKNOWN** |
| Gateless Barrier ZH | ~48 casi | 63 blocchi head | 63 | struttura TEI head≠solo casi | overlap concettuale con Wumenguan | prefazioni/commenti marcati `unit_role` | **PARZIALE/contestuale** | Serve selezione koan |
| Wumenguan 1632 ZH | ~48 casi | 110 | 110 | pezzi commento | stesso patrimonio di Gateless | da filtrare | **TESTIMONE** | Non contare come secondo concetto |

## Errori D01-C corretti
- Gutenberg #132 = Sun Tzu, non Epitteto → invalidato/rimosso.
- Tagore #1 recuperato (bug filtro «Stray birds…»).
- Tao capp. 6,11,21,24,68 recuperati.
- Confini END Gutenberg corretti (offset assoluto→relativo).
- Colophon DHP separato.
- Diritti: Faith in Mind = RIGHTS_UNKNOWN (fail-closed).

## Identità Gutenberg
Verifica Title/Author obbligatoria prima dell’estrazione (`verify_gutenberg_identity`).
