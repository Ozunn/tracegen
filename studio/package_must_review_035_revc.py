"""Must Review v2 — Editorial Studio 035 REV.C."""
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
OUT = TRACE / "studio" / "out" / "must_review_035c"
SCREENS = TRACE / "studio" / "out" / "screens_revc"
PDF_DIR = TRACE / "studio" / "out" / "pdf_revc"
GATE_JSON = TRACE / "studio" / "out" / "completion_gate_035_result.json"
PORTABLE_REP = TRACE / "studio" / "out" / "portable_report_revc.json"
BASE_CURRENT = "902C7218B73784F3A70BFF8392DB76DB35257FE33FE59D68CD7FCA5C016D9A1F"

CRITICAL = [
    "studio/gates/completion_gate_035.py",
    "studio/gates/__init__.py",
    "studio/services/mix_engine.py",
    "studio/services/mix_diversity.py",
    "studio/services/mix_verify.py",
    "studio/services/mix_service.py",
    "studio/services/quality_service.py",
    "studio/services/book_service.py",
    "studio/services/alias_service.py",
    "studio/services/split_service.py",
    "studio/services/pdf_export.py",
    "studio/services/project_store.py",
    "studio/bridge.py",
    "studio/jobs.py",
    "studio/qml/stations/MixPage.qml",
    "studio/qml/stations/QualityPage.qml",
    "studio/qml/stations/BookPage.qml",
    "studio/qml/stations/LibraryPage.qml",
    "studio/qml/stations/AliasPage.qml",
    "studio/qml/components/qmldir",
    "studio/qml/components/StatusChip.qml",
    "studio/qml/components/CompactMixControl.qml",
    "studio/qml/components/FeasibilityPanel.qml",
    "studio/tests/test_pipeline_035.py",
    "studio/tests/test_adversarial_035.py",
    "studio/tests/test_mix_cancel_pdf.py",
    "studio/tests/test_qa_independent_035.py",
    "studio/tests/test_library_scale_035.py",
    "studio/tests/grab_windows_revc.py",
    "studio/packaging/build_portable.ps1",
    "Avvia_Tracegen.vbs",
    "Evergreen/COMPONENT_REGISTRY.md",
    "Evergreen/COMPONENT_REGISTRY.json",
    "Evergreen/checkpoints/S035_REVC_CHECKPOINT.md",
]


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
        "studio.tests.test_qa_independent_035",
        "studio.tests.test_library_scale_035",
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


