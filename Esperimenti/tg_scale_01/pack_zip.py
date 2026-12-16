"""Pacchetto Must Review TG-SCALE-01. Non tocca il progetto vivo."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "Esperimenti" / "tg_scale_01"
STAGE = PACK / "_zip_stage"
OUT_DIR = ROOT / "Must review"

COPIES = [
    (PACK / "ingresso" / "00_LEGGIMI.md", "00_LEGGIMI.md"),
    (PACK / "ingresso" / "01_HANDOVER_TEMP.md", "01_HANDOVER_TEMP.md"),
    (PACK / "ingresso" / "02_MAPPA_PROVE.md", "02_MAPPA_PROVE.md"),
    (PACK / "ingresso" / "03_AUTORE_COLLAUDO.md", "03_AUTORE_COLLAUDO.md"),
    (PACK / "DOMANDE_PER_GPT.md", "DOMANDE_PER_GPT.md"),
    (PACK / "evidence" / "funnel.json", "evidence/funnel.json"),
    (PACK / "evidence" / "libro_scale.png", "evidence/libro_scale.png"),
    (PACK / "job" / "snapshot.json", "evidence/snapshot.json"),
    (PACK / "job" / "families.json", "evidence/families.json"),
    (PACK / "job" / "page_manifest.json", "evidence/page_manifest.json"),
    (PACK / "job" / "Oracolo_TG_SCALE_01_DIAGNOSTICO.pdf", "evidence/Oracolo_TG_SCALE_01_DIAGNOSTICO.pdf"),
    (PACK / "pack" / "PACK_CONTRACT.json", "pack/PACK_CONTRACT.json"),
    (PACK / "pack" / "PACK_REQUEST_001.json", "pack/PACK_REQUEST_001.json"),
    (PACK / "pack" / "PACK_REQUEST_001.md", "pack/PACK_REQUEST_001.md"),
    (PACK / "pack" / "PACK_EXAMPLE.json", "pack/PACK_EXAMPLE.json"),
    (ROOT / "studio" / "services" / "scale_domain.py", "sources/studio/services/scale_domain.py"),
    (ROOT / "studio" / "services" / "scale_diagnostic.py", "sources/studio/services/scale_diagnostic.py"),
    (ROOT / "studio" / "services" / "alias_lot_journal.py", "sources/studio/services/alias_lot_journal.py"),
    (ROOT / "studio" / "services" / "book_service.py", "sources/studio/services/book_service.py"),
    (ROOT / "studio" / "tests" / "test_tg_scale_01.py", "sources/studio/tests/test_tg_scale_01.py"),
    (
        ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva" / "replay" / "render_diagnostic.py",
        "sources/replay/render_diagnostic.py",
    ),
]


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def _diff(dest: Path) -> None:
    tracked = [
        "studio/services/book_service.py",
        "Esperimenti/alias_b001_01/prova_positiva/replay/render_diagnostic.py",
    ]
    parts = []
    done = subprocess.run(
        ["git", "diff", "33dc69a1528ff3ae2f53f1fefa4f10f9fc521cb8", "--", *tracked],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    parts.append(done.stdout)
    for src, _rel in COPIES:
        if not str(src).endswith(".py"):
            continue
        if any(str(src).endswith(name.replace("/", "\\")) or str(src).endswith(name) for name in tracked):
            continue
        fresh = subprocess.run(
            ["git", "diff", "--no-index", "--", "NUL", str(src)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        parts.append(fresh.stdout or fresh.stderr)
    dest.write_text("\n".join(parts), encoding="utf-8")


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
    _diff(STAGE / "evidence" / "DIFF_TG_SCALE_01.txt")
    checks = {
        "phase": "TG-SCALE-01",
        "status": "PARTIAL",
        "book": "NOT_FINISHED",
        "admitted": 0,
        "tests_pass": 8,
        "tests_fail": 0,
        "doors_printed": 3,
        "paths": 81,
        "formal_pass": 24,
        "formal_fail": 0,
        "formal_unknown": 57,
        "width_10_printed": False,
        "pdf_sha256": "4e92c86bd662f8b1bdf14fb22a94a9a2b16784c08db3d2290e27aa8e45a6dec3",
        "live_project_sha256": "d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd",
        "current_promoted": False,
    }
    (STAGE / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    files = []
    for path in sorted(STAGE.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            files.append({"path": path.relative_to(STAGE).as_posix(), "sha256": _sha(path), "bytes": path.stat().st_size})
    manifest = {
        "schema": "tracegen_must_review_v2",
        "mandate": "TG-SCALE-01",
        "status": "PARTIAL",
        "baseline_commit": "33dc69a1528ff3ae2f53f1fefa4f10f9fc521cb8",
        "public_source": "https://github.com/Ozunn/tracegen",
        "files": files,
        "excluded": ["studio/data/project.json", "fogli png delle 100 pagine", "progetto vivo"],
    }
    (STAGE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_path = OUT_DIR / f"MustReview_TG_SCALE_01_{stamp}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(STAGE.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(STAGE).as_posix())
    print(zip_path.name)
    print(_sha(zip_path))
    print(sum(1 for info in zipfile.ZipFile(zip_path).infolist() if not info.is_dir()))
    shutil.rmtree(STAGE)


if __name__ == "__main__":
    main()
