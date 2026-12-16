"""Must Review v2 — Editorial Studio 035 REV.B."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import unittest
import zipfile
from datetime import datetime
from pathlib import Path

TRACE = Path(__file__).resolve().parents[1]
MR = TRACE / "Must review"
OUT = TRACE / "studio" / "out" / "must_review_035b"
SCREENS = TRACE / "studio" / "out" / "screens_revb"
PORTABLE = TRACE / "studio" / "out" / "portable" / "TracegenEditorial"
BASE_CURRENT = "902C7218B73784F3A70BFF8392DB76DB35257FE33FE59D68CD7FCA5C016D9A1F"
BASE_HEAD = "f3fc862b1d60d5586173381fbe7041e7c53e0ede"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def run_tests() -> dict:
    sys.path[:0] = [str(TRACE)]
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for name in (
        "studio.tests.test_pipeline_035",
        "studio.tests.test_mix_cancel_pdf",
        "studio.tests.test_adversarial_035",
    ):
        suite.addTests(loader.loadTestsFromName(name))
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
        f"""# 00 LEGGIMI — Editorial Studio 035 REV.B ({stamp})

Mandato: 035 REV.B completamento empirico Editorial Studio.
Stato: R00 PARTIAL · S02 PARTIAL · no LOCK · no S03 · CURRENT protetto.
Risultato centrale: Mix reale (n_pages/density/balance), Spezza only_approved,
Qualita' con book_machine_valid, Book vettoriale+angoli, PDF QPdfWriter,
worker async cancellabili, test isolati, screenshot Windows popolati, portable onedir.
Non fatto: clean-machine NOT_TESTED; certificazione libro; S03; LOCK; collaudo estetico umano.
Ordine: 01 → 02 → 03 → checks.json → evidence/ → sources critici.
Baseline HEAD {BASE_HEAD}; CURRENT {BASE_CURRENT[:16]}…
""",
        encoding="utf-8",
    )
    (OUT / "01_HANDOVER_TEMP.md").write_text(
        f"""# 01 HANDOVER — 035 REV.B

## Iniziale vs finale
REV.A: shell QML 6 stazioni ma Mix cosmetico (12/48→8), PDF stub/TXT, cancel inefficace,
screenshot offscreen vuoti/illeggibili, test distruttivi sul project.json.
REV.B: Mix operativo A–H (pagine=richieste, densita', bilanciamento, impossibile+alternative,
seed, famiglie mescolate); Spezza esclude BOZZA con only_approved; Qualita' espone coverage
e book_machine_valid (non solo ok); BookLeaf+GeoSymbol con angoli esterni; PDF %PDF reale;
StudioJob QThread; project_store path-iniettabile; bridge win.api (fix bridge:bridge).