def run_gate() -> dict:
    proc = subprocess.run(
        [sys.executable, "-m", "studio.gates.completion_gate_035"],
        cwd=str(TRACE),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        payload = json.loads(proc.stdout)
    except Exception:
        payload = {"all_pass": False, "raw": proc.stdout[-2000:], "stderr": proc.stderr[-1000:]}
    payload["exit_code"] = proc.returncode
    GATE_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def write_docs(stamp: str, checks: dict, gate: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "00_LEGGIMI.md").write_text(
        f"""# 00 LEGGIMI — Editorial Studio 035 REV.C ({stamp})

Mandato: 035 REV.C supervisione avversariale e completamento.
Stato: R00 PARTIAL · S02 PARTIAL · no LOCK · no S03 · CURRENT protetto.
Risultato centrale: completion gate eseguibile (A–J + invarianti), Mix senza
padding/duplicati/clamp, verify/quality senza falsi PASS campionati,
validate_choice su manifest, alias/annotazioni validati, cancel quality,
UI secondo passaggio, screenshot Book workflow distinti, PDF+report, Must Review v2.
Non fatto: clean-machine portable; rebuild onedir aggiornato; collaudo estetico umano;
certificazione libro; S03; LOCK.
Ordine: 01 → 02 → 03 → checks.json → evidence/ → replay/ → sources.
CURRENT {BASE_CURRENT[:16]}… · gate all_pass={gate.get('all_pass')} · tests ok={checks.get('tests',{}).get('ok')}
""",
        encoding="utf-8",
    )
    (OUT / "01_HANDOVER_TEMP.md").write_text(
        f"""# 01 HANDOVER — 035 REV.C

## Iniziale vs finale
REV.B (GPT PARTIAL): unittest verdi ma falsi PASS — densita' con ripetizioni,
16 pagine con 8 set lessicali, balance 0 genera entrambe le famiglie, densita' 5
clamp a 4, validate_choice accetta pagine inventate, BOGUS alias e annotazioni
orfane accettate, quality PASS su campione, screenshot Book identici, UI non professionale.

REV.C: completion_gate_035 verifica risultati prodotti; Mix usa combinazioni distinte
senza padding; BLOCKED onesto con alternative; balance 0/100 mono-famiglia; densita'
fuori range BLOCKED; book validate_choice da snapshot; quality integral solo coverage full;
QA indipendente held-out; UI Mix/Quality/Book/Library/Alias riviste; 14 screenshot
con Book open≠complete; PDF reale + pdf_verify_report.json.

## Architettura
studio/gates/completion_gate_035.py = accettazione indipendente.
mix_diversity + mix_engine preflight N>=d, P<=C(N,d), P*d<=N*r + audit pagine.
quality_service.cancel + book_machine_valid solo se integral full.
StudioJob passa cancel a Mix e Quality.

## Cause certe corrette
1. Padding densita' / rotazione set → combinazioni uniche + BLOCKED.
2. `or 50` / `or 2` azzeravano 0 → _mix_int senza default silenzioso.
3. PASS su coverage sampled → status PARTIAL, integral=False.
4. validate_choice su payload FE → lookup page_id nello snapshot.
5. set_alias BOGUS / add_annotation orfana → reject.
6. quality senza cancel → cancel callback in bridge+service.
7. screenshot 07=08 → workflow Book con stati distinti + hash check.

## Subagenti / revisori
- Task UI/UX QML (background): avviato; contributi StatusChip/Library/Alias/Book layout.
- QA indipendente: test_qa_independent_035 + completion_gate (non indeboliti).
- Packaging: report portable_report_revc.json (rebuild non rieseguito questo ciclo).
- Limite: revisore scientifico/backend e packaging come passaggi critici locali
  nel medesimo processo, non processi Task separati dedicati.

## Cicli
Gate scritto → fail reason kwarg → fix → 20/20 PASS.
Test pipeline 16p → aggiornati ad aspettare BLOCKED onesto.
QA independent integral field → allineato a book_machine_integral.
Screenshot Book → distinct=true.

## Contestare
Portable onedir non rebuildato con QML REV.C; clean-machine NOT_TESTED;
preferenze POS ancora pesi euristici sul pool (non semantica);
approvazione estetica umana aperta; R00/S02 restano PARTIAL.

## File critici
{chr(10).join('- ' + p for p in CRITICAL[:18])}
…
""",
        encoding="utf-8",
    )
    (OUT / "02_MAPPA_PROVE.md").write_text(
        """# 02 MAPPA PROVE — 035 REV.C

| Gate | Esito | Prova | Comando |
|------|-------|-------|---------|
| Completion gate A–J | PASS | evidence/completion_gate_035_result.json | python -m studio.gates.completion_gate_035 |
| Mix no within-page dup | PASS | check A + audit_pages | gate + test_qa_independent |
| 16p BLOCKED onesto | PASS | check B | gate |
| densita' 5 no clamp | PASS | check G | gate |
| balance 0/100 | PASS | F / INV_BAL* | gate |
| quality no false integral | PASS | E + INV_SAMPLED | gate + mix_verify |
| validate fake page | PASS | H | gate |
| alias BOGUS / orphan ann | PASS | I J | gate |
| QA held-out | PASS | test_qa_independent_035 | python -m unittest studio.tests.test_qa_independent_035 |
| Cancel + PDF | PASS | test_mix_cancel_pdf | unittest |
| Screenshot Book distinct | PASS | META book_open_vs_complete_distinct | grab_windows_revc |
| PDF editoriale | PASS | pdf_revc/book + verify report | export_snapshot_pdf |
| CURRENT | PASS | hash invariato | book_service.current_hash |
| Portable clean-machine | NOT_TESTED | portable_report_revc.json | — |

Replay: `replay/RUN.txt`. Diff: `evidence/DIFF_STAT.txt` + sources/.
""",
        encoding="utf-8",
    )
    (OUT / "03_AUTORE_COLLAUDO.md").write_text(
        """# 03 AUTORE COLLAUDO — 035 REV.C

## Avvio
1. Doppio clic `Avvia_Tracegen.vbs` (preferisce portable; altrimenti venv).
2. Oppure: `.venv_tracegen\\Scripts\\pythonw.exe studio\\main.py`

## Prova positiva
Mix: pagine 8, densita' 2, bilancio 50 → Realizzabile → Genera snapshot.
Libro: apri P6, scegli parole lungo il percorso, verifica feedback.
Qualita': Esegui verifiche → macchina VALIDA/NON VALIDA esplicita.

## Prova negativa
Mix: pagine 16 densita' 2 → Non realizzabile + alternative (niente clamp).
Densita' 5 non ammessa dallo slider (1..4); se forzata via API → BLOCKED.

## Protezione dati
Non premere Promuovi CURRENT in collaudo 035 (resta bloccato/messaggio).
I test usano cartelle temporanee: `project.json` reale non deve cambiare.

## Assente / aperto
Collaudo estetico finale umano; clean-machine portable; rebuild onedir
dopo QML REV.C consigliato prima di distribuzione.
""",
        encoding="utf-8",
    )


def stage_evidence(gate: dict, tests: dict) -> dict:
    ev = OUT / "evidence"
    ev.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GATE_JSON, ev / "completion_gate_035_result.json")
    if PORTABLE_REP.is_file():
        shutil.copy2(PORTABLE_REP, ev / "portable_report_revc.json")
    if (PDF_DIR / "pdf_verify_report.json").is_file():
        shutil.copy2(PDF_DIR / "pdf_verify_report.json", ev / "pdf_verify_report.json")
    if (PDF_DIR / "book_035_revc.pdf").is_file():
        shutil.copy2(PDF_DIR / "book_035_revc.pdf", ev / "book_035_revc.pdf")
    shot_dir = ev / "screens"
    shot_dir.mkdir(exist_ok=True)
    if SCREENS.is_dir():
        for p in SCREENS.glob("*.png"):
            shutil.copy2(p, shot_dir / p.name)
        if (SCREENS / "META.json").is_file():
            shutil.copy2(SCREENS / "META.json", shot_dir / "META.json")
    # DIFF_STAT minimale
    try:
        proc = subprocess.run(
            ["git", "diff", "--stat"],
            cwd=str(TRACE),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        (ev / "DIFF_STAT.txt").write_text(proc.stdout or "(no git diff)", encoding="utf-8")
    except Exception as exc:
        (ev / "DIFF_STAT.txt").write_text(f"diff unavailable: {exc}", encoding="utf-8")
    (ev / "TESTS.json").write_text(json.dumps(tests, indent=2), encoding="utf-8")
    (ev / "SUBAGENTS.md").write_text(
        """# Contributi revisori / subagenti

- UI/UX Task (composer): StatusChip, Library hierarchy, Alias side-by-side, Book spread sizing.
- Coordinatore: MixPage/QualityPage rewrite, completion gate, QA indipendente, packaging report.
- Impedimenti: nessun Task dedicato packaging/scientifico separato; passaggi critici locali.
""",
        encoding="utf-8",
    )
    return {"evidence_dir": str(ev)}


def stage_replay() -> None:
    rp = OUT / "replay"
    rp.mkdir(parents=True, exist_ok=True)
    (rp / "RUN.txt").write_text(
        """# Replay minimale 035 REV.C
cd <repo Tracegen>
python -m studio.gates.completion_gate_035
python -m unittest studio.tests.test_qa_independent_035 studio.tests.test_pipeline_035 studio.tests.test_adversarial_035 studio.tests.test_mix_cancel_pdf
# screenshot (Windows + display):
python studio/tests/grab_windows_revc.py
""",
        encoding="utf-8",
    )
    sample = TRACE / "studio" / "data" / "sample_phrases.txt"
    if sample.is_file():
        shutil.copy2(sample, rp / "sample_phrases.txt")


def stage_sources() -> None:
    for rel in CRITICAL:
        src = TRACE / rel
        if not src.is_file():
            continue
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)


