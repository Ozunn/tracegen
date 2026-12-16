"""Must review K0.5 PROMPT 018."""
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
LAB = ROOT / "Esperimenti" / "r00_u01_k0_lo"
MR = ROOT / "Must review"
STAMP = datetime.now().strftime("%Y%m%d_%H%M")
NAME = f"MustReview_R00_{STAMP}_K0"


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
    empty = LAB / "results" / "_empty_diff.txt"
    empty.write_text("", encoding="utf-8")
    diff = subprocess.run(
        ["git", "diff", "baseline-pre-k0-018", "--", "Esperimenti/r00_u01_k0_lo", "Evergreen", "Piani/04_Produzione"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    diff_text = diff.stdout or ""
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--", "Esperimenti/r00_u01_k0_lo", "Evergreen"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
    )
    for rel in (untracked.stdout or "").splitlines():
        rel = rel.strip().replace("\\", "/")
        if not rel or "__pycache__" in rel or rel.endswith("_empty_diff.txt"):
            continue
        src = ROOT / rel
        if not src.exists() or src.stat().st_size > 3_000_000:
            continue
        d = subprocess.run(
            ["git", "diff", "--no-index", "--", str(empty), str(src)],
            cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
        )
        if d.stdout:
            diff_text += "\n" + d.stdout.replace(str(empty), "/dev/null")
    try:
        empty.unlink(missing_ok=True)
    except OSError:
        pass

    zpath = MR / f"{NAME}.zip"
    readme = (
        f"{NAME}\n"
        "K0.5 CERTIFICATE_PROPOSED. NON LOCKED. STOP GPT.\n"
        "PROMPT 018: M2 fisico, M3 prefissi, certificato canonico, dossier R_LOC.\n\n"
        "Riproduzione:\n"
        "cd r00_u01_k0_lo\n"
        "python mcheck/test_m2_m3_018.py\n"
        "python run_k0_018.py\n"
        "python tools/dual_run_018.py\n"
    )
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("changes.diff", diff_text or "# no diff\n")
        try:
            base = subprocess.check_output(["git", "rev-parse", "baseline-pre-k0-018"], cwd=str(ROOT), text=True)
        except subprocess.CalledProcessError:
            base = "missing\n"
        zf.writestr("BASELINE.txt", "tag=baseline-pre-k0-018\n" + base)
        for folder in [ROOT / "Evergreen" / "R00_U01_K0_LO"]:
            if folder.exists():
                for p in folder.rglob("*"):
                    if p.is_file():
                        zf.write(p, f"Evergreen/R00_U01_K0_LO/{p.relative_to(folder).as_posix()}")
        for src, arc in [
            (ROOT / "Evergreen" / "CURRENT_STATUS.md", "Evergreen/CURRENT_STATUS.md"),
            (ROOT / "Evergreen" / "EDITORIAL_POLICY.md", "Evergreen/EDITORIAL_POLICY.md"),
            (ROOT / "Evergreen" / "R00_ADDENDUM_RICERCA.md", "Evergreen/R00_ADDENDUM_RICERCA.md"),
            (ROOT / "Evergreen" / "FORMAL_GUARANTEE_CONTRACT.md", "Evergreen/FORMAL_GUARANTEE_CONTRACT.md"),
            (ROOT / "Evergreen" / "INCREMENTAL_UNIVERSES_PROTOCOL.md", "Evergreen/INCREMENTAL_UNIVERSES_PROTOCOL.md"),
            (ROOT / "Piani" / "04_Produzione" / "12_Checklist.md", "Piani/12_Checklist.md"),
        ]:
            if src.exists():
                zf.write(src, arc)
        for p in LAB.rglob("*"):
            if not p.is_file() or "__pycache__" in p.parts or p.suffix in {".pyc", ".zip"}:
                continue
            if p.stat().st_size > 5_000_000:
                continue
            zf.write(p, f"r00_u01_k0_lo/{p.relative_to(LAB).as_posix()}")
        zf.writestr("README_MUST_REVIEW.md", readme)

    man = []
    with zipfile.ZipFile(zpath, "r") as zf:
        for info in zf.infolist():
            if not info.is_dir():
                man.append(f"{hashlib.sha256(zf.read(info.filename)).hexdigest()}  {info.filename}")
    with zipfile.ZipFile(zpath, "a") as zf:
        zf.writestr("MANIFEST_SHA256.txt", "\n".join(sorted(man)) + "\n")

    tmp = Path(tempfile.mkdtemp(prefix="k018_zip_", dir=str(ROOT / "Esperimenti")))
    smoke = {}
    try:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)
        p = subprocess.run(
            ["python", "run_k0_018.py"],
            cwd=str(tmp / "r00_u01_k0_lo"),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=400,
        )
        smoke = {"rc": p.returncode, "tail": (p.stdout or "")[-800:], "err": (p.stderr or "")[-400:]}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    digest = sha(zpath)
    (MR / "README.md").write_text(
        f"# Must review\n\n- `{zpath.name}`\n- SHA256: `{digest}`\n- Size: {zpath.stat().st_size}\n"
        f"- Smoke `run_k0_018.py` rc={smoke.get('rc')}\n"
        f"- K0.5 CERTIFICATE_PROPOSED. NON LOCKED. STOP GPT.\n",
        encoding="utf-8",
    )
    (LAB / "results" / "MUST_REVIEW_META.json").write_text(
        json.dumps({"zip": zpath.name, "sha256": digest, "bytes": zpath.stat().st_size, "smoke": smoke}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": zpath.name, "sha256": digest, "smoke_rc": smoke.get("rc"), "err": smoke.get("err")}, indent=2))
    return 0 if smoke.get("rc") == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
