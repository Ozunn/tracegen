"""Documenti Must Review 034 (testi)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def write_docs(out: Path, stamp: str, checks: dict, baseline: dict) -> None:
    (out / "00_LEGGIMI.md").write_text(
        (
            f"# 00 LEGGIMI — S02 Prompt 034 ({stamp})\n\n"
            "Mandato: Prompt 034 — GATE 0 consolidamento S01 + S02 multifamiglia.\n"
            "Stato: R00 PARTIAL · GATE 0 PASS laboratorio · S02 tecnico · "
            "no LOCK · no S03 · CURRENT invariato.\n"
            f"Baseline: {baseline['id']} + CURRENT hash.\n"
            "Risultato centrale: cancel sicuro; 2 famiglie path A/B; libro misto; "
            "ranking confrontato (paradigm_breadth ≠ frequenza corpus).\n"
            "Non fatto: certificazione libro; wordfreq/PAROLE produttivi; S03; "
            "scala 100x60; LOCK.\n"
            "Ordine: 01_HANDOVER_TEMP → 02_MAPPA_PROVE → 03_AUTORE_COLLAUDO → "
            "checks.json → sorgenti/evidenze.\n"
        ),
        encoding="utf-8",
    )
    (out / "01_HANDOVER_TEMP.md").write_text(
        (
            "# 01 HANDOVER TEMP — S02 / 034\n\n"
            "## Stato iniziale vs finale\n"
            "Ingresso: S01 REV.C GO condizionato; cancel KeyError square; "
            "fixture balli incompleta; ranking non rappresentativo; motore S00-only.\n"
            "Uscita: GATE 0 cancel CANCELLED; balli OK; scan a-z; family_contract; "
            "S0+S02 coesistenti; GUI famiglie/libro misto; audit avversariale.\n\n"
            "## Architettura\n"
            "family_contract → verify_trace(+verify_morpho) → valence per frame → "
            "coexistence mixed book. Simbolo ≠ POS globale.\n\n"
            "## Ranking (GATE 1)\n"
            "Confronto alpha_poly / paradigm_breadth / editorial_filter. "
            "wordfreq STUDIED_NOT_INSTALLED; PAROLE STUDIED; CoLFIS LICENSE_GAP; "
            "T-PAS escluso.\n\n"
            "## Criteri\n"
            "Vedi checks.json. Editoriale: UNKNOWN. CERTIFIED_BOOK=false.\n\n"
            "## Cosa contestare\n"
            "Adeguatezza euristica FUTURE_OD; produttivita' famiglia S02; "
            "qualita' editoriale dei lessici illustrativi.\n"
        ),
        encoding="utf-8",
    )
    (out / "02_MAPPA_PROVE.md").write_text(
        (
            "# 02 MAPPA PROVE — S02 / 034\n\n"
            "| Criterio | Esito | Prova | Comando | Limite |\n"
            "|----------|-------|-------|---------|--------|\n"
            "| G0 cancel | PASS | tests_gate0 + tests_gui_cancel | "
            "`python -m unittest symbolic.tests_gate0_s02 symbolic.tests_gui_cancel` | — |\n"
            "| G0 fixture balli | PASS | morph_fixture + cross_check | same | — |\n"
            "| G1 ranking | PASS lab | S02_RANKING_COMPARE.json | "
            "`python symbolic/ranking_compare_s02.py` | proxy ≠ corpus freq |\n"
            "| G2 contratto | PASS | family_contract + unknown blocked | "
            "tests_s02_adversarial | — |\n"
            "| G3 famiglie | PASS | S0 + S02_ADV_VFUT | verify_trace | 2/3 min |\n"
            "| G4 coesistenza | PASS | S02_MIXED_BOOK.json | build_mixed_book | no biforcazioni |\n"
            "| G5 GUI | PASS lab | symbolic_lab + jobs | Avvia_Tracegen.vbs | — |\n"
            "| G6 audit | PASS lab | tests_s02_adversarial | unittest | held-out |\n"
            "| E CURRENT | PASS | hash invariato | current_book_hash | — |\n\n"
            f"Baseline: `{baseline['zip']}`.\n"
            "Diff: `DIFF_S02_034.txt`.\n"
            "DB completo Morph-it escluso dallo ZIP (fixture inclusa).\n"
        ),
        encoding="utf-8",
    )
    (out / "03_AUTORE_COLLAUDO.md").write_text(
        (
            "# 03 AUTORE COLLAUDO — S02 / 034\n\n"
            "1. Avvio: `Avvia_Tracegen.vbs`.\n"
            "2. Oracolo simbolico → scegli Famiglia S0 o S02.\n"
            "3. Positivo: Libro misto → Corpus Libro misto S02 → scorri pagine "
            "(simbolo, miniatura, percorso).\n"
            "4. Prova entrambi i percorsi leggendo path_label sulla pagina.\n"
            "5. Annulla: avvia Cerca o Micro-gate → Annulla "
            "(deve risultare CANCELLED, senza crash).\n"
            "6. Confronta ranking nel pannello dettaglio dopo Cerca.\n"
            "7. Non toccare CURRENT / Book Studio libro attivo.\n"
            "Assente: certificazione editoriale; download wordfreq in GUI.\n"
        ),
        encoding="utf-8",
    )
    (out / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def collect_rels() -> list[str]:
    return [
        "AGENTS.md",
        "Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md",
        "Evergreen/00_ANCORA_GPT.md",
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/S01_CHECKPOINT.md",
        "Evergreen/S02_CHECKPOINT.md",
        "Evergreen/ROADMAP_SYMBOLIC_INTERNAL.md",
        "Evergreen/COMPONENT_REGISTRY.md",
        "Evergreen/COMPONENT_REGISTRY.json",
        "Evergreen/LMP/RESEARCH_LEDGER.md",
        "Evergreen/LMP/RESEARCH_LEDGER.jsonl",
        "app/services/s01_actions.py",
        "app/services/s02_actions.py",
        "app/services/editorial_io.py",
        "app/services/symbolic_experiment.py",
        "app/views/symbolic_lab.py",
        "app/views/symbolic_lab_jobs.py",
        "app/views/symbolic_lab_preview.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_morpho.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/family_contract.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/coexistence.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/freq_rank.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/candidate_search.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_gate.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/valence_rules.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/valence_rules_s02.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_fixture.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_lock.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_tags.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/ranking_compare_s02.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_gate0_s02.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_gui_cancel.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s02_adversarial.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/package_must_review_034_s02.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/mr034_docs.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/families/S0_SUPERVISOR_V2S_ADJFP.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/families/S02_ADV_VFUT_ADJ_N.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/morphit_s00_min.sqlite",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/MORPHIT_S00_MANIFEST.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/00_LEGGIMI.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/01_HANDOVER_TEMP.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/02_MAPPA_PROVE.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/03_AUTORE_COLLAUDO.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/checks.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/DIFF_S02_034.txt",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S02_RANKING_COMPARE.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S02_MIXED_BOOK.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S02_ADVERSARIAL_AUDIT.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/GUI_EVIDENCE_S02.json",
        "Esperimenti/r00_u01_k0_lo/book_studio/bundles/CURRENT_BOOK.json",
    ]
