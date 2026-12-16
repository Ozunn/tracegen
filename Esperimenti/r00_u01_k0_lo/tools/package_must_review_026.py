"""Must review 026 — metodi CEGIS/MDD/hub + libro 100/200 fattibile."""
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


def dual() -> dict:
    cmds = [
        LAB / "mcheck/cegis_capacity.py",
        LAB / "architecture/book_feasible_026.py",
    ]
    # dual book feasible
    a = subprocess.run([str(PY), str(cmds[1])], cwd=str(LAB), capture_output=True, text=True, encoding="utf-8", errors="replace")
    ra = json.loads((LAB / "results/BOOK_FEASIBLE_026.json").read_text(encoding="utf-8"))
    b = subprocess.run([str(PY), str(cmds[1])], cwd=str(LAB), capture_output=True, text=True, encoding="utf-8", errors="replace")
    rb = json.loads((LAB / "results/BOOK_FEASIBLE_026.json").read_text(encoding="utf-8"))
    return {
        "rc": [a.returncode, b.returncode],
        "match": ra.get("ok") and rb.get("ok")
        and ra["book100"]["n_pages"] == rb["book100"]["n_pages"] == 100
        and ra["book200"]["n_pages"] == rb["book200"]["n_pages"] >= 200
        and ra["book100"]["diversity_ratio"] == rb["book100"]["diversity_ratio"] == 1.0,
        "methods": ra.get("methods_integrated"),
        "blocks": ra.get("cegis_blocks_n"),
    }


def main() -> int:
    subprocess.run([str(PY), str(LAB / "mcheck/cegis_capacity.py")], cwd=str(LAB), check=False)
    subprocess.run([str(PY), str(LAB / "mcheck/hub_optimize.py")], cwd=str(LAB), check=False)
    d = dual()
    (LAB / "results" / "DUAL_RUN_026.json").write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")
    MR.mkdir(exist_ok=True)
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()
    empty = LAB / "results" / "_empty_diff.txt"
    empty.write_text("", encoding="utf-8")
    paths = ["Esperimenti/r00_u01_k0_lo", "Evergreen", "AGENTS.md", "app", "Avvia_Tracegen.cmd", "requirements-desktop.txt", "docs"]
    diff = subprocess.run(
        ["git", "diff", "baseline-pre-k0-024", "--"] + paths,
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    diff_text = diff.stdout or ""
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--"] + paths,
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
    )
    for rel in (untracked.stdout or "").splitlines():
        rel = rel.strip().replace("\\", "/")
        if not rel or "__pycache__" in rel or ".venv" in rel or rel.endswith("_empty_diff.txt"):
            continue
        src = ROOT / rel
        if not src.exists() or src.stat().st_size > 3_000_000:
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
        f"{NAME}\nGOAL 026: metodi CEGIS/MDD/hub + libro 100/200 fattibile.\n"
        "Metodi: EDGE+clique NetworkX, SAT multiset, CEGIS, MDD puro Python, Pareto hub.\n"
        "NON installati (non necessari ora): z3, ortools, pycsp3.\n"
        "NON LOCKED. EDITORIAL NOT_APPROVED.\n"
        "Riproduzione:\n"
        "  python Esperimenti/r00_u01_k0_lo/mcheck/cegis_capacity.py\n"
        "  python Esperimenti/r00_u01_k0_lo/mcheck/hub_optimize.py\n"
        "  python Esperimenti/r00_u01_k0_lo/architecture/book_feasible_026.py\n"
        "GUI: Avvia_Tracegen.cmd → feasible_026_book100 / book200\n"
    )
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("changes.diff", diff_text or "# no diff\n")
        zf.writestr("DUAL_RUN_026.json", json.dumps(d, indent=2) + "\n")
        zf.writestr("README_MUST_REVIEW.md", readme)
        try:
            base = subprocess.check_output(["git", "rev-parse", "baseline-pre-k0-024"], cwd=str(ROOT), text=True)
        except subprocess.CalledProcessError:
            base = "missing\n"
        zf.writestr("BASELINE.txt", "tag=baseline-pre-k0-024\n" + base)
        for p in (ROOT / "Evergreen").rglob("*"):
            if p.is_file() and p.suffix.lower() in {".md", ".txt"}:
                zf.write(p, f"Evergreen/{p.relative_to(ROOT / 'Evergreen').as_posix()}")
        for name in ("AGENTS.md", "Avvia_Tracegen.cmd", "requirements-desktop.txt"):
            if (ROOT / name).exists():
                zf.write(ROOT / name, name)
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

    man = []
    with zipfile.ZipFile(zpath, "r") as zf:
        for info in zf.infolist():
            if not info.is_dir():
                man.append(f"{hashlib.sha256(zf.read(info.filename)).hexdigest()}  {info.filename}")
    with zipfile.ZipFile(zpath, "a") as zf:
        zf.writestr("MANIFEST_SHA256.txt", "\n".join(sorted(man)) + "\n")

    tmp = Path(tempfile.mkdtemp(prefix="k026_zip_", dir=str(ROOT / "Esperimenti")))
    smoke = {"dual": d}
    try:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)
        p = subprocess.run(
            [str(PY), "architecture/book_feasible_026.py"],
            cwd=str(tmp / "r00_u01_k0_lo"),
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
        )
        smoke["extract_rc"] = p.returncode
        smoke["has100"] = (tmp / "r00_u01_k0_lo/book_studio/bundles/feasible_026_book100.json").exists()
        smoke["has200"] = (tmp / "r00_u01_k0_lo/book_studio/bundles/feasible_026_book200.json").exists()
        smoke["has_app"] = (tmp / "app/main.py").exists()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    digest = sha(zpath)
    (MR / "README.md").write_text(
        f"# Must review\n\n- `{zpath.name}`\n- SHA256: `{digest}`\n"
        f"- Dual match={d.get('match')} blocks={d.get('blocks')}\n"
        f"- Metodi: {d.get('methods')}\n"
        f"- Libri 100/200: diversity 1.0, P3-block SAT. EDITORIAL NOT_APPROVED. NON LOCKED.\n",
        encoding="utf-8",
    )
    (LAB / "results" / "MUST_REVIEW_META.json").write_text(
        json.dumps({"zip": zpath.name, "sha256": digest, "bytes": zpath.stat().st_size, "smoke": smoke}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": zpath.name, "sha256": digest, "smoke": smoke}, indent=2))
    return 0 if d.get("match") and smoke.get("extract_rc") == 0 and smoke.get("has100") and smoke.get("has200") else 1


if __name__ == "__main__":
    raise SystemExit(main())
