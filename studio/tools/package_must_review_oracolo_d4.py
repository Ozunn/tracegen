"""Un solo ZIP Must Review per l'Oracolo D4."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MR = ROOT / "Must review"
ARCHIVE = ROOT / "Esperimenti" / "p001_corpus_chiuso" / "archivio_must_review"
LAB = ROOT / "Esperimenti" / "oracolo_d4"
PACK = LAB / "pacco_supervisore"

SOURCES = [
    "studio/services/oracle_d4.py",
    "studio/services/oracle_d4_print.py",
    "studio/services/oracle_d4_audit.py",
    "studio/services/oracle_d4_lang.py",
    "studio/tests/test_oracle_d4.py",
    "studio/tests/grab_oracle_d4.py",
    "studio/qml/components/OracleD4Panel.qml",
    "studio/qml/components/qmldir",
    "studio/qml/main.qml",
    "studio/bridge_fase7.py",
]

EVERGREEN = [
    "Evergreen/COMPONENT_REGISTRY.md",
    "Evergreen/COMPONENT_REGISTRY.json",
    "Evergreen/LMP/RESEARCH_LEDGER.md",
    "Evergreen/LMP/RESEARCH_LEDGER.jsonl",
    "Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md",
]


def _sha(path: Path) -> str:
    blob = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            blob.update(chunk)
    return blob.hexdigest().upper()


def _head() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "NON_LETTO"


def _checks() -> dict:
    return {
        "mandate": "ORACOLO_D4_100P",
        "certified": False,
        "definitive": False,
        "current_touched": False,
        "tests": {
            "command": "python -X utf8 -m pytest studio/tests/test_oracle_d4.py",
            "result": "5 passed",
            "gui": "python studio/tests/grab_oracle_d4.py",
            "replay": "python -X utf8 controlla_tracegen.py",
            "supervisor": "python -X utf8 verify_print.py",
        },
        "criteria": [
            {"id": "pages", "status": "PASS", "pages": 100},
            {"id": "entries_reread", "status": "PASS", "printed": 4200, "mismatches": 0},
            {"id": "formulations", "status": "PASS", "n": 2700000000, "enumerated": False},
            {"id": "roles", "status": "PASS", "reflection": 2160000000, "advice": 540000000},
            {"id": "words_band", "status": "PASS", "min": 316, "max": 325},
            {"id": "distinct_forms", "status": "NOT_DEMONSTRATED", "min": 94, "max": 132, "target": 300},
            {"id": "echoes", "status": "FAIL_EDITORIALE", "pairs": 5, "reachable_with_any_middle": 7500},
            {"id": "gui_blind_then_words", "status": "PASS", "theme": "scuro"},
            {"id": "larger_numbers", "status": "MISURATO", "font_pt": 9.75, "dictionary_pages": 68},
            {"id": "author_choice", "status": "STOP"},
        ],
    }


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"MustReview_ORACOLO_D4_{stamp}_HANDOVER.zip"
    stage = LAB / "_mr_build"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    for doc in (LAB / "mr").glob("*.md"):
        shutil.copy2(doc, stage / doc.name)
    (stage / "checks.json").write_text(json.dumps(_checks(), ensure_ascii=False, indent=2), encoding="utf-8")
    evidence = stage / "evidence"
    evidence.mkdir()
    for png in (LAB / "evidence").glob("oracolo_d4_*.png"):
        shutil.copy2(png, evidence / png.name)
    actions = LAB / "evidence" / "azioni.json"
    if actions.is_file():
        shutil.copy2(actions, evidence / actions.name)
    dialogue = LAB / "closure" / "DIALOGO_SUPERVISORE_D4.md"
    shutil.copy2(dialogue, evidence / dialogue.name)
    supervisor = stage / "replay" / "supervisore"
    supervisor.mkdir(parents=True)
    for item in (
        "verify_print.py",
        "dictionary.json",
        "page_manifest.json",
        "verification.json",
        "report_model.json",
        "README.md",
        "Oracolo_D4_100p_A5_DIAGNOSTICO.pdf",
    ):
        shutil.copy2(PACK / item, supervisor / item)
    pilot = stage / "replay" / "pilot"
    pilot.mkdir()
    for item in ("model.py", "banks.json", "report.json"):
        shutil.copy2(PACK / "pilot_15000" / item, pilot / item)
    trace = stage / "replay" / "tracegen"
    trace.mkdir()
    shutil.copy2(LAB / "replay" / "controlla_tracegen.py", trace / "controlla_tracegen.py")
    shutil.copy2(PACK / "dictionary.json", trace / "dictionary.json")
    shutil.copy2(LAB / "stampa" / "page_manifest.json", trace / "page_manifest.json")
    shutil.copy2(LAB / "stampa" / "Oracolo_D4_Tracegen_100p_A5.pdf", trace / "Oracolo_D4_Tracegen_100p_A5.pdf")
    src = stage / "sources"
    for rel in SOURCES:
        target = src / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, target)
    evergreen = stage / "evergreen"
    for rel in EVERGREEN:
        target = evergreen / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, target)
    files = [path for path in stage.rglob("*") if path.is_file()]
    manifest = {
        "schema": "must_review_v2",
        "mandate": "ORACOLO_D4_100P",
        "edition": "D4-100p-20261214",
        "baseline_head": _head(),
        "uncommitted": True,
        "certified": False,
        "definitive": False,
        "files": [
            {"path": path.relative_to(stage).as_posix(), "sha256": _sha(path), "bytes": path.stat().st_size}
            for path in sorted(files)
        ],
        "replay_tracegen": "python -X utf8 controlla_tracegen.py",
        "replay_supervisor": "python -X utf8 verify_print.py",
        "unittest": "python -X utf8 -m pytest studio/tests/test_oracle_d4.py",
        "excluded": ["pilot combinazioni_15000.csv", "probe pdf"],
        "license_note": "Frammenti AI_PROPOSED, non un corpus approvato. PyMuPDF serve solo alla rilettura.",
    }
    (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    MR.mkdir(exist_ok=True)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for old in MR.glob("*.zip"):
        shutil.move(str(old), str(ARCHIVE / old.name))
    out = MR / name
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(item for item in stage.rglob("*") if item.is_file()):
            archive.write(path, path.relative_to(stage).as_posix())
    digest = _sha(out)
    count = sum(1 for info in zipfile.ZipFile(out).infolist() if not info.is_dir())
    (MR / "README.md").write_text(
        "# Must Review ufficiale — Oracolo D4\n\n"
        f"- ZIP: `{name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- File nello ZIP: {count}\n"
        "- Stato: prova. Cento pagine stampate da Tracegen e rilette. "
        "Il senso non è chiuso. A, B, C, D1, D2, D3 e D4 non sono la regola. "
        "Nessun CURRENT.\n"
        "- Per rifare il controllo del foglio di Tracegen: "
        "`python -X utf8 controlla_tracegen.py` dentro `replay/tracegen`.\n"
        "- Per rifare il controllo del supervisore: "
        "`python -X utf8 verify_print.py` dentro `replay/supervisore`.\n",
        encoding="utf-8",
    )
    shutil.rmtree(stage)
    leftover = sorted(path.name for path in MR.iterdir())
    print(name)
    print(digest)
    print("files", count)
    print("must_review", leftover)
    if set(leftover) != {name, "README.md"}:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