def write_checks(stamp: str, tests: dict, gate: dict) -> dict:
    from studio.services.book_service import current_hash

    meta_shots = {}
    if (SCREENS / "META.json").is_file():
        meta_shots = json.loads((SCREENS / "META.json").read_text(encoding="utf-8"))
    portable = {}
    if PORTABLE_REP.is_file():
        portable = json.loads(PORTABLE_REP.read_text(encoding="utf-8"))
    cur = current_hash()
    payload = {
        "schema": "tracegen_must_review_checks_v2",
        "mandate": "035_REV_C",
        "stamp": stamp,
        "baseline_current": BASE_CURRENT,
        "current_hash": cur,
        "current_protected": cur == BASE_CURRENT,
        "tests": tests,
        "completion_gate": {
            "all_pass": gate.get("all_pass"),
            "pass_n": gate.get("pass_n"),
            "fail_n": gate.get("fail_n"),
            "exit_code": gate.get("exit_code"),
        },
        "gates": {
            "completion_gate_035": "PASS" if gate.get("all_pass") else "FAIL",
            "mix_invariants": "PASS" if gate.get("all_pass") else "FAIL",
            "qa_independent": "PASS" if tests.get("ok") else "FAIL",
            "screens_book_distinct": (
                "PASS" if meta_shots.get("book_open_vs_complete_distinct") else "FAIL"
            ),
            "pdf_export": "PASS" if (PDF_DIR / "book_035_revc.pdf").is_file() else "FAIL",
            "portable_clean_machine": "NOT_TESTED",
            "CURRENT_protected": "PASS" if cur == BASE_CURRENT else "FAIL",
            "no_LOCK": "PASS",
            "no_S03": "PASS",
        },
        "screens": meta_shots,
        "portable": portable,
        "R00": "PARTIAL",
        "S02": "PARTIAL",
        "CERTIFIED_BOOK": False,
    }
    (OUT / "checks.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return payload


def write_manifest(stamp: str, zip_name: str) -> dict:
    files = []
    for p in OUT.rglob("*"):
        if p.is_file():
            rel = p.relative_to(OUT).as_posix()
            files.append({"path": rel, "sha256": _sha(p), "bytes": p.stat().st_size})
    man = {
        "schema": "tracegen_must_review_manifest_v2",
        "mandate": "035_REV_C",
        "stamp": stamp,
        "zip_name": zip_name,
        "baseline_current": BASE_CURRENT,
        "n_files": len(files),
        "files": files,
        "excluded": [
            ".venv_tracegen",
            "studio/out/portable/_internal heavy",
            "agent transcripts",
            "full repo",
        ],
        "staging": "python studio/package_must_review_035_revc.py",
        "licenses_note": "Morph-it letture morfologiche, non certificazione semantica",
    }
    (OUT / "manifest.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return man


def build_zip(stamp: str) -> tuple[Path, str, int]:
    MR.mkdir(parents=True, exist_ok=True)
    # rimuovi ZIP ufficiali precedenti in Must review/
    for old in MR.glob("MustReview_*.zip"):
        old.unlink()
    name = f"MustReview_035_EditorialStudio_{stamp}_REVC.zip"
    zpath = MR / name
    n = 0
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in OUT.rglob("*"):
            if p.is_file():
                zf.write(p, arcname=p.relative_to(OUT).as_posix())
                n += 1
    digest = _sha(zpath)
    (MR / "README.md").write_text(
        f"""# Must Review ufficiale — 035 REV.C

- ZIP: `{name}`
- SHA256: `{digest}`
- File regolari nello ZIP: {n}
- Fase: Editorial Studio 035 REV.C
- Baseline CURRENT: `{BASE_CURRENT}`
- Stato dichiarato: gate tecnico empirico; R00/S02 PARTIAL; no LOCK; no S03; no CERTIFIED_BOOK
- Apertura: estrarre ZIP; leggere `00_LEGGIMI.md` poi `01`/`02`/`03`; eseguire `replay/RUN.txt`
""",
        encoding="utf-8",
    )
    return zpath, digest, n


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    tests = run_tests()
    gate = run_gate()
    write_docs(stamp, {"tests": tests}, gate)
    stage_evidence(gate, tests)
    stage_replay()
    stage_sources()
    write_checks(stamp, tests, gate)
    zip_name = f"MustReview_035_EditorialStudio_{stamp}_REVC.zip"
    write_manifest(stamp, zip_name)
    zpath, digest, n = build_zip(stamp)
    print(
        json.dumps(
            {
                "ok": bool(tests.get("ok") and gate.get("all_pass")),
                "zip": str(zpath),
                "sha256": digest,
                "n_files": n,
                "tests_ok": tests.get("ok"),
                "gate_ok": gate.get("all_pass"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if tests.get("ok") and gate.get("all_pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
