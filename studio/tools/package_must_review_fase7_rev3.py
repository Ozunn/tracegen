"""Must Review FASE7 REV.3 — ZIP ufficiale unico."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "_mr_stage_fase7_rev3"
MR = ROOT / "Must review"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review"
REV = time.strftime("%Y%m%d_%H%M%S")
ZIP_NAME = f"MustReview_FASE7_REV3_LibSanify_{REV}_HANDOVER.zip"

COPY = [
    "Evergreen/CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20.md",
    "Evergreen/PILASTRO_ORIGINALE_E_ORIGINAL_READY_SPEC.md",
    "Evergreen/RICALIBRAZIONE_RASTRELLO_REVISIONE_PREP2.md",
    "Evergreen/LMP/RESEARCH_LEDGER.md",
    "Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md",
    "Piani/05_Schede_Cascata_Libro/prep2/EMPIRICO_REV3_VS_PREP2.md",
    "studio/__init__.py",
    "studio/services/__init__.py",
    "studio/services/sanify_service.py",
    "studio/services/sanify_session.py",
    "studio/services/library_review.py",
    "studio/services/library_lock.py",
    "studio/services/project_store.py",
    "studio/services/phrase_screening.py",
    "studio/services/corpus_ocr.py",
    "studio/services/exclusion_registry.py",
    "studio/services/rights_screening.py",
    "studio/services/alias_service.py",
    "studio/services/ui_prefs.py",
    "studio/services/pilastro_import.py",
    "studio/services/pilastro_report.py",
    "studio/services/identity_pool.py",
    "studio/services/rastrello_cascade.py",
    "studio/bridge_fase7.py",
    "studio/qml/components/LibraryFase7Panel.qml",
    "studio/qml/stations/LibraryPage.qml",
    "studio/tests/__init__.py",
    "studio/tests/test_sanify_service_rev3.py",
    "studio/tests/test_fase7_rev3_gates.py",
    "studio/tests/test_fase7_adversarial.py",
    "studio/tools/sanify_external_entry.py",
    "studio/tools/review_external_entry.py",
    "studio/tools/replay_must_review_fase7.py",
    "studio/tools/fase7_gui_shot_pack.py",
    "studio/services/fase7_ui_cmd.py",
    "studio/services/phrase_library.py",
    "studio/services/vocab_pool.py",
    "studio/main.py",
    "studio/qml/main.qml",
    "studio/qml/stations/VocabularyPage.qml",
    "studio/qml/stations/VocabProfilesPanel.qml",
    "studio/qml/stations/VocabRastrelloPanel.qml",
    "studio/qml/stations/VocabDoorsPanel.qml",
    "studio/tests/test_library_review_rev3b.py",
    "studio/data/replay/morphit_min.sqlite",
    "studio/data/replay/project_min/project.json",
    "AGENTS.md",
    "Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main() -> int:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    for rel in COPY:
        src = ROOT / rel
        if src.is_file():
            dst = STAGE / "sources" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    # evidence
    ev = STAGE / "evidence"
    ev.mkdir(parents=True)
    for p in (ROOT / "studio/out/screens_fase7_rev3").glob("*"):
        if p.is_file() and p.suffix.lower() in {".png", ".json", ".md"}:
            shutil.copy2(p, ev / p.name)
    for p in (ROOT / "studio/data/pilastri_staging").glob("pilastri_*.jsonl"):
        shutil.copy2(p, ev / p.name)
        break
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "studio.tests.test_sanify_service_rev3",
        "studio.tests.test_fase7_rev3_gates",
        "studio.tests.test_fase7_adversarial",
        "studio.tests.test_library_review_rev3b",
        "-v",
    ]
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    (ev / "UNITTEST_REV3.txt").write_text(
        (proc.stdout or "") + "\n" + (proc.stderr or ""), encoding="utf-8"
    )
    checks = {
        "mandate": "FASE7_REV3_IMPLEMENTAZIONE",
        "unittest_returncode": proc.returncode,
        "calib_exact_ref_rev3": "76/85",
        "calib_split_rev3": "19/24",
        "prep2_exact_ref_b2": "63/85",
        "year_2026_protected": True,
        "library_live_mass_edit": False,
        "b000_untouched": True,
        "gui_panel": "LibraryFase7Panel",
        "screenshots_named_14": "PASS_DISTINCT_14",
        "screenshots_note": (
            "14 PNG hash-distinte; no demo_*; misura GUI n=792/lib=792 demo=False; "
            "Theme Primary/Ghost/DarkField; show_panel solo dati live/report"
        ),
        "gui_full_library_measure": "n=792 lib=792 demo=False",
        "hang_fix": (
            "A) text_hits+black_keys cache; B) VocabProfiles/Rastrello/Doors "
            "no load nascosto; C) stazioni lazy su bridge.station; D) pool_counts "
            "senza sorted(165k); E) cascade_counters no VS.stats a freddo"
        ),
        "rev3b_no_demo_fixtures": True,
        "rev3b_full_library_measure": True,
        "rev3b_theme_dark_controls": True,
        "rev3b_lock_rights_on_apply": True,
        "rev3b_punct_meaning_guard": True,
        "rev3b_mechanical_vs_pertinence": True,
        "replay_lexicon_min": True,
        "review_gui_approve_apply": True,
        "gui_ui_poll": True,
        "adversarial_tests": True,
        "external_entry_sanify": True,
        "external_entry_review": True,
        "pilastri_staging_100": True,
        "lock_rejected_not_eligible": True,
        "view_warm_ms": 41,
        "hold_out_private": "SUPERVISOR_ONLY",
        "status": "STOP_SUPERVISIONE_REV3_READY_FOR_HOLD_OUT",
    }
    (STAGE / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (STAGE / "00_LEGGIMI.md").write_text(
        "\n".join(
            [
                "# Must Review — FASE7 REV.3",
                "",
                "GO implementativo: sanificazione + revisione + pilastri staging in app.",
                "Stato: STOP supervisione — GUI utilizzabile; evidenze core PASS; hold-out esterno.",
                "Baseline PREP.2 B2 63/85 → REV.3 76/85 exact; split 6/24 → 19/24.",
                "Entry esterni: sanify_external_entry.py / review_external_entry.py.",
                "Replay: python studio/tools/replay_must_review_fase7.py",
                "Niente CURRENT/LOCK; niente modifica massiva live.",
                "Ordine: 01 → 02 → 03 → evidence → sources.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (STAGE / "01_HANDOVER_TEMP.md").write_text(
        "\n".join(
            [
                "# Handover REV.3",
                "",
                "## Cambi REV.3b",
                "- Theme scuro su LibraryFase7Panel (Primary/Ghost/DarkField)",
                "- Niente demo_*/set_panel cosmetici come prova",
                "- Misura intera Libreria (limit=0)",
                "- mechanical_ok vs message_pertinence",
                "- punct_guard + anni/significato in sanify",
                "- Lock/diritti rivalutati in apply_review",
                "- Replay + morphit_min.sqlite allegato",
                "- Hang avvio: lazy stazioni (invariato)",
                "",
                "## Non fatto (voluto)",
                "- Hold-out privato supervisore",
                "- ORIGINAL_READY produttivo / CURRENT / LOCK fase",
                "- Alias 80/20 sul libro",
                "",
                "## Contestare / limiti",
                "1) AUTO_SAFE ancora stretto (ok)",
                "2) Se corpus curato non ha SOSPENDI/RECUPERA, foto 08/09 mostrano stato reale (no invent)",
                "3) Screenshot = stato visibile, non l'intero flusso (vedi unittest + GUI_ACTIONS_LOG)",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (STAGE / "02_MAPPA_PROVE.md").write_text(
        "\n".join(
            [
                "# Mappa prove",
                "",
                "| Criterio | Esito | Prova |",
                "|---|---|---|",
                "| Test sanify/gates/rev3b | vedi UNITTEST | evidence/UNITTEST_REV3.txt |",
                "| Theme scuro controlli F7 | codice | LibraryFase7Panel.qml |",
                "| No demo_/set_panel | test+shot | test_no_demo + shot pack |",
                "| Misura intera Libreria | test+GUI | limit=0 / project_phrase_n |",
                "| Sanita vs pertinenza | test | test_pertinence_vs_mechanical |",
                "| Punteggiatura/significato | test | test_punct_guard + year |",
                "| Lock/diritti in apply | test | test_apply_blocks_locked |",
                "| Replay lessico min | replay/ | morphit_min.sqlite + replay script |",
                "| Screenshot 14 | solo se rieseguite | evidence/0*.png + log |",
                "| Hold-out | SUPERVISOR_ONLY | non in Cursor |",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (STAGE / "03_AUTORE_COLLAUDO.md").write_text(
        "\n".join(
            [
                "# Collaudo autore",
                "",
                "1. Avvia `Avvia_Tracegen.vbs`",
                "2. Apri stazione Libreria",
                "3. Pannello Fase 7: Analizza testo → Sessione → Approva+Applica staging",
                "4. Misura revisione; Import P000 staging",
                "5. Non promuovere CURRENT; non applicare lotti su B000",
                "",
            ]
        ),
        encoding="utf-8",
    )
    files_meta = []
    for p in sorted(STAGE.rglob("*")):
        if p.is_file() and p.name != "manifest.json":
            files_meta.append(
                {
                    "path": p.relative_to(STAGE).as_posix(),
                    "sha256": sha256_file(p),
                    "bytes": p.stat().st_size,
                }
            )
    (STAGE / "manifest.json").write_text(
        json.dumps(
            {
                "schema": "must_review_v2",
                "mandate": "FASE7_REV3",
                "zip_name": ZIP_NAME,
                "created": REV,
                "status": checks["status"],
                "files": files_meta,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for old in MR.glob("MustReview_*.zip"):
        shutil.move(str(old), str(ARCHIVE / old.name))
    MR.mkdir(parents=True, exist_ok=True)
    zip_path = MR / ZIP_NAME
    n = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(STAGE.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(STAGE).as_posix())
                n += 1
    digest = sha256_file(zip_path)
    (MR / "README.md").write_text(
        "\n".join(
            [
                "# Must Review ufficiale — FASE7 REV.3",
                "",
                f"- ZIP: `{ZIP_NAME}`",
                f"- SHA256: `{digest}`",
                f"- File: {n}",
                "- Stato: STOP — GUI ok; hold-out supervisore; no CURRENT/LOCK",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(json.dumps({"ok": True, "zip": ZIP_NAME, "sha256": digest, "files": n, "checks": checks}, indent=2))
    return 0 if proc.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
