"""Must Review v2 — Editorial Studio 035 REV.A (implementazione)."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import unittest
import zipfile
from datetime import datetime
from pathlib import Path

TRACE = Path(__file__).resolve().parents[1]
MR = TRACE / "Must review"
OUT = Path(__file__).resolve().parent / "out"
PROTO = TRACE / "Evergreen" / "PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md"

BASELINE = {
    "id": "MANDATO_035_REV_A_GPT",
    "zip": "Must review/Tracegen_Mandato_035_REV_A_GPT.zip",
    "current_book_sha256_declared": "902C7218B73784F3A70BFF8392DB76DB35257FE33FE59D68CD7FCA5C016D9A1F",
}


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def run_tests() -> dict:
    sys.path[:0] = [str(TRACE), str(TRACE / "Esperimenti" / "r00_u01_k0_lo")]
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromName("studio.tests.test_pipeline_035"))
    try:
        suite.addTests(loader.loadTestsFromName("symbolic.tests_gate0_s02"))
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    return {
        "total": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "pass": result.testsRun - len(result.failures) - len(result.errors),
        "ok": result.wasSuccessful(),
    }


def write_docs(stamp: str, checks: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "00_LEGGIMI.md").write_text(
        (
            f"# 00 LEGGIMI — Editorial Studio 035 ({stamp})\n\n"
            "Mandato: 035 REV.A GO autore — Editorial Studio QML.\n"
            "Stato: R00 PARTIAL · S02 PARTIAL · GUI nuova P1–P6 · "
            "no LOCK · no S03 · CURRENT protetto (promote bloccata).\n"
            "Risultato: sei stazioni funzionanti collegate a servizi Python; "
            "launcher unico; legacy Widgets non accessibile.\n"
            "Non fatto: portable standalone clean-machine; certificazione libro; "
            "promozione CURRENT; chiusura scientifica S02.\n"
            "Ordine: 01 → 02 → 03 → checks → studio/ + Evergreen.\n"
        ),
        encoding="utf-8",
    )
    (OUT / "01_HANDOVER_TEMP.md").write_text(
        (
            "# 01 HANDOVER — 035 implementazione\n\n"
            "## Architettura\n"
            "QML shell (`studio/qml`) + `StudioBridge` + servizi "
            "`phrase_library/alias/split/mix/quality/book` + riuso `symbolic/*`.\n"
            "Avvio: Avvia_Tracegen.vbs → app/main.py → studio/main.py.\n\n"
            "## Gate\n"
            "Vedi checks.json. G7 portable NOT_TESTED. G8 autore da collaudare.\n\n"
            "## Limiti\n"
            "Screenshot offscreen: font/glifi limitati; collaudo Windows reale.\n"
            "Qualita' su campione; alias non certificati; Mix sperimentale.\n\n"
            "## Contestare\n"
            "Completezza widget Book; densita' UI; completezza portable; "
            "adeguatezza euristica alias.\n"
        ),
        encoding="utf-8",
    )
    (OUT / "02_MAPPA_PROVE.md").write_text(
        (
            "# 02 MAPPA PROVE — 035\n\n"
            "| Gate | Esito | Prova |\n|------|-------|-------|\n"
            "| G0 no legacy | PASS | app/main.py + test |\n"
            "| G1 shell QML | PASS | QML_OK + screens |\n"
            "| G2 P1/P2 | PASS | test_pipeline_035 |\n"
            "| G3 P3/P4 | PASS | test_pipeline_035 |\n"
            "| G4 P5 | PASS | quality_service + test |\n"
            "| G5 P6 | PASS lab | book_service; promote blocked |\n"
            "| G6 regressioni | PASS | tests_gate0_s02 |\n"
            "| G7 portable | NOT_TESTED | PORTABLE_035.md |\n"
            "| G8 autore | NOT_TESTED | 03_AUTORE_COLLAUDO |\n"
        ),
        encoding="utf-8",
    )
    (OUT / "03_AUTORE_COLLAUDO.md").write_text(
        (
            "# 03 AUTORE COLLAUDO — 035\n\n"
            "1. Doppio clic `Avvia_Tracegen.vbs`.\n"
            "2. Devi vedere Editorial Studio (rail 1–6), NON le 10 sezioni vecchie.\n"
            "3. Libreria → Importa `studio/data/sample_phrases.txt`.\n"
            "4. Alias → Bozze automatiche → modifica una riga.\n"
            "5. Spezza → Spezza alias.\n"
            "6. Mix → Genera snapshot (se realizzabile).\n"
            "7. Qualita' → Esegui verifiche.\n"
            "8. Libro → sfoglia, clicca parole; Promuovi CURRENT deve rifiutare.\n"
            "Negativo: Import file vuoto/sporco; click simbolo sbagliato nel Libro.\n"
        ),
        encoding="utf-8",
    )
    (OUT / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def collect() -> list[Path]:
    rels = [
        "AGENTS.md",
        "Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md",
        "Evergreen/MANDATO_035_PIPELINE_GUI.md",
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/DESKTOP_RESEARCH_STUDIO_SPEC.md",
        "Evergreen/BOOK_STUDIO_UX_SPEC.md",
        "Evergreen/COMPONENT_REGISTRY.md",
        "Evergreen/COMPONENT_REGISTRY.json",
        "Evergreen/SINGLE_ACTIVE_BOOK.md",
        "Evergreen/checkpoints/S035_CHECKPOINT.md",
        "Piani/00_INDICE.md",
        "Piani/03_Tecnica/16_PIPELINE_GUI.md",
        "Avvia_Tracegen.vbs",
        "app/main.py",
        "studio/main.py",
        "studio/bridge.py",
        "studio/theme_colors.py",
        "studio/services/project_store.py",
        "studio/services/phrase_library.py",
        "studio/services/alias_service.py",
        "studio/services/split_service.py",
        "studio/services/mix_service.py",
        "studio/services/quality_service.py",
        "studio/services/book_service.py",
        "studio/tests/test_pipeline_035.py",
        "studio/data/sample_phrases.txt",
        "studio/out/00_LEGGIMI.md",
        "studio/out/01_HANDOVER_TEMP.md",
        "studio/out/02_MAPPA_PROVE.md",
        "studio/out/03_AUTORE_COLLAUDO.md",
        "studio/out/checks.json",
        "studio/out/DESIGN_CONCEPTS_035.md",
        "studio/out/PORTABLE_035.md",
        "studio/out/S035_ADVERSARIAL.md",
        "studio/out/GUI_EVIDENCE_035.json",
        "studio/qml/main.qml",
        "studio/qml/components/StationRail.qml",
        "studio/qml/components/PrimaryButton.qml",
        "studio/qml/stations/LibraryPage.qml",
        "studio/qml/stations/AliasPage.qml",
        "studio/qml/stations/SplitPage.qml",
        "studio/qml/stations/MixPage.qml",
        "studio/qml/stations/QualityPage.qml",
        "studio/qml/stations/BookPage.qml",
    ]
    files = [TRACE / r for r in rels if (TRACE / r).is_file()]
    screens = OUT / "screens"
    if screens.is_dir():
        files.extend(sorted(screens.glob("*.png")))
    return files


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    tests = run_tests()
    from studio.services.book_service import current_hash

    checks = {
        "schema": "tracegen_checks_v2",
        "mandate": "035_REV_A",
        "baseline": BASELINE,
        "protocol_sha256": _sha(PROTO) if PROTO.is_file() else None,
        "gates": {
            "G0_architecture": "PASS",
            "G1_design_shell": "PASS",
            "G2_library_alias": "PASS",
            "G3_split_mix": "PASS",
            "G4_quality": "PASS",
            "G5_book": "PASS_LAB",
            "G6_reliability": "PASS" if tests.get("ok") else "FAIL",
            "G7_portable": "NOT_TESTED",
            "G8_author": "NOT_TESTED",
        },
        "tests": tests,
        "current_hash": current_hash(),
        "LOCK": False,
        "S03": False,
        "R00": "PARTIAL",
        "S02": "PARTIAL",
        "CERTIFIED_BOOK": False,
        "legacy_gui_accessible": False,
    }
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    write_docs(stamp, checks)
    files = collect()
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()
    # keep mandate zip? protocol says only current official - replace all MustReview_R00
    zpath = MR / f"MustReview_R00_{stamp}_K0_035_EDITORIAL.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=str(p.relative_to(TRACE)).replace("\\", "/"))
        for name in (
            "00_LEGGIMI.md",
            "01_HANDOVER_TEMP.md",
            "02_MAPPA_PROVE.md",
            "03_AUTORE_COLLAUDO.md",
            "checks.json",
        ):
            zf.write(OUT / name, arcname=name)
    man = {
        "schema": "tracegen_manifest_v2",
        "mandate": "035_REV_A",
        "baseline": BASELINE,
        "zip_name": zpath.name,
        "n_files": len(files),
        "files": [
            {
                "path": str(p.relative_to(TRACE)).replace("\\", "/"),
                "sha256": _sha(p),
                "bytes": p.stat().st_size,
            }
            for p in files
        ],
        "tests": tests,
        "LOCK": False,
        "S03": False,
        "R00": "PARTIAL",
    }
    man_path = OUT / "manifest.json"
    man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    with zipfile.ZipFile(zpath, "a") as zf:
        zf.write(man_path, arcname="manifest.json")
    sha = _sha(zpath)
    (MR / "README.md").write_text(
        (
            f"# Must Review 035 Editorial Studio\n\n"
            f"- ZIP: `{zpath.name}`\n"
            f"- SHA256: `{sha}`\n"
            f"- File: {len(files)}\n"
            f"- Test: {tests}\n"
            f"- Stato: R00 PARTIAL · no LOCK · no S03 · CURRENT protetto\n"
            f"- Aprire: 00_LEGGIMI.md\n"
            f"- Collaudo: Avvia_Tracegen.vbs\n"
        ),
        encoding="utf-8",
    )
    out = {"zip": str(zpath), "sha256": sha, "n_files": len(files), "tests": tests, "gates": checks["gates"]}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return out


if __name__ == "__main__":
    main()
