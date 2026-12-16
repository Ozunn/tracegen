"""Must review 030."""
from __future__ import annotations

import hashlib
import json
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
    subprocess.run([str(PY), str(LAB / "p3c" / "run_lab_030.py")], cwd=str(ROOT), check=False)
    subprocess.run([str(PY), str(LAB / "p3c" / "dual_run_030.py")], cwd=str(ROOT), check=False)
    shot = ROOT / "app" / "tests" / "test_screenshots_029.py"
    if shot.exists():
        subprocess.run([str(PY), str(shot)], cwd=str(ROOT), check=False)

    dual = {}
    dp = LAB / "p3c" / "results" / "DUAL_RUN_030.json"
    if dp.exists():
        dual = json.loads(dp.read_text(encoding="utf-8"))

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
        ["git", "diff", "baseline-pre-k0-030", "--"] + paths,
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
        f"{NAME}\nPROMPT 030 — Sintesi editoriale / finestre / M_EXACT.\n"
        "All-start+cover INFEASIBLE (witness custodisce). M_EXACT=267 CP-SAT OPTIMAL.\n"
        "ZIP Tracegen_prova_finestre_030: se assente, import code=2 (azione autore).\n"
        "P3C_WINDOW contratto pronto; NON P3C_STRICT; NON LOCK; EDITORIAL PENDING.\n"
        "Riproduzione: .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/p3c/run_lab_030.py\n"
        f"Dual stable: {dual.get('all_content_stable')}\n"
    )
    import shutil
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
        f"# Must review corrente\n\n- File: `{zpath.name}`\n- SHA256: `{digest}`\n- Files: {nfiles}\n- Prompt: 030\n- LOCK: no\n- ZIP finestre: mancante al packaging\n",
        encoding="utf-8",
    )
    imp = {}
    ip = LAB / "p3c" / "results" / "IMPORT_WINDOW_PROBE_030.json"
    if ip.exists():
        imp = json.loads(ip.read_text(encoding="utf-8"))
    win = {}
    wp = LAB / "p3c" / "results" / "WINDOW_CONTRACT_030.json"
    if wp.exists():
        win = json.loads(wp.read_text(encoding="utf-8"))
    meta = {
        "zip": zpath.name,
        "sha256": digest,
        "files": nfiles,
        "dual": dual.get("all_content_stable"),
        "zip_finestre": "IMPORTED" if imp.get("ok") else "MISSING",
        "window_runs": [
            {"W": r.get("W"), "checks": r.get("window_prefix_checks"), "ok": r.get("ok"), "balanced": r.get("balanced")}
            for r in (win.get("runs") or [])
        ],
    }
    (LAB / "p3c" / "results" / "MUST_REVIEW_030_CHECK.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    (MR / "README.md").write_text(
        f"# Must review corrente\n\n"
        f"- File: `{zpath.name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- Files: {nfiles}\n"
        f"- Prompt: 030\n"
        f"- LOCK: no\n"
        f"- ZIP finestre: {meta['zip_finestre']}\n"
        f"- Dual: {dual.get('all_content_stable')}\n",
        encoding="utf-8",
    )
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
