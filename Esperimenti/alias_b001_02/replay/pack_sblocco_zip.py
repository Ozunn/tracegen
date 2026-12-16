"""Pacchetto Must Review B001.02. Non tocca il progetto vivo."""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PACK = ROOT / "Esperimenti" / "alias_b001_02"
STAGE = PACK / "_zip_stage"
OUT_DIR = ROOT / "Must review"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review"

COPIES = [
    (PACK / "ingresso" / "00_LEGGIMI.md", "00_LEGGIMI.md"),
    (PACK / "ingresso" / "01_HANDOVER_TEMP.md", "01_HANDOVER_TEMP.md"),
    (PACK / "ingresso" / "02_MAPPA_PROVE.md", "02_MAPPA_PROVE.md"),
    (PACK / "ingresso" / "03_AUTORE_COLLAUDO.md", "03_AUTORE_COLLAUDO.md"),
    (PACK / "AUDIT_SBLOCCO.md", "evidence/AUDIT_SBLOCCO.md"),
    (PACK / "CHECKPOINT.md", "evidence/CHECKPOINT.md"),
    (PACK / "evidence" / "reserve_42.json", "evidence/reserve_42.json"),
    (PACK / "evidence" / "pdf_audit.json", "evidence/pdf_audit.json"),
    (PACK / "evidence" / "qualita_quattro_letture.png", "evidence/qualita_quattro_letture.png"),
    (PACK / "evidence" / "libro_anteprima.png", "evidence/libro_anteprima.png"),
    (ROOT / "Must review" / "COME_FUNZIONA_OGGI.md", "evidence/COME_FUNZIONA_OGGI.md"),
    (ROOT / "Must review" / "COME_FUNZIONA_OGGI.pdf", "evidence/COME_FUNZIONA_OGGI.pdf"),
    (
        ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva" / "evidence" / "Oracolo_B001_01_DIAGNOSTICO.pdf",
        "evidence/Oracolo_B001_01_DIAGNOSTICO.pdf",
    ),
    (
        ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva" / "evidence" / "snapshot_diagnostico.json",
        "evidence/snapshot_diagnostico.json",
    ),
    (PACK / "replay" / "test_contract.py", "replay/test_contract.py"),
    (PACK / "replay" / "test_argument_shape.py", "replay/test_argument_shape.py"),
    (PACK / "patch" / "porte_argument_shape.py", "patch/porte_argument_shape.py"),
    (PACK / "patch" / "porte_contract_evidence.py", "patch/porte_contract_evidence.py"),
    (PACK / "data" / "pilot.json", "data/pilot.json"),
    (PACK / "data" / "contract_evidence.json", "data/contract_evidence.json"),
    (PACK / "data" / "review_items.json", "data/review_items.json"),
    (PACK / "data" / "review_items.original.sha256", "data/review_items.original.sha256"),
]


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _sources() -> list[tuple[Path, str]]:
    names = [
        "alias_b001_diagnostic.py",
        "alias_b001_staging.py",
        "alias_b001_book_current.py",
        "alias_b001_quality_layers.py",
        "alias_b001_work_pool.py",
        "identity_pool.py",
        "book_service.py",
        "porte_argument_shape.py",
        "porte_contract_evidence.py",
        "oracle_porte_verify.py",
    ]
    rows = [
        (ROOT / "studio" / "services" / name, f"sources/studio/services/{name}")
        for name in names
    ]
    rows.append((
        ROOT / "studio" / "qml" / "stations" / "QualityPage.qml",
        "sources/studio/qml/stations/QualityPage.qml",
    ))
    rows.append((
        ROOT / "studio" / "tests" / "test_b001_02_integrate.py",
        "sources/studio/tests/test_b001_02_integrate.py",
    ))
    return rows


def _screens() -> list[tuple[Path, str]]:
    folder = ROOT / "Must review" / "schede_gui"
    return [
        (p, f"evidence/schede_gui/{p.name}")
        for p in sorted(folder.glob("*.png"))
    ]


def main() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    missing = []
    for src, rel in COPIES + _sources() + _screens():
        if not src.is_file():
            missing.append(str(src))
            continue
        dest = STAGE / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    if missing:
        raise SystemExit("MANCANTI\n" + "\n".join(missing))
    checks = {
        "phase": "B001.02",
        "status": "PARTIAL",
        "book": "NOT_FINISHED",
        "admitted": 0,
        "audit": "CONFERMATO",
        "tests": [
            {"id": "contract", "file": "replay/test_contract.py", "pass": 12, "fail": 0},
            {"id": "argument_shape", "file": "replay/test_argument_shape.py", "pass": 10, "fail": 0},
        ],
        "machine": {"FORMAL_PASS": 10, "FORMAL_FAIL": 0, "FORMAL_UNKNOWN": 10},
        "annotated_contract_pass": 20,
        "gpt": {"ACCEPT_PROPOSED": 16, "REVISE": 4, "revise_door": "D"},
        "author_decision": "ABSENT",
        "pdf_sha256": "d7b80186100c90188c30ae28ac1f69414c9fd7cb4bff79b94ac0f3a3c3573b0a",
        "snapshot_id": "21be9cfc849b41ae9b96717aaa7bd3d8",
        "live_project_sha256": "d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd",
        "reserve_42_imported_live": False,
        "current_promoted": False,
        "author_windows": "NOT_TESTED_THIS_PACK",
    }
    (STAGE / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    files = []
    for p in sorted(STAGE.rglob("*")):
        if p.is_file() and p.name != "manifest.json":
            files.append({
                "path": p.relative_to(STAGE).as_posix(),
                "sha256": _sha(p),
                "bytes": p.stat().st_size,
            })
    manifest = {
        "schema": "tracegen_must_review_v2",
        "mandate": "B001.02_SBLOCCO",
        "status": "PARTIAL",
        "baseline_commit": "33dc69a",
        "public_source": "https://github.com/Ozunn/tracegen",
        "files": files,
        "excluded": [
            "studio/data/project.json",
            ".venv_tracegen",
            "dizionari pesanti e archivio T-PAS",
            "zip precedente",
        ],
        "licenses": "T-PAS non e un prerequisito. Il deposito pubblico non include l'archivio completo.",
    }
    (STAGE / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_path = OUT_DIR / f"MustReview_B001_02_SBLOCCO_{stamp}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(STAGE.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(STAGE).as_posix())
    digest = _sha(zip_path)
    nfiles = sum(1 for info in zipfile.ZipFile(zip_path).infolist() if not info.is_dir())
    print(zip_path.name)
    print(digest)
    print(nfiles)
    shutil.rmtree(STAGE)


if __name__ == "__main__":
    main()
