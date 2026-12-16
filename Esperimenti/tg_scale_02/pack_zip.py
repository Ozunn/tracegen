"""Pacchetto Must Review TG-SCALE-02. Non tocca il progetto vivo."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "Esperimenti" / "tg_scale_02"
STAGE = PACK / "_zip_stage"
OUT_DIR = ROOT / "Must review"
BASE = "07f133918cb7cedd8bae189ceaf01d95d6dce44a"

COPIES = [
    (PACK / "ingresso" / "00_LEGGIMI.md", "00_LEGGIMI.md"),
    (PACK / "ingresso" / "01_HANDOVER_TEMP.md", "01_HANDOVER_TEMP.md"),
    (PACK / "ingresso" / "02_MAPPA_PROVE.md", "02_MAPPA_PROVE.md"),
    (PACK / "ingresso" / "03_AUTORE_COLLAUDO.md", "03_AUTORE_COLLAUDO.md"),
    (PACK / "DOMANDE_PER_GPT.md", "DOMANDE_PER_GPT.md"),
    (PACK / "evidence" / "misure.json", "evidence/misure.json"),
    (PACK / "evidence" / "scala_larga.json", "evidence/scala_larga.json"),
    (PACK / "evidence" / "campione_gpt.md", "evidence/campione_gpt.md"),
    (PACK / "evidence" / "libro_scale.png", "evidence/libro_scale.png"),
    (PACK / "job" / "snapshot.json", "evidence/snapshot.json"),
    (PACK / "job" / "families.json", "evidence/families.json"),
    (PACK / "job" / "page_manifest.json", "evidence/page_manifest.json"),
    (PACK / "job" / "Oracolo_TG_SCALE_02_DIAGNOSTICO.pdf", "evidence/Oracolo_TG_SCALE_02_DIAGNOSTICO.pdf"),
    (PACK / "pack" / "PACK_REQUEST_002.md", "pack/PACK_REQUEST_002.md"),
    (PACK / "pack" / "PACK_REQUEST_002.json", "pack/PACK_REQUEST_002.json"),
    (ROOT / "studio" / "services" / "porte_argument_shape.py", "sources/studio/services/porte_argument_shape.py"),
    (ROOT / "studio" / "services" / "porte_verb_reading.py", "sources/studio/services/porte_verb_reading.py"),
    (ROOT / "studio" / "services" / "oracle_porte_verify.py", "sources/studio/services/oracle_porte_verify.py"),
    (ROOT / "studio" / "services" / "scale_domain.py", "sources/studio/services/scale_domain.py"),
    (ROOT / "studio" / "services" / "scale_measures.py", "sources/studio/services/scale_measures.py"),
    (ROOT / "studio" / "services" / "scale_search.py", "sources/studio/services/scale_search.py"),
    (ROOT / "studio" / "services" / "scale_diagnostic.py", "sources/studio/services/scale_diagnostic.py"),
    (ROOT / "studio" / "services" / "scale_job_check.py", "sources/studio/services/scale_job_check.py"),
    (ROOT / "studio" / "services" / "pack_intake.py", "sources/studio/services/pack_intake.py"),
    (ROOT / "studio" / "tests" / "test_tg_scale_02.py", "sources/studio/tests/test_tg_scale_02.py"),
    (PACK / "run_scale.py", "replay/run_scale.py"),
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
    diff = subprocess.run(
        ["git", "diff", BASE, "--", "studio/services/oracle_porte_verify.py", "studio/services/book_service.py", "studio/services/scale_domain.py", "studio/services/scale_diagnostic.py"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    (STAGE / "evidence" / "DIFF_TG_SCALE_02.txt").write_text(diff.stdout, encoding="utf-8")
    checks = {
        "phase": "TG-SCALE-02",
        "status": "PARTIAL",
        "book": "NOT_FINISHED",
        "admitted": 0,
        "tests_pass": 9,
        "doors_printed": 6,
        "words_printed": 905,
        "words_per_text_page": 12.57,
        "forms_mean_per_page": 9.24,
        "pack_sha256": "3fe1098830ae30cd21d907f567c298d62e544cc30a55691f9e30865fec72cc0b",
        "pdf_sha256": "dbc4912e0db4b9e6b82b51d6edfb1c0f9c6243dca2b9912945fff45bb4b449f3",
        "live_project_sha256": "d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd",
        "live_unchanged": True,
        "current_promoted": False,
        "imported_live": False,
    }
    (STAGE / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    files = []
    for path in sorted(STAGE.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            files.append({"path": path.relative_to(STAGE).as_posix(), "sha256": _sha(path), "bytes": path.stat().st_size})
    manifest = {
        "schema": "tracegen_must_review_v2",
        "mandate": "TG-SCALE-02",
        "status": "PARTIAL",
        "baseline_commit": BASE,
        "public_source": "https://github.com/Ozunn/tracegen",
        "files": files,
        "excluded": ["studio/data/project.json", "fogli png delle 100 pagine"],
    }
    (STAGE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_path = OUT_DIR / f"MustReview_TG_SCALE_02_{stamp}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(STAGE.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(STAGE).as_posix())
    print(zip_path.name)
    print(_sha(zip_path))
    print(sum(1 for info in zipfile.ZipFile(zip_path).infolist() if not info.is_dir()))
    shutil.rmtree(STAGE)


if __name__ == "__main__":
    raise SystemExit(main())
