"""Un solo ZIP Must Review per le Porte."""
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
    "studio/services/oracle_porte_check.py",
    "studio/services/oracle_porte_print.py",
    "studio/tests/test_oracle_porte.py",
    "studio/tests/grab_oracle_porte.py",
    "studio/qml/components/OraclePortePanel.qml",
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


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"MustReview_ORACOLO_PORTE_{stamp}_HANDOVER.zip"
    stage = LAB / "_mr_build"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    for doc in (LAB / "mr").glob("*.md"):
        shutil.copy2(doc, stage / doc.name)
    checks = {
        "mandate": "ORACOLO_PORTE",
        "certified": False,
        "definitive": False,
        "family_adopted": False,
        "current_touched": False,
        "philosophy_certified": False,
        "tests": {"command": "python -X utf8 -m pytest studio/tests/test_oracle_porte.py", "result": "2 passed"},
        "gui": {"command": "python -X utf8 studio/tests/grab_oracle_porte.py", "result": "HIDDEN MATCH BOOK"},
        "criteria": [
            {"id": "one_sentence", "status": "PASS"},
            {"id": "readings", "status": "PASS", "value": 160, "advice": 32},
            {"id": "fixtures", "status": "PASS", "positive": 8, "negative": 8},
            {"id": "pages", "status": "PASS", "pages": 100, "authored_doors": 3},
            {"id": "forms_300", "status": "NOT_REACHED", "max_words": 13, "max_forms": 13},
            {"id": "semantic_auto", "status": "NOT_CLAIMED"},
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
    shutil.copy2(LAB / "replay" / "controlla_porte.py", replay / "controlla_porte.py")
    shutil.copy2(LAB / "frammenti.jsonl", replay / "frammenti.jsonl")
    shutil.copy2(LAB / "stampa" / "Oracolo_Porte_24_A5.pdf", replay / "Oracolo_Porte_24_A5.pdf")
    shutil.copy2(LAB / "stampa" / "page_manifest.json", replay / "page_manifest.json")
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
    book_pdf = LAB / "stampa" / "Oracolo_Porte_24_A5.pdf"
    book_name = "Oracolo_Porte_REVC_A5.pdf"
    if not book_pdf.is_file():
        print("manca il pdf del libro")
        return 1
    shutil.copy2(book_pdf, stage / book_name)
    files = [path for path in stage.rglob("*") if path.is_file()]
    try:
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        head = "NON_LETTO"
    manifest = {
        "schema": "must_review_v2",
        "mandate": "ORACOLO_PORTE",
        "baseline_head": head,
        "uncommitted": True,
        "certified": False,
        "family_adopted": False,
        "files": [
            {"path": path.relative_to(stage).as_posix(), "sha256": _sha(path), "bytes": path.stat().st_size}
            for path in sorted(files)
        ],
        "replay": "python -X utf8 controlla_porte.py",
    }
    (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    stray = MR / "Oracolo_delle_tracce_24_porte_A5.pdf"
    if stray.is_file():
        dest = LAB / "fonte_studiata"
        dest.mkdir(exist_ok=True)
        shutil.move(str(stray), str(dest / stray.name))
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
    shutil.copy2(book_pdf, MR / book_name)
    pdf_sha = _sha(MR / book_name)
    (MR / "README.md").write_text(
        "# Must Review ufficiale — Porte\n\n"
        f"- ZIP: `{name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- File nello ZIP: {count}\n"
        f"- Libro da leggere: `{book_name}`\n"
        f"- SHA256 del PDF: `{pdf_sha}`\n"
        "- Stato: prova REV.C. Una frase sola, temi nascosti, tre porte scritte, "
        "160 letture, 100 pagine. 300 forme a pagina non raggiunte. "
        "Non è la regola del libro. D4 e Famiglie restano. Nessun CURRENT.\n"
        "- Il PDF sta anche qui accanto, per leggerlo senza aprire lo ZIP. "
        "Dentro lo ZIP ha lo stesso nome, in cima.\n"
        "- Controllo: `python -X utf8 controlla_porte.py` dentro `replay`.\n",
        encoding="utf-8",
    )
    shutil.rmtree(stage)
    leftover = sorted(path.name for path in MR.iterdir())
    print(name)
    print(digest)
    print("files", count)
    print("must_review", leftover)
    if set(leftover) != {name, "README.md", book_name}:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
