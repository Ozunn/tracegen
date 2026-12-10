"""Must review D02-B: ZIP + manifest + diff unificato reale."""
from __future__ import annotations

import hashlib
import json
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "Esperimenti" / "r00_d02_grammatica"
D01 = ROOT / "Esperimenti" / "r00_d01_biblioteca"
MR = ROOT / "Must review"
STAMP = datetime.now().strftime("%Y%m%d_%H%M")
NAME = f"MustReview_R00_{STAMP}_D02B_generalizzazione"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def real_diff() -> str:
    paths = [
        "Esperimenti/r00_d02_grammatica",
        "Esperimenti/r00_d01_biblioteca/Tracegen_core",
        "Esperimenti/r00_d01_biblioteca/EDITORIAL_DECISIONS.csv",
        "Evergreen",
        "Piani/04_Produzione/12_Checklist.md",
    ]
    chunks = []
    p = subprocess.run(
        ["git", "diff", "--", *paths],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    if p.stdout:
        chunks.append(p.stdout)
    # untracked: diff vs /dev/null style via git diff --no-index when possible
    u = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--", "Esperimenti/r00_d02_grammatica"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    for rel in (u.stdout or "").splitlines():
        rel = rel.strip()
        if not rel or "vendor/nltk_pkg" in rel.replace("\\", "/") or "__pycache__" in rel:
            continue
        fp = ROOT / rel
        if not fp.is_file() or fp.stat().st_size > 2_000_000:
            continue
        d = subprocess.run(
            ["git", "diff", "--no-index", "--", "/dev/null", rel],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        # Windows: /dev/null may fail; fallback NUL
        if d.returncode not in (0, 1) or not d.stdout:
            d = subprocess.run(
                ["git", "diff", "--no-index", "--", "NUL", rel],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
        if d.stdout:
            chunks.append(d.stdout)
    text = "\n".join(chunks).strip()
    if not text:
        # snapshot pre/post minimo: elenco + hash file nuovi
        lines = ["# FALLBACK_FILE_HASHES"]
        for pth in sorted(LAB.rglob("*")):
            if not pth.is_file():
                continue
            if "vendor/nltk_pkg" in str(pth) or "__pycache__" in pth.parts:
                continue
            if pth.stat().st_size > 1_500_000:
                continue
            lines.append(f"{sha256_file(pth)}  {pth.relative_to(ROOT).as_posix()}")
        return "\n".join(lines) + "\n"
    return text + "\n"


def add_tree(zf: zipfile.ZipFile, src: Path, arc: str) -> None:
    for p in src.rglob("*"):
        if not p.is_file():
            continue
        if "__pycache__" in p.parts or p.suffix == ".pyc":
            continue
        rel = p.relative_to(src).as_posix()
        if rel.startswith("vendor/nltk_pkg"):
            continue
        if p.stat().st_size > 5_000_000:
            continue
        zf.write(p, f"{arc}/{rel}")


def main() -> int:
    MR.mkdir(exist_ok=True)
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()
    diff = real_diff()
    zip_path = MR / f"{NAME}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("changes.diff", diff)
        mapping = [
            (ROOT / "Evergreen" / "CURRENT_STATUS.md", "Evergreen/CURRENT_STATUS.md"),
            (ROOT / "Evergreen" / "R00_ADDENDUM_RICERCA.md", "Evergreen/R00_ADDENDUM_RICERCA.md"),
            (ROOT / "Evergreen" / "EDITORIAL_POLICY.md", "Evergreen/EDITORIAL_POLICY.md"),
            (ROOT / "Evergreen" / "CONTRATTO_PRODOTTO.md", "Evergreen/CONTRATTO_PRODOTTO.md"),
            (ROOT / "Piani" / "04_Produzione" / "12_Checklist.md", "Piani/12_Checklist.md"),
            (D01 / "EDITORIAL_DECISIONS.csv", "EDITORIAL_DECISIONS.csv"),
            (D01 / "Tracegen_core" / "language_check.py", "Tracegen_core/language_check.py"),
            (D01 / "Tracegen_core" / "pipeline.py", "Tracegen_core/pipeline.py"),
            (D01 / "Tracegen_core" / "rights_gate.py", "Tracegen_core/rights_gate.py"),
            (D01 / "Tracegen_core" / "morph.py", "Tracegen_core/morph.py"),
        ]
        for src, arc in mapping:
            if src.exists():
                zf.write(src, arc)
        add_tree(zf, LAB, "r00_d02_grammatica")
        zf.writestr(
            "EXTERNAL_RESOURCES.txt",
            (
                "NLTK: pip install --target r00_d02_grammatica/vendor/nltk_pkg nltk==3.9.1\n"
                "Morph-it!: docs/MORPHIT_REPRO.md\n"
                "GF: Esperimenti/r00_lingua/gf/core/gf.exe + RGL alltenses\n"
            ),
        )
        zf.writestr("README_MUST_REVIEW.md", f"# {NAME}\nD02-B generalizzazione. NON auto-approvato.\n")

    man = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            man.append(f"{hashlib.sha256(zf.read(info.filename)).hexdigest()}  {info.filename}")
    with zipfile.ZipFile(zip_path, "a") as zf:
        zf.writestr("MANIFEST_SHA256.txt", "\n".join(sorted(man)) + "\n")

    digest = sha256_file(zip_path)
    readme = (
        f"# Must review\n\n"
        f"- `{zip_path.name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- Size: {zip_path.stat().st_size} bytes\n"
        f"- Scope: R00-D02-B generalizzazione grammaticale / G1 rigoroso\n"
        f"- Solo ZIP corrente + README\n"
        f"- D02-B NON auto-approvata. STOP supervisione GPT.\n"
    )
    (MR / "README.md").write_text(readme, encoding="utf-8")
    (LAB / "results_b" / "MUST_REVIEW_META.json").write_text(
        json.dumps({"zip": zip_path.name, "sha256": digest, "bytes": zip_path.stat().st_size, "diff_bytes": len(diff.encode())}, indent=2)
        + "\n",
        encoding="utf-8",
    )
    print(readme)
    print("diff_bytes", len(diff.encode()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
