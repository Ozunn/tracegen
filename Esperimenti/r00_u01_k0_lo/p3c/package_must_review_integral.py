"""Must review addendum profilazione integrale."""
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
PY = ROOT / ".venv_tracegen" / "Scripts" / "python.exe"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    subprocess.run([str(PY), str(LAB / "lexmath" / "run_integral_addendum.py")], cwd=str(ROOT), check=False)
    subprocess.run([str(PY), str(LAB / "lexmath" / "tests_integral_addendum.py")], cwd=str(ROOT), check=False)
    subprocess.run([str(PY), str(ROOT / "app" / "tests" / "test_screenshots_integral.py")], cwd=str(ROOT), check=False)

    met = json.loads((LAB / "p3c" / "results" / "COMPLETENESS_METRICS_INTEGRAL.json").read_text(encoding="utf-8"))
    tests = json.loads((LAB / "p3c" / "results" / "TESTS_INTEGRAL_ADDENDUM.json").read_text(encoding="utf-8"))
    disc = json.loads((LAB / "p3c" / "results" / "DISCOVERY_CPSAT_INTEGRAL.json").read_text(encoding="utf-8"))
    audit = json.loads((LAB / "p3c" / "results" / "RESOURCE_AUDIT_INTEGRAL.json").read_text(encoding="utf-8"))

    MR.mkdir(exist_ok=True)
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()

    empty = LAB / "p3c" / "results" / "_empty_diff.txt"
    empty.write_text("", encoding="utf-8")
    paths = [
        "Esperimenti/r00_u01_k0_lo", "Evergreen", "AGENTS.md", "app",
        "Avvia_Tracegen.vbs", "Avvia_Tracegen.pyw",
        "requirements-desktop.txt", "requirements-solvers-027.txt", "docs",
    ]
    diff = subprocess.run(
        ["git", "diff", "baseline-pre-k0-030revb", "--"] + paths,
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    diff_text = diff.stdout or ""
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--"] + paths,
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
    )
    for rel in (untracked.stdout or "").splitlines():
        rel = rel.strip().replace("\\", "/")
        if not rel or "__pycache__" in rel or ".venv" in rel or rel.endswith(".sqlite") or "morph-it_048.txt" in rel:
            continue
        src = ROOT / rel
        if not src.exists() or src.stat().st_size > 5_000_000:
            continue
        dd = subprocess.run(
            ["git", "diff", "--no-index", "--", str(empty), str(src)],
            cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
        )
        if dd.stdout:
            diff_text += "\n" + dd.stdout.replace(str(empty), "/dev/null")
    try:
        empty.unlink(missing_ok=True)
    except OSError:
        pass

    zpath = MR / f"{NAME}.zip"
    primary = disc.get("primary_100x60") or {}
    readme = (
        f"{NAME}\n"
        "ADDENDUM — Profilazione integrale / scoperta matematica.\n"
        "INTEGRAL_PROFILING_CONTRACT permanente.\n"
        f"Candidati {met.get('candidates_n')} profilati {met.get('candidates_profiled_n')} "
        f"validati {met.get('candidates_validated_n')} letture {met.get('readings_n')}.\n"
        f"cura letture: {met.get('cura_multiple_readings_n')} {met.get('cura_sample_categories')}.\n"
        f"Scoperta 100x60: {primary.get('status')} "
        f"{(primary.get('counterexample') or {}).get('reason')} — no hardcode.\n"
        f"Test A-H PASS={tests.get('PASS')} FAIL={tests.get('FAIL')}.\n"
        f"T-PAS integrated={audit.get('T-PAS', {}).get('integrated')}.\n"
        "SINGLE_ACTIVE_BOOK. ALL_START. P3C primario. NO LOCK. NO Piano B.\n"
        "Riproduzione:\n"
        "  .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/lexmath/run_integral_addendum.py\n"
        "  .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/lexmath/tests_integral_addendum.py\n"
    )
    with tempfile.TemporaryDirectory() as td:
        staging = Path(td) / NAME
        staging.mkdir()
        (staging / "README_MUST_REVIEW.txt").write_text(readme, encoding="utf-8")
        for rel in paths:
            src = ROOT / rel
            if not src.exists():
                continue
            dst = staging / rel
            if src.is_file():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
            else:
                shutil.copytree(
                    src, dst, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(
                        "__pycache__", "*.pyc", ".venv*", "*.sqlite", "morph-it_048.txt", "original",
                    ),
                )
        (staging / "DIFF.patch").write_text(diff_text, encoding="utf-8", errors="replace")
        with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for f in staging.rglob("*"):
                if f.is_file():
                    zf.write(f, arcname=str(f.relative_to(staging)).replace("\\", "/"))

    digest = sha(zpath)
    with zipfile.ZipFile(zpath, "r") as zf:
        nfiles = len(zf.namelist())
    (MR / "MANIFEST_SHA256.txt").write_text(f"{digest}  {zpath.name}\nfiles={nfiles}\n", encoding="utf-8")
    (MR / "README.md").write_text(
        f"# Must review corrente\n\n"
        f"- File: `{zpath.name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- Files: {nfiles}\n"
        f"- Prompt: 030 REV.B + addendum profilazione integrale\n"
        f"- LOCK: no\n"
        f"- Profilati: {met.get('candidates_profiled_n')}/{met.get('candidates_n')}\n"
        f"- Test A-H: PASS={tests.get('PASS')} FAIL={tests.get('FAIL')}\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": zpath.name, "sha256": digest, "files": nfiles, "LOCK": False}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
