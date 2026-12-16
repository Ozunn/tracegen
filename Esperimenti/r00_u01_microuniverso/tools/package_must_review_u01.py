"""Must review U01 autosufficiente."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "Esperimenti" / "r00_u01_microuniverso"
MR = ROOT / "Must review"
STAMP = datetime.now().strftime("%Y%m%d_%H%M")
NAME = f"MustReview_R00_{STAMP}_U01_microuniverso"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    MR.mkdir(exist_ok=True)
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()

    empty = LAB / "results" / "_empty_for_diff.txt"
    empty.write_text("", encoding="utf-8")
    diff = subprocess.run(
        ["git", "diff", "baseline-pre-u01", "--", "Esperimenti/r00_u01_microuniverso", "Evergreen", "Piani/04_Produzione"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    diff_text = diff.stdout or ""
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--", "Esperimenti/r00_u01_microuniverso", "Evergreen"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    for rel in (untracked.stdout or "").splitlines():
        rel = rel.strip().replace("\\", "/")
        if not rel or "__pycache__" in rel or rel.endswith("_empty_for_diff.txt"):
            continue
        src = ROOT / rel
        if not src.exists() or src.stat().st_size > 3_000_000:
            continue
        d = subprocess.run(
            ["git", "diff", "--no-index", "--", str(empty), str(src)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        if d.stdout:
            diff_text += "\n" + d.stdout.replace(str(empty), "/dev/null")
    try:
        empty.unlink(missing_ok=True)
    except OSError:
        pass

    zpath = MR / f"{NAME}.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("changes.diff", diff_text or "# no diff\n")
        zf.writestr("BASELINE.txt", "tag=baseline-pre-u01\n" + subprocess.check_output(["git", "rev-parse", "baseline-pre-u01"], cwd=str(ROOT), text=True))
        for src, arc in [
            (ROOT / "Evergreen" / "CURRENT_STATUS.md", "Evergreen/CURRENT_STATUS.md"),
            (ROOT / "Evergreen" / "INCREMENTAL_UNIVERSES_PROTOCOL.md", "Evergreen/INCREMENTAL_UNIVERSES_PROTOCOL.md"),
            (ROOT / "Evergreen" / "MICRO_UNIVERSE_SPEC.md", "Evergreen/MICRO_UNIVERSE_SPEC.md"),
            (ROOT / "Evergreen" / "FORMAL_GUARANTEE_CONTRACT.md", "Evergreen/FORMAL_GUARANTEE_CONTRACT.md"),
            (ROOT / "Evergreen" / "CONCEPT_REPRESENTATION_SPEC.md", "Evergreen/CONCEPT_REPRESENTATION_SPEC.md"),
            (ROOT / "Evergreen" / "R00_ADDENDUM_RICERCA.md", "Evergreen/R00_ADDENDUM_RICERCA.md"),
            (ROOT / "Piani" / "04_Produzione" / "12_Checklist.md", "Piani/12_Checklist.md"),
        ]:
            if src.exists():
                zf.write(src, arc)
        for p in LAB.rglob("*"):
            if not p.is_file():
                continue
            if "__pycache__" in p.parts or p.suffix == ".pyc":
                continue
            if p.stat().st_size > 5_000_000:
                continue
            zf.write(p, f"r00_u01_microuniverso/{p.relative_to(LAB).as_posix()}")
        zf.writestr(
            "README_MUST_REVIEW.md",
            f"{NAME}\nU01 PARTIAL. NON LOCKED. STOP GPT.\n"
            "Riproduzione: cd r00_u01_microuniverso && python run_u01.py\n"
            "Aprire MICRO_BOOK_U01.html\n",
        )

    man = []
    with zipfile.ZipFile(zpath, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            man.append(f"{hashlib.sha256(zf.read(info.filename)).hexdigest()}  {info.filename}")
    with zipfile.ZipFile(zpath, "a") as zf:
        zf.writestr("MANIFEST_SHA256.txt", "\n".join(sorted(man)) + "\n")

    # smoke extract
    tmp = Path(tempfile.mkdtemp(prefix="u01_zip_", dir=str(ROOT / "Esperimenti")))
    smoke = {}
    try:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)
        lab = tmp / "r00_u01_microuniverso"
        p = subprocess.run(
            ["python", "run_u01.py"],
            cwd=str(lab),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        smoke = {"rc": p.returncode, "tail": (p.stdout or "")[-600:]}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    digest = sha(zpath)
    readme = (
        f"# Must review\n\n"
        f"- `{zpath.name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- Size: {zpath.stat().st_size} bytes\n"
        f"- Scope: R00-U01 MICRO-UNIVERSE 001\n"
        f"- Smoke run_u01 rc={smoke.get('rc')}\n"
        f"- U01 NON LOCKED. STOP supervisione GPT.\n"
    )
    (MR / "README.md").write_text(readme, encoding="utf-8")
    (LAB / "results" / "MUST_REVIEW_META.json").write_text(
        json.dumps({"zip": zpath.name, "sha256": digest, "bytes": zpath.stat().st_size, "smoke": smoke}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(readme)
    return 0 if smoke.get("rc") == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
