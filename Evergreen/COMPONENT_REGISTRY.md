# COMPONENT REGISTRY — Tracegen

Aggiornato: 2026-12-11 (Mix cursori istantanei preview/commit).

| id | stato | esito |
|---|---|---|
| `editorial_studio_qml` | **IMPLEMENTED** | 7 stazioni Vocab-first; KDP Mix; Libro dark+zoom |
| `mix_slider_live_preview` | **TESTED_IN_DOMAIN** | preview RAM no save/dataChanged; commit al rilascio |
| `preview_wordwrap` | **TESTED_IN_DOMAIN** | ScrollView contentWidth + WordWrap Vocab/Lib/Alias |
| `blacklist_drawer_overlay` | **TESTED_IN_DOMAIN** | BlacklistDrawer a comparsa (non fissa) |
| `alias_lock_pencil` | **TESTED_IN_DOMAIN** | lucchetto skip-regen + matita edit + msg bozze |
| `vocab_italian_default` | **TESTED_IN_DOMAIN** | Solo italiane da A; no Charlie/offset doppio |
| `kdp_layout_presets` | **TESTED_IN_DOMAIN** | dropdown trim/margini Amazon KDP |
| `source_catalog_p1` | **TESTED_IN_DOMAIN** | catalogo + provenienza + seed |
| `studio_lucide_icons` | **IMPLEMENTED** | Lucide SVG ISC in `studio/qml/icons` |
| `vocab_blacklist_only` | **TESTED_IN_DOMAIN** | seed rumore + esclusione Spezza/Mix |
| `pipeline_phrase_library` | **TESTED_IN_DOMAIN** | import; test isolati |
| `pipeline_alias` | **TESTED_IN_DOMAIN** | stati whitelist; BOGUS rifiutato |
| `pipeline_split` | **TESTED_IN_DOMAIN** | only_approved esclude BOZZA |
| `pipeline_mix` | **TESTED_IN_DOMAIN** | no padding/duplicati; BLOCKED onesto; balance 0/100 |
| `pipeline_quality` | **TESTED_IN_DOMAIN** | integral solo coverage full; cancel |
| `pipeline_book_p6` | **TESTED_IN_DOMAIN** | validate_choice su manifest; CURRENT blocked |
| `pipeline_pdf_export` | **TESTED_IN_DOMAIN** | QPdfWriter + report verify |
| `studio_async_jobs` | **TESTED_IN_DOMAIN** | Mix+Quality cancel |
| `completion_gate_035` | **TESTED_IN_DOMAIN** | gate eseguibile A–J + invarianti |
| `portable_editorial_onedir` | **TESTED_LOCAL** | exe presente; clean-machine NOT_TESTED |
| `symbolic_path_contract` | **IMPLEMENTED** | attivo |
| `family_contract_s02` | **TESTED_IN_DOMAIN** | riuso |
| `legacy_widgets_gui` | **HISTORICAL** | non accessibile launcher |
| `single_active_book` | **IMPLEMENTED** | CURRENT protetto |
| `must_review_protocol_v2` | **IMPLEMENTED** | attivo |

Dettaglio: `COMPONENT_REGISTRY.json`.
