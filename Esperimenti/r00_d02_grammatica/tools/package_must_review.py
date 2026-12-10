"""Crea unico ZIP Must review D02 + manifest SHA256 + diff."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "Esperimenti" / "r00_d02_grammatica"
D01 = ROOT / "Esperimenti" / "r00_d01_biblioteca"
MR = ROOT / "Must review"
STAMP = datetime.now().strftime("%Y%m%d_%H%M")
NAME = f"MustReview_R00_{STAMP}_D02_grammatica"
STAGE = ROOT / "Esperimenti" / "_must_review_stage_d02"


def add_tree(zf: zipfile.ZipFile, src: Path, arc_prefix: str) -> None:
    if not src.exists():
        return
    for p in src.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() == ".pyc" or "__pycache__" in p.parts:
            continue
        rel = p.relative_to(src).as_posix()
        zf.write(p, f"{arc_prefix}/{rel}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)

    diff_path = STAGE / "changes.diff"
    try:
        p = subprocess.run(
            [
                "git",
                "diff",
                "--",
                "Esperimenti/r00_d02_grammatica",
                "Esperimenti/r00_d01_biblioteca/Tracegen_core",
                "Esperimenti/r00_d01_biblioteca/EDITORIAL_DECISIONS.csv",
                "Evergreen",
                "Piani/04_Produzione/12_Checklist.md",
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
        )
        diff_text = p.stdout or ""
        untracked = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard", "--", "Esperimenti/r00_d02_grammatica"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        extra = untracked.stdout or ""
        if extra.strip():
            diff_text += "\n\n### UNTRACKED D02 FILES\n" + extra
        if not diff_text.strip():
            files = sorted(str(x.relative_to(ROOT)).replace("\\", "/") for x in LAB.rglob("*") if x.is_file())
            diff_text = "# FILE_LIST_D02\n" + "\n".join(files) + "\n"
        diff_path.write_text(diff_text, encoding="utf-8")
    except Exception as e:
        diff_path.write_text(f"# diff error: {e}\n", encoding="utf-8")

    zip_path = MR / f"{NAME}.zip"
    MR.mkdir(exist_ok=True)
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(diff_path, "changes.diff")
        mapping = [
            (ROOT / "Evergreen" / "CURRENT_STATUS.md", "Evergreen/CURRENT_STATUS.md"),
            (ROOT / "Evergreen" / "R00_ADDENDUM_RICERCA.md", "Evergreen/R00_ADDENDUM_RICERCA.md"),
            (ROOT / "Evergreen" / "EDITORIAL_POLICY.md", "Evergreen/EDITORIAL_POLICY.md"),
            (ROOT / "Evergreen" / "CONTRATTO_PRODOTTO.md", "Evergreen/CONTRATTO_PRODOTTO.md"),
            (ROOT / "Piani" / "04_Produzione" / "12_Checklist.md", "Piani/12_Checklist.md"),
            (D01 / "EDITORIAL_DECISIONS.csv", "EDITORIAL_DECISIONS.csv"),
            (D01 / "Tracegen_core" / "pipeline.py", "Tracegen_core/pipeline.py"),
            (D01 / "Tracegen_core" / "rights_gate.py", "Tracegen_core/rights_gate.py"),
            (D01 / "Tracegen_core" / "language_check.py", "Tracegen_core/language_check.py"),
            (D01 / "Tracegen_core" / "morph.py", "Tracegen_core/morph.py"),
        ]
        for src, arc in mapping:
            if src.exists():
                zf.write(src, arc)
        add_tree(zf, LAB, "r00_d02_grammatica")
        zf.writestr(
            "EXTERNAL_RESOURCES.txt",
            (
                "Morph-it! completo escluso dallo ZIP.\n"
                "Vedi r00_d02_grammatica/docs/MORPHIT_REPRO.md e results/MORPHIT_HASH.json\n"
                "GF binary: Esperimenti/r00_lingua/gf/core/gf.exe\n"
                "RGL: Esperimenti/r00_lingua/gf/rgl/gf-rgl-20260403/alltenses\n"
            ),
        )
        zf.writestr(
            "README_MUST_REVIEW.md",
            f"# Must review D02\n\nArchive: {NAME}.zip\nScope: R00-D02 grammatica formale italiana\nNon auto-approvato. STOP.\n",
        )

    # rewrite zip adding manifest of current members
    man_lines = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            data = zf.read(info.filename)
            man_lines.append(f"{hashlib.sha256(data).hexdigest()}  {info.filename}")
    man_body = "\n".join(sorted(man_lines)) + "\n"
    with zipfile.ZipFile(zip_path, "a") as zf:
        zf.writestr("MANIFEST_SHA256.txt", man_body)

    digest = sha256_file(zip_path)
    readme = (
        f"# Must review\n\n"
        f"- `{zip_path.name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- Size: {zip_path.stat().st_size} bytes\n"
        f"- Scope: R00-D02 grammatica formale italiana (GF RGL + G1)\n"
        f"- Solo ZIP corrente + README\n"
        f"- D02 NON auto-approvata. STOP supervisione GPT.\n"
    )
    (MR / "README.md").write_text(readme, encoding="utf-8")
    (LAB / "results" / "MUST_REVIEW_META.json").write_text(
        json.dumps({"zip": zip_path.name, "sha256": digest, "bytes": zip_path.stat().st_size}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(readme)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
