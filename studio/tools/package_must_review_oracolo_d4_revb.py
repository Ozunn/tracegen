"""Un solo ZIP Must Review per D4 Rev.B."""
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
LAB = ROOT / "Esperimenti" / "oracolo_d4_revb"

SOURCES = [
    "studio/services/oracle_d4_revb.py",
    "studio/services/oracle_d4_revb_print.py",
    "studio/services/oracle_d4_revb_layout.py",
    "studio/services/oracle_d4_revb_cards.py",
    "studio/tests/test_oracle_d4_revb.py",
    "studio/tests/grab_oracle_d4_revb.py",
    "studio/qml/components/OracleD4RevBPanel.qml",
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


def _checks() -> dict:
    return {
        "mandate": "ORACOLO_D4_REVB",
        "certified": False,
        "definitive": False,
        "family_adopted": False,
        "current_touched": False,
        "tests": {"command": "python -X utf8 -m pytest studio/tests/test_oracle_d4_revb.py", "result": "3 passed"},
        "criteria": [
            {"id": "local_625", "status": "PASS", "reflection": 500, "advice": 125},
            {"id": "presuppone", "status": "CORRECTED", "replacement": "non obbliga a"},
            {"id": "pages", "status": "PASS", "pages": 100, "authored_letters": 5},
            {"id": "labeled_300", "status": "DOES_NOT_FIT"},
            {"id": "forms_2000", "status": "NOT_REACHED", "pilot": 129, "d4": 519},
            {"id": "gui", "status": "PASS"},
            {"id": "author_choice", "status": "STOP"},
        ],
    }


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"MustReview_ORACOLO_D4_REVB_{stamp}_HANDOVER.zip"
    stage = LAB / "_mr_build"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    for doc in (LAB / "mr").glob("*.md"):
        shutil.copy2(doc, stage / doc.name)
    (stage / "checks.json").write_text(json.dumps(_checks(), ensure_ascii=False, indent=2), encoding="utf-8")
    evidence = stage / "evidence"
    evidence.mkdir()
    for png in (LAB / "evidence").glob("revb_*.png"):
        shutil.copy2(png, evidence / png.name)
    actions = LAB / "evidence" / "azioni.json"
    if actions.is_file():
        shutil.copy2(actions, evidence / actions.name)
    shutil.copy2(LAB / "closure" / "DIALOGO_SUPERVISORE_REVB.md", evidence / "DIALOGO_SUPERVISORE_REVB.md")
    replay = stage / "replay"
    replay.mkdir()
    shutil.copy2(LAB / "replay" / "controlla_revb.py", replay / "controlla_revb.py")
    shutil.copy2(LAB / "pacco_supervisore" / "fragments.jsonl", replay / "fragments.jsonl")
    shutil.copy2(LAB / "stampa" / "Oracolo_D4_RevB_mappa_100p_A5.pdf", replay / "Oracolo_D4_RevB_mappa_100p_A5.pdf")
    shutil.copy2(LAB / "stampa" / "page_manifest.json", replay / "page_manifest.json")
    shutil.copy2(LAB / "stampa" / "layout_measure.json", replay / "layout_measure.json")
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
    try:
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        head = "NON_LETTO"
    manifest = {
        "schema": "must_review_v2",
        "mandate": "ORACOLO_D4_REVB",
        "baseline_head": head,
        "uncommitted": True,
        "certified": False,
        "family_adopted": False,
        "files": [
            {"path": path.relative_to(stage).as_posix(), "sha256": _sha(path), "bytes": path.stat().st_size}
            for path in sorted(files)
        ],
        "replay": "python -X utf8 controlla_revb.py",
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
        "# Must Review ufficiale — D4 Rev.B\n\n"
        f"- ZIP: `{name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- File nello ZIP: {count}\n"
        "- Stato: prova. Mappa di 100 pagine. Cinque famiglie scritte. "
        "La regola della famiglia non è adottata. Il D4 precedente resta. Nessun CURRENT.\n"
        "- Controllo: `python -X utf8 controlla_revb.py` dentro `replay`.\n",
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
