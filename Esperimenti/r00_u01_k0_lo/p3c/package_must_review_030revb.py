"""Must review 030 REV.B — laboratorio lessicale-matematico."""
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
    subprocess.run([str(PY), str(LAB / "lexmath" / "dual_run_030revb.py")], cwd=str(ROOT), check=False)
    shot = ROOT / "app" / "tests" / "test_screenshots_030revb.py"
    if shot.exists():
        subprocess.run([str(PY), str(shot)], cwd=str(ROOT), check=False)

    dual = {}
    dp = LAB / "p3c" / "results" / "DUAL_RUN_030REVB.json"
    if dp.exists():
        dual = json.loads(dp.read_text(encoding="utf-8"))
    pre = {}
    pp = LAB / "p3c" / "results" / "PREFLIGHT_ALL_START_030REVB.json"
    if pp.exists():
        pre = json.loads(pp.read_text(encoding="utf-8"))
    tests = {}
    tp = LAB / "p3c" / "results" / "TESTS_030REVB.json"
    if tp.exists():
        tests = json.loads(tp.read_text(encoding="utf-8"))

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
    readme = (
        f"{NAME}\n"
        "PROMPT 030 REV.B — Motore matematico di profilazione lessicale.\n"
        "SINGLE_ACTIVE_BOOK · ALL_START_REQUIREMENT · MATHEMATICAL_PREFLIGHT · LEXICAL_MATHEMATICAL_PROFILES.\n"
        f"Preflight catalogo 029: survivors={pre.get('survivors')} match_gpt_zero={pre.get('match_gpt_zero')}.\n"
        "Joint 100x60: INFEASIBLE (all_start_core_empty) — solutore pagine non avviato.\n"
        "P3C primario; P3 universale sospeso; finestre NON adottate; Piano B NON attivato.\n"
        f"Test obbligatori PASS={tests.get('PASS')} FAIL={tests.get('FAIL')}.\n"
        f"Dual content stable: {dual.get('all_content_stable')}.\n"
        "NON LOCK. EDITORIAL PENDING. Nessuna promozione silenziosa del libro corrente.\n"
        "Riproduzione:\n"
        "  .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/lexmath/run_lab_030revb.py\n"
        "  .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/lexmath/joint_allstart_030revb.py\n"
        "  .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/lexmath/tests_030revb.py\n"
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
        f"- Prompt: 030 REV.B\n"
        f"- LOCK: no\n"
        f"- Preflight survivors: {pre.get('survivors')}\n"
        f"- Dual stable: {dual.get('all_content_stable')}\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": zpath.name, "sha256": digest, "files": nfiles, "LOCK": False}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
