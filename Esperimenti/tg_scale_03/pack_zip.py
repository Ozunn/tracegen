"""Pacchetto Must Review TG-SCALE-03. Solo prove, non i sorgenti gia' su Git."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "Esperimenti" / "tg_scale_03"
STAGE = PACK / "_zip_stage"
OUT_DIR = ROOT / "Must review"
BASE = "84d27335f63e605d12f5f387d2e44d08990425ac"

COPIES = [
    (PACK / "ingresso" / "00_LEGGIMI.md", "00_LEGGIMI.md"),
    (PACK / "ingresso" / "01_HANDOVER_TEMP.md", "01_HANDOVER_TEMP.md"),
    (PACK / "ingresso" / "02_MAPPA_PROVE.md", "02_MAPPA_PROVE.md"),
    (PACK / "ingresso" / "03_AUTORE_COLLAUDO.md", "03_AUTORE_COLLAUDO.md"),
    (PACK / "evidence" / "geometria.json", "evidence/geometria.json"),
    (PACK / "evidence" / "libro_scale.png", "evidence/libro_scale.png"),
    (PACK / "job" / "snapshot.json", "evidence/snapshot.json"),
    (PACK / "job" / "families.json", "evidence/families.json"),
    (PACK / "job" / "page_manifest.json", "evidence/page_manifest.json"),
    (PACK / "job" / "Oracolo_TG_SCALE_03_DIAGNOSTICO.pdf", "evidence/Oracolo_TG_SCALE_03_DIAGNOSTICO.pdf"),
    (PACK / "fixture" / "LEGGIMI_FIXTURA.txt", "fixture/LEGGIMI_FIXTURA.txt"),
    (PACK / "fixture" / "20" / "fixture.pdf", "fixture/20_frammenti.pdf"),
    (PACK / "fixture" / "50" / "fixture.pdf", "fixture/50_frammenti.pdf"),
    (PACK / "fixture" / "80" / "fixture.pdf", "fixture/80_frammenti.pdf"),
    (PACK / "fixture" / "100" / "fixture.pdf", "fixture/100_frammenti.pdf"),
    (PACK / "prova_geometrica_50" / "fixture.pdf", "fixture/dominio_reale_50_NON_E_IL_LIBRO.pdf"),
    (PACK / "run_d01.py", "replay/run_d01.py"),
]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    for src, rel in COPIES:
        if not src.is_file():
            raise SystemExit("manca " + str(src))
        target = STAGE / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
    sha = head.stdout.strip()
    note = STAGE / "00_LEGGIMI.md"
    note.write_text(note.read_text(encoding="utf-8") + "\nCommit di questa consegna: `" + sha + "`.\n", encoding="utf-8")
    checks = {
        "phase": "TG-SCALE-03",
        "problem": "D01",
        "status": "PASS_CAPIENZA",
        "book": "NOT_FINISHED",
        "admitted": 0,
        "doors_printed": 4,
        "words_printed": 1370,
        "words_per_text_page": 19.03,
        "forms_mean_per_page": 11.89,
        "fragments": 430,
        "paths": [110000, 95000, 7500, 3000],
        "pdf_sha256": "40337592c1db580532971abd0371c6dac78c4d41d631af8c0fc3c1e97000763d",
        "live_project_sha256": "d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd",
        "live_unchanged": True,
        "pack_002_imported": False,
        "baseline": BASE,
        "commit": sha,
        "d02_opened": False,
    }
    (STAGE / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    files = sorted(path for path in STAGE.rglob("*") if path.is_file())
    manifest = {
        "schema": "tracegen_must_review_manifest_v2",
        "phase": "TG-SCALE-03",
        "created": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "files": [{"path": path.relative_to(STAGE).as_posix(), "sha256": _sha(path)} for path in files],
    }
    (STAGE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive = OUT_DIR / f"MustReview_TG_SCALE_03_{stamp}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zipped:
        for path in sorted(path for path in STAGE.rglob("*") if path.is_file()):
            zipped.write(path, path.relative_to(STAGE).as_posix())
    print(archive.name, _sha(archive), len(manifest["files"]) + 1)
    shutil.rmtree(STAGE)


if __name__ == "__main__":
    main()
