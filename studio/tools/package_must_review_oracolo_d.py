"""Un solo ZIP Must Review per il modello numerico D."""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MR = ROOT / "Must review"
ARCHIVE = ROOT / "Esperimenti" / "p001_corpus_chiuso" / "archivio_must_review"
LAB = ROOT / "Esperimenti" / "oracolo_numerico_d"
PACK = LAB / "pacco_supervisore"

SOURCES = [
    "studio/services/oracle_edition.py",
    "studio/services/oracle_scale.py",
    "studio/services/oracle_audit.py",
    "studio/services/oracle_print.py",
    "studio/tests/test_oracle_d.py",
    "studio/tests/grab_oracle_d.py",
    "studio/qml/components/OracleLabPanel.qml",
    "studio/qml/main.qml",
    "studio/bridge_fase7.py",
]


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _checks() -> dict:
    return {
        "mandate": "ORACOLO_NUMERICO_D",
        "certified": False,
        "definitive": False,
        "current_touched": False,
        "tests": {
            "command": "python -m unittest studio.tests.test_oracle_d",
            "result": "5 OK",
            "gui": "python studio/tests/grab_oracle_d.py",
        },
        "criteria": [
            {"id": "verify_utf8", "status": "PASS", "note": "python -X utf8 verify.py"},
            {"id": "verify_cp1252", "status": "FAIL_ATTESO", "note": "Path.read_text senza encoding, su Windows"},
            {"id": "d1_d3_printed", "status": "PASS", "keys": 1000, "intruders": 0, "missing": 0, "roles": "800/200"},
            {"id": "d1_pages", "status": "PASS", "pages": 43},
            {"id": "d3_pages", "status": "PASS", "pages": 22},
            {"id": "d2_counted", "status": "PASS", "pages_words": 26, "pages_chunks": 30, "lookups_words": 5, "printed_book": False},
            {"id": "scale_projection", "status": "PASS", "sizes": [5000, 10000, 15000], "corpus": "etichette", "full_pdf": False},
            {"id": "nonfactor_10007", "status": "DESCRITTO", "adopted": False},
            {"id": "target_100x300", "status": "NOT_DEMONSTRATED", "d1_widest_forms": 79, "d3_widest_forms": 13},
            {"id": "gui_blind_then_words", "status": "PASS", "theme": "scuro", "pdf": "carta chiara"},
            {"id": "author_choice", "status": "STOP", "note": "A, B, C, D1, D2, D3 non scelti"},
        ],
    }


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"MustReview_ORACOLO_D_{stamp}_HANDOVER.zip"
    stage = LAB / "_mr_build"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    for doc in (LAB / "mr").glob("*.md"):
        shutil.copy2(doc, stage / doc.name)
    (stage / "checks.json").write_text(json.dumps(_checks(), ensure_ascii=False, indent=2), encoding="utf-8")
    ev = stage / "evidence"
    ev.mkdir()
    for png in (LAB / "evidence").glob("oracolo_*.png"):
        shutil.copy2(png, ev / png.name)
    actions = LAB / "evidence" / "azioni.json"
    if actions.is_file():
        shutil.copy2(actions, ev / actions.name)
    dialogue = LAB / "closure" / "DIALOGO_SUPERVISORE_ORACOLO_D.md"
    shutil.copy2(dialogue, ev / dialogue.name)
    replay = stage / "replay"
    replay.mkdir()
    for item in (
        "verify.py",
        "decoder.json",
        "P001_symboli.csv",
        "REPORT.json",
        "Oracolo_D1_prototipo_A5.pdf",
        "Oracolo_D3_prototipo_A5.pdf",
    ):
        shutil.copy2(PACK / item, replay / item)
    printed = replay / "stampa"
    printed.mkdir()
    for pdf in (LAB / "stampa").glob("*.pdf"):
        shutil.copy2(pdf, printed / pdf.name)
    src = stage / "sources"
    for rel in SOURCES:
        target = src / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, target)
    files = [p for p in stage.rglob("*") if p.is_file()]
    manifest = {
        "schema": "must_review_v2",
        "mandate": "ORACOLO_NUMERICO_D",
        "edition": "P001-D-20261214",
        "certified": False,
        "definitive": False,
        "files": [
            {"path": str(p.relative_to(stage)).replace("\\", "/"), "sha256": _sha(p), "bytes": p.stat().st_size}
            for p in sorted(files)
        ],
        "replay": "python -X utf8 verify.py",
        "unittest": "python -m unittest studio.tests.test_oracle_d",
    }
    (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    MR.mkdir(exist_ok=True)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for old in MR.glob("*.zip"):
        shutil.move(str(old), str(ARCHIVE / old.name))
    out = MR / name
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(p for p in stage.rglob("*") if p.is_file()):
            zf.write(path, path.relative_to(stage).as_posix())
    digest = _sha(out)
    count = sum(1 for info in zipfile.ZipFile(out).infolist() if not info.is_dir())
    (MR / "README.md").write_text(
        "# Must Review ufficiale — modello numerico D\n\n"
        f"- ZIP: `{name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- File nello ZIP: {count}\n"
        "- Stato: esperimento. D1 e D3 stampati e riletti. D2 solo contato. "
        "A, B e C restano prove. Nessuna regola. Nessun CURRENT. STOP per la scelta dell'autore.\n"
        "- Per rifare il controllo del supervisore: `python -X utf8 verify.py` dentro replay.\n",
        encoding="utf-8",
    )
    shutil.rmtree(stage)
    leftover = sorted(p.name for p in MR.iterdir())
    print(name)
    print(digest)
    print("files", count)
    print("must_review", leftover)
    if set(leftover) != {name, "README.md"}:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