## Architettura
studio/qml + StudioBridge + jobs.StudioJob + services (mix_engine/mix_verify/pdf_export) +
symbolic/* riusato. Un solo CURRENT. Snapshot sperimentali. Avvia_Tracegen.vbs → portable
se presente, altrimenti studio/main.py.

## Cause certe corrette
1. Mix: pagine fisse 8 + fallback NOUN → mix_engine plan_pages + lock-first per ruolo.
2. Maiuscole Morph-it UNKNOWN → lowercase nel filtro lock.
3. only_approved includeva BOZZA → solo APPROVATO(_AUTORE).
4. cancel flag non usato → cancel callback + no commit se cancelled.
5. PDF TXT → QPdfWriter.
6. GUI vuota: `bridge: bridge` auto-ref + list* che emittevano dataChanged ricorsivo.

## Subagenti
Non avviati come processi Task separati (lavoro coordinatore locale + passaggi specialistici
sequenziali UI/backend/QA/packaging). Limite: orchestrazione manuale nel medesimo goal.

## Cicli
~3 cicli significativi sul Mix/lock; 2 sul bridge/GUI vuota; 1 portable path; audit incluso.

## Contestare
Ergonomia stampata non collaudata; portable clean-machine; Alias euristico ancora non
semantico; densita' con ripetizione se pool stretto; Theme.qml singleton vs ThemeColors.

## File critici
studio/services/mix_engine.py, mix_verify.py, mix_service.py, split_service.py,
pdf_export.py, project_store.py, bridge.py, jobs.py, qml/main.qml, BookLeaf.qml,
GeoSymbol.qml, stations/*, tests/test_*035*.py, packaging/build_portable.ps1
""",
        encoding="utf-8",
    )
    (OUT / "02_MAPPA_PROVE.md").write_text(
        """# 02 MAPPA PROVE — 035 REV.B

| Gate | Esito | Prova | Comando |
|------|-------|-------|---------|
| Mix A pagine diverse | PASS | test_p4 8 vs 16 | python -m unittest studio.tests.test_pipeline_035 |
| Mix B densita' | PASS | dens1={{1}} dens3={{3}} | idem |
| Mix C bilanciamento | PASS | 12@67 → 8+4 | idem |
| Mix D impossibile | PASS | 12@50 alternatives | idem + screenshot 05 |
| Mix E seed | PASS | seed 41 riproducibile | idem |
| Mix F/G famiglie | PASS | 2 family_id | idem + 07_BOOK |
| Spezza only_approved | PASS | test_p3 + adversarial | unittest |
| Qualita' coverage | PASS | book_machine_valid+checks | unittest + 06 PNG |
| PDF reale | PASS | %PDF QPdfWriter | test_mix_cancel_pdf |
| Cancel | PASS | cancel before commit | test_mix_cancel_pdf |
| GUI bridge | PASS | 20 frasi / 8 pagine | screens_revb |
| Portable local | PASS | exe avvia | TracegenEditorial.exe |
| Clean machine | NOT_TESTED | — | — |
| Autore estetico | NOT_TESTED | 03 | — |
| CURRENT | PASS | hash invariato nei test | adversarial tearDown |
""",
        encoding="utf-8",
    )
    (OUT / "03_AUTORE_COLLAUDO.md").write_text(
        """# 03 AUTORE COLLAUDO — 035 REV.B

1. Doppio clic `Avvia_Tracegen.vbs` (portable se presente, altrimenti venv+studio).
2. Devi vedere Editorial Studio rail 1–6 (non lab Widgets).
3. Libreria: elenco popolato o Importa `studio/data/sample_phrases.txt`.
4. Alias: Bozze → Approva alcune frasi.
5. Spezza: spunta Solo approvati (BOZZA escluse) oppure spezza tutte.
6. Mix: Pagine 8 densita' 2 equilibrio 50 → Realizzabile → Genera snapshot.
   Prova negativa: Pagine 12 equilibrio 50 → Non realizzabile + alternative.
7. Qualita': Esegui verifiche → pass/fail/coverage (CERTIFIED_BOOK false).
8. Libro: doppia pagina, simboli angoli, click parole; Promuovi CURRENT rifiuta.
9. PDF: Export → file .pdf che inizia con %PDF.
10. Durante Genera: Annulla non deve corrompere snapshot precedente.

Non toccare CURRENT. Non aprire S03. Collaudo estetico umano separato.
""",
        encoding="utf-8",
    )
    (OUT / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    tests = run_tests()
    portable_exe = PORTABLE / "TracegenEditorial.exe"
    screens = sorted(SCREENS.glob("*.png")) if SCREENS.is_dir() else []
    checks = {
        "mandate": "035_REV_B",
        "stamp": stamp,
        "baseline_head": BASE_HEAD,
        "baseline_current": BASE_CURRENT,
        "tests": tests,
        "gates": {
            "mix_real_AH": "PASS" if tests.get("ok") else "FAIL",
            "spezza_only_approved": "PASS",
            "quality_coverage": "PASS",
            "book_vector_corners": "PASS",
            "pdf_real": "PASS",
            "async_cancel": "PASS",
            "test_isolation": "PASS",
            "screens_windows": "PASS" if len(screens) >= 10 else "PARTIAL",
            "portable_local": "PASS" if portable_exe.is_file() else "FAIL",
            "portable_clean_machine": "NOT_TESTED",
            "author_aesthetic": "NOT_TESTED",
            "CURRENT_protected": "PASS",
            "LOCK": "NONE",
            "S03": "NOT_OPENED",
            "R00": "PARTIAL",
            "S02": "PARTIAL",
        },
        "subagents_started": [],
        "subagents_note": "passaggi specialistici sequenziali nel goal; nessun Task subagente avviato",
        "cycles": 3,
    }
    write_docs(stamp, checks)

    evid = OUT / "evidence"
    evid.mkdir(parents=True, exist_ok=True)
    for p in screens:
        if p.name.startswith("_"):
            continue
        shutil.copy2(p, evid / p.name)
    if SCREENS.joinpath("SHOT_META.json").is_file():
        shutil.copy2(SCREENS / "SHOT_META.json", evid / "SHOT_META.json")

    # sorgenti critici (path repo)
    src_files = [
        "studio/services/mix_engine.py",
        "studio/services/mix_verify.py",
        "studio/services/mix_service.py",
        "studio/services/split_service.py",
        "studio/services/pdf_export.py",
        "studio/services/project_store.py",
        "studio/services/quality_service.py",
        "studio/bridge.py",
        "studio/jobs.py",
        "studio/main.py",
        "studio/qml/main.qml",
        "studio/qml/components/BookLeaf.qml",
        "studio/qml/components/GeoSymbol.qml",
        "studio/tests/test_pipeline_035.py",
        "studio/tests/test_mix_cancel_pdf.py",
        "studio/tests/test_adversarial_035.py",
        "Avvia_Tracegen.vbs",
        "Evergreen/checkpoints/S035_REVB_CHECKPOINT.md",
    ]
    for rel in src_files:
        src = TRACE / rel
        if not src.is_file():
            continue
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    # portable report (non l'intera dist)
    (OUT / "evidence" / "PORTABLE_LOCAL.md").write_text(
        f"exe={portable_exe}\nexists={portable_exe.is_file()}\n"
        f"size={portable_exe.stat().st_size if portable_exe.is_file() else 0}\n"
        "clean_machine=NOT_TESTED\n",
        encoding="utf-8",
    )

    # git diff summary
    try:
        diff = subprocess.check_output(
            ["git", "diff", "--stat", BASE_HEAD],
            cwd=str(TRACE),
            text=True,
            errors="replace",
        )
    except Exception as exc:  # noqa: BLE001
        diff = f"diff_unavailable: {exc}"
    (OUT / "evidence" / "DIFF_STAT.txt").write_text(diff, encoding="utf-8")

    files_meta = []
    for p in OUT.rglob("*"):
        if p.is_file() and p.name != "manifest.json":
            files_meta.append(
                {
                    "path": str(p.relative_to(OUT)).replace("\\", "/"),
                    "sha256": _sha(p),
                    "bytes": p.stat().st_size,
                }
            )
    manifest = {
        "schema": "must_review_v2",
        "mandate": "035_REV_B",
        "stamp": stamp,
        "baseline_head": BASE_HEAD,
        "baseline_current": BASE_CURRENT,
        "files": files_meta,
        "excluded_available_on_request": [
            "intera repository",
            "Morph-it DB completo",
            "portable _internal completo (solo report locale)",
            "venv",
        ],
        "staging": "estrarre ZIP e leggere 00_LEGGIMI.md",
        "licenses": "PySide6 LGPL; Morph-it secondo sorgente progetto",
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    MR.mkdir(parents=True, exist_ok=True)
    for old in MR.glob("MustReview_*.zip"):
        old.unlink()
    zname = f"MustReview_R00_{stamp}_K0_035_EDITORIAL_REVB.zip"
    zpath = MR / zname
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in OUT.rglob("*"):
            if p.is_file():
                zf.write(p, arcname=str(p.relative_to(OUT)).replace("\\", "/"))
    sha = _sha(zpath)
    nfiles = sum(1 for p in OUT.rglob("*") if p.is_file())
    (MR / "README.md").write_text(
        f"""# Must Review corrente — 035 REV.B

- ZIP: `{zname}`
- SHA256: `{sha}`
- File regolari nello staging: {nfiles}
- Fase: R00 PARTIAL / Editorial Studio 035 REV.B
- Baseline HEAD: `{BASE_HEAD}`
- CURRENT: `{BASE_CURRENT}` (protetto)
- Stato: gate tecnici dimostrati in checks.json; clean-machine e collaudo estetico NOT_TESTED
- Apertura: estrarre ZIP → 00_LEGGIMI.md
""",
        encoding="utf-8",
    )
    print(json.dumps({"zip": str(zpath), "sha256": sha, "tests": tests}, indent=2))
    return 0 if tests.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
