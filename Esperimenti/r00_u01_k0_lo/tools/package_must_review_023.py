"""Must review 023 — Desktop Research Studio."""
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
        ["git", "diff", "baseline-pre-k0-023", "--", "Esperimenti/r00_u01_k0_lo", "Evergreen", "AGENTS.md", "app", "Avvia_Tracegen.cmd", "requirements-desktop.txt", "docs"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    diff_text = diff.stdout or ""
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--", "Esperimenti/r00_u01_k0_lo", "Evergreen", "AGENTS.md", "app", "Avvia_Tracegen.cmd", "requirements-desktop.txt", "docs"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
    )
    for rel in (untracked.stdout or "").splitlines():
        rel = rel.strip().replace("\\", "/")
        if not rel or "__pycache__" in rel or ".venv" in rel or rel.endswith("_empty_diff.txt"):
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
        f"{NAME}\nPROMPT 023 Desktop Research Studio. NON LOCKED. EXE_READY=false.\n"
        "Avvio: doppio click Avvia_Tracegen.cmd (radice Tracegen)\n"
        "Richiede Python 3.11; crea .venv_tracegen e installa requirements-desktop.txt\n"
        "cd Esperimenti/r00_u01_k0_lo\npython run_k0_023.py\n"
    )
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("changes.diff", diff_text or "# no diff\n")
        try:
            base = subprocess.check_output(["git", "rev-parse", "baseline-pre-k0-023"], cwd=str(ROOT), text=True)
        except subprocess.CalledProcessError:
            base = "missing\n"
        zf.writestr("BASELINE.txt", "tag=baseline-pre-k0-023\n" + base)
        for p in (ROOT / "Evergreen").rglob("*"):
            if p.is_file() and p.suffix.lower() in {".md", ".txt"}:
                zf.write(p, f"Evergreen/{p.relative_to(ROOT / 'Evergreen').as_posix()}")
        if (ROOT / "AGENTS.md").exists():
            zf.write(ROOT / "AGENTS.md", "AGENTS.md")
        if (ROOT / "Avvia_Tracegen.cmd").exists():
            zf.write(ROOT / "Avvia_Tracegen.cmd", "Avvia_Tracegen.cmd")
        if (ROOT / "requirements-desktop.txt").exists():
            zf.write(ROOT / "requirements-desktop.txt", "requirements-desktop.txt")
        for folder in ("app", "docs"):
            basep = ROOT / folder
            if not basep.exists():
                continue
            for p in basep.rglob("*"):
                if not p.is_file() or "__pycache__" in p.parts or p.suffix == ".pyc":
                    continue
                if p.stat().st_size > 5_000_000:
                    continue
                zf.write(p, f"{folder}/{p.relative_to(basep).as_posix()}")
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

    tmp = Path(tempfile.mkdtemp(prefix="k023_zip_", dir=str(ROOT / "Esperimenti")))
    smoke = {}
    try:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)
        # smoke: parity + limits without full desktop if display missing
        p = subprocess.run(
            ["python", "architecture/page_diversity_limits.py"],
            cwd=str(tmp / "r00_u01_k0_lo"),
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
        )
        smoke["limits_rc"] = p.returncode
        smoke["has_avvia"] = (tmp / "Avvia_Tracegen.cmd").exists()
        smoke["has_app"] = (tmp / "app" / "main.py").exists()
        smoke["has_shot"] = (tmp / "r00_u01_k0_lo" / "results" / "screenshots_023" / "desktop_1366x768.png").exists()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    digest = sha(zpath)
    (MR / "README.md").write_text(
        f"# Must review\n\n- `{zpath.name}`\n- SHA256: `{digest}`\n- Size: {zpath.stat().st_size}\n"
        f"- Smoke limits_rc={smoke.get('limits_rc')} app={smoke.get('has_app')} shot={smoke.get('has_shot')}\n"
        f"- DESKTOP RESEARCH SHELL. EXE_READY=false. NON LOCKED. STOP GPT.\n",
        encoding="utf-8",
    )
    (LAB / "results" / "MUST_REVIEW_META.json").write_text(
        json.dumps({"zip": zpath.name, "sha256": digest, "bytes": zpath.stat().st_size, "smoke": smoke}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": zpath.name, "sha256": digest, "smoke": smoke}, indent=2))
    return 0 if smoke.get("limits_rc") == 0 and smoke.get("has_app") and smoke.get("has_avvia") else 1


if __name__ == "__main__":
    raise SystemExit(main())
