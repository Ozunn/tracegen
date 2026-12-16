"""ZIP Must Review di REV.E. Nella cartella restano solo ZIP e README."""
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
LAB = ROOT / "Esperimenti" / "oracolo_porte"
SOURCES = [
    "studio/services/oracle_porte.py",
    "studio/services/oracle_porte_print.py",
    "studio/services/oracle_porte_revd.py",
    "studio/services/oracle_porte_revd_print.py",
    "studio/services/oracle_porte_verify.py",
    "studio/services/oracle_porte_tpas.py",
    "studio/services/oracle_porte_select.py",
    "studio/services/oracle_porte_grow.py",
    "studio/tests/test_oracle_porte_revd.py",
    "studio/tests/test_oracle_porte.py",
    "studio/tests/grab_oracle_porte.py",
    "studio/qml/components/OraclePortePanel.qml",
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


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"MustReview_ORACOLO_PORTE_REVE_{stamp}_HANDOVER.zip"
    stage = LAB / "_mr_revd_build"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    for doc in (LAB / "mr_revd").glob("*.md"):
        shutil.copy2(doc, stage / doc.name)
    checks = {
        "mandate": "ORACOLO_PORTE_REVE",
        "certified": False,
        "definitive": False,
        "family_adopted": False,
        "current_touched": False,
        "philosophy_certified": False,
        "semantic_auto": False,
        "tests": {
            "command": "python -X utf8 -m pytest studio/tests/test_oracle_porte_revd.py",
            "result": "see pytest",
        },
        "gui": {
            "command": "python -X utf8 studio/tests/grab_oracle_porte.py",
            "result": "HIDDEN MATCH BOOK CANDIDATE",
        },
        "criteria": [
            {"id": "selector", "status": "MEASURED", "note": "un terzetto FAIL fa uscire un pezzo"},
            {"id": "door_b_object", "status": "MEASURED"},
            {"id": "door_a_100", "status": "MEASURED", "crossings": 1000000, "fail": 0},
            {"id": "fragment_words", "status": "PARTIAL", "pages": [443, 368, 280]},
            {"id": "forms_300", "status": "NOT_REACHED"},
            {"id": "ratio_80_20", "status": "NOT_CLAIMED", "advice_percent": 19.61},
            {"id": "philosophy", "status": "NOT_CERTIFIED"},
            {"id": "author_choice", "status": "STOP"},
        ],
    }
    (stage / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")
    evidence = stage / "evidence"
    evidence.mkdir()
    for png in (LAB / "evidence").glob("porte_*.png"):
        shutil.copy2(png, evidence / png.name)
    replay = stage / "replay"
    replay.mkdir()
    for extra in ("controlla_revd.py", "schede_minime.json", "rapporto_porte.json"):
        shutil.copy2(LAB / "replay" / extra, replay / extra)
    book = LAB / "stampa" / "Oracolo_Porte_REVE_A5.pdf"
    manifest_book = LAB / "stampa" / "revd_page_manifest.json"
    if not book.is_file() or not manifest_book.is_file():
        print("manca il pdf")
        return 1
    shutil.copy2(book, replay / "Oracolo_Porte_REVE_A5.pdf")
    shutil.copy2(manifest_book, replay / "revd_page_manifest.json")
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
        "mandate": "ORACOLO_PORTE_REVE",
        "baseline_head": head,
        "uncommitted": True,
        "certified": False,
        "adopted": False,
        "files": [
            {"path": path.relative_to(stage).as_posix(), "sha256": _sha(path), "bytes": path.stat().st_size}
            for path in sorted(files)
        ],
        "replay": "python -X utf8 controlla_revd.py",
    }
    (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    MR.mkdir(exist_ok=True)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for previous in list(MR.iterdir()):
        if previous.name == "README.md":
            continue
        shutil.move(str(previous), str(ARCHIVE / previous.name))
    out = MR / name
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(item for item in stage.rglob("*") if item.is_file()):
            archive.write(path, path.relative_to(stage).as_posix())
    digest = _sha(out)
    count = sum(1 for info in zipfile.ZipFile(out).infolist() if not info.is_dir())
    (MR / "README.md").write_text(
        "# Must Review ufficiale — Porte REV.E\n\n"
        f"- ZIP: `{name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- File nello ZIP: {count}\n"
        "- Il libro da leggere è dentro lo ZIP: `replay/Oracolo_Porte_REVE_A5.pdf`.\n"
        "- Stato: una porta arriva a 100 pezzi per simbolo. Un milione di incroci, zero errori formali. "
        "Pagine 29, 30 e 31: 443, 368 e 280 parole dei pezzi. "
        "I consigli sulle frasi accettate delle cinque porte piccole sono il 19,61%, non l'80/20. "
        "Il senso non è certificato. Non è la regola del libro. Nessun CURRENT.\n"
        "- Controllo: estrarre lo ZIP e lanciare `python -X utf8 controlla_revd.py` dentro `replay`.\n",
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
