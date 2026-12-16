"""Pacchetto Must Review TG-SCALE-04. Solo prove, non i sorgenti gia' su Git."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "Esperimenti" / "tg_scale_04"
STAGE = PACK / "_zip_stage"
OUT_DIR = ROOT / "Must review"
BASE = "bcc9b936198ec66c8ba3e633ec52dd7eedf0a23e"

COPIES = [
    (PACK / "ingresso" / "00_LEGGIMI.md", "00_LEGGIMI.md"),
    (PACK / "ingresso" / "01_HANDOVER_TEMP.md", "01_HANDOVER_TEMP.md"),
    (PACK / "ingresso" / "02_MAPPA_PROVE.md", "02_MAPPA_PROVE.md"),
    (PACK / "ingresso" / "03_AUTORE_COLLAUDO.md", "03_AUTORE_COLLAUDO.md"),
    (PACK / "DOMANDE_PER_GPT.md", "DOMANDE_PER_GPT.md"),
    (PACK / "evidence" / "FUNNEL_D02.json", "evidence/FUNNEL_D02.json"),
    (PACK / "evidence" / "SPLIT_YIELD.json", "evidence/SPLIT_YIELD.json"),
    (PACK / "evidence" / "STRUCTURE_INVENTORY.json", "evidence/STRUCTURE_INVENTORY.json"),
    (PACK / "evidence" / "UNKNOWN_REASONS.json", "evidence/UNKNOWN_REASONS.json"),
    (PACK / "evidence" / "D03_WITNESSES.jsonl", "evidence/D03_WITNESSES.jsonl"),
    (PACK / "evidence" / "PACK_REQUEST_004.json", "evidence/PACK_REQUEST_004.json"),
    (PACK / "evidence" / "libro_scale.png", "evidence/libro_scale.png"),
    (PACK / "job" / "snapshot.json", "evidence/snapshot.json"),
    (PACK / "job" / "families.json", "evidence/families.json"),
    (PACK / "job" / "page_manifest.json", "evidence/page_manifest.json"),
    (PACK / "job" / "Oracolo_TG_SCALE_04_DIAGNOSTICO.pdf", "evidence/Oracolo_TG_SCALE_04_DIAGNOSTICO.pdf"),
    (PACK / "oracle" / "split_reference.py", "replay/split_reference.py"),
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
        "phase": "TG-SCALE-04",
        "problem": "D02",
        "status": "PASS_GATE",
        "book": "NOT_FINISHED",
        "admitted": 0,
        "doors_printed": 15,
        "words_printed": 2147,
        "words_per_text_page": 29.82,
        "forms_mean_per_page": 21.25,
        "fragments": 694,
        "cuts_three_packs": 116098,
        "pack3_exact_cuts": 50508,
        "pdf_sha256": "9f0a505f00f065bacc7c5c3ea0674a716f4ea0d826d1f1edde667893f675a41a",
        "live_project_sha256": "d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd",
        "live_unchanged": True,
        "baseline": BASE,
        "commit": sha,
        "d03_opened": False,
    }
    (STAGE / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    files = sorted(path for path in STAGE.rglob("*") if path.is_file())
    manifest = {
        "schema": "tracegen_must_review_manifest_v2",
        "phase": "TG-SCALE-04",
        "created": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "baseline": BASE,
        "files": [{"path": path.relative_to(STAGE).as_posix(), "sha256": _sha(path)} for path in files],
    }
    (STAGE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive = OUT_DIR / f"MustReview_TG_SCALE_04_{stamp}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zipped:
        for path in sorted(path for path in STAGE.rglob("*") if path.is_file()):
            zipped.write(path, path.relative_to(STAGE).as_posix())
    print(archive.name, _sha(archive), len(manifest["files"]) + 1)
    shutil.rmtree(STAGE)


if __name__ == "__main__":
    main()
