"""ZIP Must Review di REV.F. Nella cartella restano solo ZIP e README."""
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
    "studio/services/oracle_porte_context.py",
    "studio/services/oracle_porte_revf.py",
    "studio/services/oracle_porte_revf_check.py",
    "studio/services/oracle_porte_verify.py",
    "studio/services/oracle_porte_tpas.py",
    "studio/services/oracle_porte_revd.py",
    "studio/services/oracle_porte_revd_print.py",
    "studio/services/oracle_porte_grow.py",
    "studio/tests/test_oracle_porte_revf.py",
    "studio/qml/components/OraclePortePanel.qml",
]
EVERGREEN = [
    "Evergreen/COMPONENT_REGISTRY.md",
    "Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md",
    "Evergreen/LMP/RESEARCH_LEDGER.md",
]


def _sha(path: Path) -> str:
    blob = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            blob.update(chunk)
    return blob.hexdigest().upper()


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"MustReview_ORACOLO_PORTE_REVF_{stamp}_HANDOVER.zip"
    stage = LAB / "_mr_revf_build"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    for doc in (LAB / "mr_revf").glob("*.md"):
        shutil.copy2(doc, stage / doc.name)
    checks = {
        "mandate": "ORACOLO_PORTE_REVF",
        "certified": False,
        "definitive": False,
        "current_touched": False,
        "philosophy_certified": False,
        "pdf_extracted": False,
        "sizes": [42, 18, 29],
        "product": 21924,
        "distinct_texts": 21924,
        "semantic_pass": 0,
        "snapshot_sha256": "9b6097415fbbe79d88643771462cb256885a80725f03b4b3f251b401e606b180",
        "judgment_sha256": "d73099b2323345b57d96272b18d2b0ed9c262296ab2a43f592f4fadbbc773b59",
        "tests": "python -X utf8 -m pytest studio/tests/test_oracle_porte_revf.py",
        "gui": "python -X utf8 studio/tests/grab_oracle_porte.py",
        "replay": "python -X utf8 Esperimenti/oracolo_porte/replay/controlla_revf.py",
    }
    (stage / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")
    evidence = stage / "evidence"
    evidence.mkdir()
    for rel in (
        "serbatoio/porta_A_100.json",
        "serbatoio/porta_A_revf_verifica.json",
        "serbatoio/morfologia_revf.json",
        "evidence/porte_candidati.png",
    ):
        shutil.copy2(LAB / rel, evidence / Path(rel).name)
    replay = stage / "replay"
    replay.mkdir()
    shutil.copy2(LAB / "replay" / "controlla_revf.py", replay / "controlla_revf.py")
    book = LAB / "stampa" / "Oracolo_Porte_REVF_A5.pdf"
    if not book.is_file():
        print("manca il pdf")
        return 1
    shutil.copy2(book, replay / book.name)
    shutil.copy2(LAB / "stampa" / "revf_page_manifest.json", replay / "revf_page_manifest.json")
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
        "mandate": "ORACOLO_PORTE_REVF",
        "baseline_head": head,
        "uncommitted": True,
        "certified": False,
        "adopted": False,
        "tpas": "NON INCLUSO, CC BY-NC 4.0",
        "files": [
            {"path": path.relative_to(stage).as_posix(), "sha256": _sha(path), "bytes": path.stat().st_size}
            for path in sorted(files)
        ],
        "replay": "python -X utf8 Esperimenti/oracolo_porte/replay/controlla_revf.py",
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
        "# Must Review ufficiale — Porte REV.F\n\n"
        f"- ZIP: `{name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- File nello ZIP: {count}\n"
        "- Il foglio è dentro lo ZIP: `replay/Oracolo_Porte_REVF_A5.pdf`.\n"
        "- Stato: porta A rifatta dal serbatoio originale, non dal PDF. "
        "42 soggetti, 18 predicati, 29 oggetti. 21924 incroci rieseguiti, "
        "tutti formalmente possibili, nessuno con il senso verificato. "
        "Non è il libro. Nessun CURRENT.\n"
        "- Controllo completo, dal progetto: "
        "`python -X utf8 Esperimenti/oracolo_porte/replay/controlla_revf.py`.\n"
        "- Le schede T-PAS non sono nello ZIP.\n",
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
