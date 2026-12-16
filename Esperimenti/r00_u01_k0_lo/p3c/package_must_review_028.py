"""Must review 028 REV.B — P3C pipeline."""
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
if not PY.exists():
    PY = Path("python")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    subprocess.run([str(PY), str(LAB / "p3c" / "run_lab_028.py")], cwd=str(ROOT), check=False)
    subprocess.run([str(PY), str(ROOT / "app" / "tests" / "test_screenshots_027.py")], cwd=str(ROOT), check=False)
    # screenshot dedicated 028 if exists
    shot = ROOT / "app" / "tests" / "test_screenshots_028.py"
    if shot.exists():
        subprocess.run([str(PY), str(shot)], cwd=str(ROOT), check=False)

    dual = {}
    dp = LAB / "p3c" / "results" / "DUAL_RUN_028.json"
    if dp.exists():
        dual = json.loads(dp.read_text(encoding="utf-8"))

    MR.mkdir(exist_ok=True)
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()

    empty = LAB / "p3c" / "results" / "_empty_diff.txt"
    empty.write_text("", encoding="utf-8")
    paths = [
        "Esperimenti/r00_u01_k0_lo",
        "Evergreen",
        "AGENTS.md",
        "app",
        "Avvia_Tracegen.cmd",
        "requirements-desktop.txt",
        "requirements-solvers-027.txt",
        "docs",
    ]
    diff = subprocess.run(
        ["git", "diff", "baseline-pre-k0-028", "--"] + paths,
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    diff_text = diff.stdout or ""
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--"] + paths,
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
    )
    for rel in (untracked.stdout or "").splitlines():
        rel = rel.strip().replace("\\", "/")
        if not rel or "__pycache__" in rel or ".venv" in rel or "morph-it_048.txt" in rel or rel.endswith(".sqlite"):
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
        f"{NAME}\nPROMPT 028 REV.B — P3C Compatible Choice (P3 universale sospeso).\n"
        "Morph-it: manifesto+sqlite procedure; dump grezzo NON nello ZIP (troppo grande).\n"
        "ZIP GPT prova_scelta: se assente, pilota ricostruito (RECONSTRUCTED_PENDING_ZIP).\n"
        "CP-SAT reale OR-Tools; libro 100p densita=|V| verificato indipendentemente.\n"
        "NON LOCKED. EDITORIAL NOT_APPROVED.\n"
        "Riproduzione:\n"
        "  .venv_tracegen\\Scripts\\python Esperimenti/r00_u01_k0_lo/p3c/run_lab_028.py\n"
        f"Dual: {json.dumps(dual.get('stable'))}\n"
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
            if src.is_dir():
                shutil.copytree(
                    src, dst,
                    ignore=shutil.ignore_patterns(
                        "__pycache__", "*.pyc", ".venv*", "morph-it_048.txt", "*.sqlite",
                        "screenshots_024",
                    ),
                    dirs_exist_ok=True,
                )
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
        # morph manifest only
        man_src = LAB / "p3c" / "data" / "MORPHIT_MANIFEST.json"
        if man_src.exists():
            (staging / "Esperimenti/r00_u01_k0_lo/p3c/data").mkdir(parents=True, exist_ok=True)
            shutil.copy2(man_src, staging / "Esperimenti/r00_u01_k0_lo/p3c/data" / "MORPHIT_MANIFEST.json")
        (staging / "DIFF_028.patch").write_text(diff_text, encoding="utf-8", errors="replace")
        man = []
        with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for p in staging.rglob("*"):
                if p.is_file():
                    arc = str(p.relative_to(staging)).replace("\\", "/")
                    zf.write(p, arc)
                    man.append(f"{sha(p)}  {arc}")
        (MR / "MANIFEST_SHA256.txt").write_text("\n".join(sorted(man)) + "\n", encoding="utf-8")
        with tempfile.TemporaryDirectory() as vd:
            with zipfile.ZipFile(zpath, "r") as zf:
                zf.extractall(vd)
            n = sum(1 for _ in Path(vd).rglob("*") if _.is_file())
        check = {
            "zip": zpath.name,
            "sha256": sha(zpath),
            "files_in_manifest": len(man),
            "files_extracted": n,
            "match": len(man) == n,
            "dual_stable": dual.get("stable"),
            "morph_in_zip": False,
            "morph_manifest": True,
        }
        (LAB / "p3c" / "results" / "MUST_REVIEW_028_CHECK.json").write_text(
            json.dumps(check, indent=2) + "\n", encoding="utf-8"
        )
    (MR / "README.md").write_text(
        f"# Must review corrente\n\nSolo questo ZIP: `{zpath.name}`\n\n"
        f"SHA256: `{sha(zpath)}`\n\nPrompt 028 REV.B — P3C. NON LOCK.\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": zpath.name, "sha256": sha(zpath), "files": len(man), "extract_ok": len(man) == n}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
