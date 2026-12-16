"""Must review Prompt 031 LMP."""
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
    subprocess.run([str(PY), str(LAB / "lmp" / "run_g1_audit.py")], cwd=str(ROOT), check=False)
    subprocess.run([str(PY), str(LAB / "lmp" / "tests_lmp_031.py")], cwd=str(ROOT), check=False)
    # screenshots reuse integral harness lightly
    shot = ROOT / "app" / "tests" / "test_screenshots_integral.py"
    if shot.exists():
        subprocess.run([str(PY), str(shot)], cwd=str(ROOT), check=False)

    cov = json.loads((ROOT / "Evergreen" / "LMP" / "LMP_COVERAGE_REPORT.json").read_text(encoding="utf-8"))
    tests = json.loads((LAB / "p3c" / "results" / "TESTS_LMP_031.json").read_text(encoding="utf-8"))
    integ = json.loads((ROOT / "Evergreen" / "LMP" / "LMP_IMPORT_INTEGRITY.json").read_text(encoding="utf-8"))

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
        ["git", "diff", "baseline-pre-k0-031", "--"] + paths,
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
    readme = (
        f"{NAME}\nPROMPT 031 — LMP Lexical Mathematical Profiling.\n"
        "Evergreen/LMP originali importati (SPEC, FIELDS 173, SOURCES, README).\n"
        f"Integrity fields_n={integ.get('fields_n')} zip_match_expected={integ.get('zip_match_expected')}.\n"
        f"Resources={cov.get('resources_studied')} by_state={cov.get('resources_by_state')}.\n"
        f"Sheets={cov.get('candidates_with_sheet')}/{cov.get('candidates_n')}.\n"
        f"Gates={cov.get('gates')}.\n"
        f"Tests PASS={tests.get('PASS')} FAIL={tests.get('FAIL')}.\n"
        "G6 BLOCKED (all-start empty). NO LOCK. NO LMP auto-approve. NO new roadmap phase.\n"
        "Riproduzione:\n"
        "  .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/lmp/run_g1_audit.py\n"
        "  .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/lmp/tests_lmp_031.py\n"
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
                        "gf-rgl-20260403",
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
        f"- Prompt: 031 LMP\n"
        f"- LOCK: no\n"
        f"- LMP auto-approved: no\n"
        f"- Sheets: {cov.get('candidates_with_sheet')}/{cov.get('candidates_n')}\n"
        f"- Tests: PASS={tests.get('PASS')} FAIL={tests.get('FAIL')}\n",
        encoding="utf-8",
    )
    # dual content check: re-run capacity only
    subprocess.run([str(PY), str(LAB / "lmp" / "tests_lmp_031.py")], cwd=str(ROOT), check=False)
    tests2 = json.loads((LAB / "p3c" / "results" / "TESTS_LMP_031.json").read_text(encoding="utf-8"))
    dual = {"all_content_stable": tests.get("PASS") == tests2.get("PASS") and tests2.get("FAIL") == 0}
    (LAB / "p3c" / "results" / "DUAL_RUN_LMP_031.json").write_text(json.dumps(dual, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"zip": zpath.name, "sha256": digest, "files": nfiles, "dual": dual, "LOCK": False}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
