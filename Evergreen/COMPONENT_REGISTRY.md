# COMPONENT REGISTRY — Tracegen

Aggiornato: 2026-12-12 (fase 5 coda Qualità + fase 6 ladder densità).

| id | stato | esito |
|---|---|---|
| `quality_coda_fase5` | **TESTED_IN_DOMAIN** | coda BL+path+densità+soft in run_quality/GUI; 6 PASS |
| `product_density_ladder_fase6` | **TESTED_IN_DOMAIN** | ladder 8×2…104×300; max onesto 8×2; no claim 100×300; 3 PASS |
| `lmp_path_unify_fase4` | **TESTED_IN_DOMAIN** | compose_path + path_gate Mix; FeasibilityPanel; 3 PASS |
| `vocab_structural_categories_fix` | **TESTED_IN_DOMAIN** | NPR con tag; scan Morph completo; lettere non-funz → symbols; +2704 NPR |
| `lmp_valence_fase4` | **TESTED_IN_DOMAIN** | T-PAS obblighi/gate pool; chip Spezza; FeasibilityPanel; 6 PASS |
| `lmp_attach_fase4` | **TESTED_IN_DOMAIN** | token Spezza + pool Mix `lmp_ready`; chip GUI; test_lmp_attach_fase4 |
| `lmp_vetrina_fonti_3c` | **TESTED_IN_DOMAIN** | Flex+morphud+UD aux/noun+allomorfi; cane unk=1; blu=2; EXHAUST LexIt; 15 PASS |
| `rastrello_morph_truncated` | **TESTED_IN_DOMAIN** | v2.5.3 VER+sonoranti; film no; consumeron sì; +esco/sup; test PASS |
| `lmp_sheet_polish_unknown` | **TESTED_IN_DOMAIN** | N/A+DEFERRED+anagrafe; UniMorph/T-PAS derive; cane UNKNOWN~53→9; 8 PASS |
| `addendum_opzione_b_unificazione` | **DOCUMENTED** | Piani/05…/13_ADDENDUM; B-lite; citato in checklist |
| `lmp_g2_sources_index` | **TESTED_IN_DOMAIN** | OMW+UniMorph+Wiki+T-PAS → sqlite; enrich VALIDATED_SOURCE; 3 PASS |
| `lmp_profile_sheet_fase3` | **TESTED_IN_DOMAIN** | scheda full doors + VocabProfilesPanel + profileLmpForm; 4 PASS |
| `rastrello_tree_v2` | **TESTED_IN_DOMAIN** | albero+search+A–Z; defaults oracolo; test_rastrello_tree_v2 |
| `rastrello_cascade_v1` | **TESTED_IN_DOMAIN** | hide Libreria/Alias; passport; anteprima; test_rastrello_cascade |
| `rastrello_cascade_contract` | **DOCUMENTED** | RASTRELLO_CASCADE_CONTRACT.md |
| `chiarimento_densita_metodo_20261211` | **DOCUMENTED** | target ~300; metodo obbligatorio |
| `metodologia_fase_per_fase` | **DOCUMENTED** | Evergreen/METODOLOGIA_FASE_PER_FASE.md |
| `product_target_book_scale_v11` | **DOCUMENTED** | ≥100p × ~300 forme/pagina |
| `piano_05_schede_cascata` | **DOCUMENTED** | Piani/05_Schede_Cascata_Libro/ |
| `checklist_avanzamento_05` | **DOCUMENTED** | 11_CHECKLIST: 1+3+3c* FATTO; residui EXHAUSTED; 4 dopo collaudo GUI |
| `stop_decisionale_agent` | **DOCUMENTED** | AGENTS 11d + METODOLOGIA STOP |
| `setaccio_fase1_completo` | **TESTED_IN_DOMAIN** | classify v2 + zipf soft + bulk registry; test_setaccio_fase1 |
| `vocab_frequency_soft` | **TESTED_IN_DOMAIN** | wordfreq IT preferenza; hard_exclude=false |
| `lmp_doors_core_map` | **TESTED_IN_DOMAIN** | LMP_DOORS_CORE + lmp_doors + tab Porte; test_lmp_doors_fase2 |
| `lmp_profile_card_lite` | **TESTED_IN_DOMAIN** | Morph OBSERVED su scheda; superseduto UI da sheet_fase3 |
| `vocab_sieve_oracolo_button` | **TESTED_IN_DOMAIN** | Bottone Setaccia: seed+INT+trattini; test_vocab_sieve |
| `rastrello_manifesto_filters` | **TESTED_IN_DOMAIN** | Manifesto v2 + albero checkbox; test_rastrello |
| `contratto_pipeline_editoriale_v1` | **IMPLEMENTED** | densità aggiornata a ~300 nel testo attivo |
| `editorial_classify_structural_v1` | **TESTED_IN_DOMAIN** | Morph 405399; AMMESSA auto=0 |
| `phrase_screening_v1` | **TESTED_IN_DOMAIN** | screening meccanico libreria (G2); superseduto policy da `phrase_screening_reva_v2` |
| `phrase_screening_reva_v2` | **TESTED_IN_DOMAIN** | lingua+dritti REV.A; report `library_rights_report` |
| `rights_screening_reva` | **TESTED_IN_DOMAIN** | RIGHTS_UNVERIFIED fonti sensibili |
| `identity_pool_freeze_reva` | **TESTED_IN_DOMAIN** | esclusione IDENTITY_UNREVIEWED da Spezza senza purge |
| `alias_pilot_reva_036` | **TESTED_IN_DOMAIN** | pilota >=105 alias; screening+diritti; import staging |
| `exclusion_registry_v1` | **TESTED_IN_DOMAIN** | registro esclusioni + restore |
| `guardian_036` | **TESTED_IN_DOMAIN** | consistency + snapshot book |
| `provenance_trace_036` | **TESTED_IN_DOMAIN** | sorgente→alias→token→pagina |
| `quality_five_views_036` | **TESTED_IN_DOMAIN** | 5 tab Qualita' QML |
| `mix_words_per_page_vs_density` | **TESTED_IN_DOMAIN** | tipografico ≠ densita' motore 1–8 |
| `kdp_a5_preset` | **TESTED_IN_DOMAIN** | A5 148x210 mm in Mix |
| `proto_a5_frontier_104p` | **TESTED_IN_DOMAIN** | 104p dens2 PARTIAL; non 100×60 |
| `editorial_studio_qml` | **IMPLEMENTED** | 7 stazioni Vocab-first; KDP Mix; Libro dark+zoom |
| `mix_slider_live_preview` | **TESTED_IN_DOMAIN** | preview RAM no save/dataChanged; commit al rilascio |
| `preview_wordwrap` | **TESTED_IN_DOMAIN** | ScrollView contentWidth + WordWrap Vocab/Lib/Alias |
| `blacklist_drawer_overlay` | **TESTED_IN_DOMAIN** | BlacklistDrawer a comparsa (non fissa) |
| `alias_lock_pencil` | **TESTED_IN_DOMAIN** | lucchetto skip-regen + matita edit + msg bozze |
| `vocab_italian_default` | **TESTED_IN_DOMAIN** | Solo italiane da A; no Charlie/offset doppio |
| `kdp_layout_presets` | **TESTED_IN_DOMAIN** | dropdown trim/margini Amazon KDP |
| `source_catalog_p1` | **TESTED_IN_DOMAIN** | catalogo + provenienza + seed (no Bilara) |
| `library_curation_v1` | **TESTED_IN_DOMAIN** | wipe+extract Tagore/Laozi/Leonardo/Oracolo; test fase7 |
| `studio_lucide_icons` | **IMPLEMENTED** | Lucide SVG ISC in `studio/qml/icons` |
| `vocab_blacklist_only` | **TESTED_IN_DOMAIN** | seed rumore + esclusione Spezza/Mix |
| `pipeline_phrase_library` | **TESTED_IN_DOMAIN** | import; rights_verified da riga; test isolati |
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
