"""Must review 024 — adapter + grafo + LexDB + screenshot (include 023B)."""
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


def dual_run() -> dict:
    a = subprocess.run([str(PY), str(LAB / "mcheck/frozen_union_024.py")], cwd=str(LAB), capture_output=True, text=True, encoding="utf-8", errors="replace")
    ua = json.loads((LAB / "results/FROZEN_UNION_024.json").read_text(encoding="utf-8"))
    b = subprocess.run([str(PY), str(LAB / "mcheck/frozen_union_024.py")], cwd=str(LAB), capture_output=True, text=True, encoding="utf-8", errors="replace")
    ub = json.loads((LAB / "results/FROZEN_UNION_024.json").read_text(encoding="utf-8"))
    g1 = subprocess.run([str(PY), str(LAB / "mcheck/compat_graph_024.py")], cwd=str(LAB), capture_output=True, text=True, encoding="utf-8", errors="replace")
    ga = json.loads((LAB / "results/COMPAT_GRAPH_024.json").read_text(encoding="utf-8"))
    g2 = subprocess.run([str(PY), str(LAB / "mcheck/compat_graph_024.py")], cwd=str(LAB), capture_output=True, text=True, encoding="utf-8", errors="replace")
    gb = json.loads((LAB / "results/COMPAT_GRAPH_024.json").read_text(encoding="utf-8"))
    return {
        "union_rc": [a.returncode, b.returncode],
        "union_match": ua.get("union_closed") == ub.get("union_closed") == 576 and ua.get("gpt_match") and ub.get("gpt_match"),
        "graph_rc": [g1.returncode, g2.returncode],
        "graph_match": ga.get("gpt_match") and gb.get("gpt_match") and ga.get("max_clique") == gb.get("max_clique") == 4,
    }


def main() -> int:
    dual = dual_run()
    (LAB / "results" / "DUAL_RUN_024.json").write_text(json.dumps(dual, indent=2) + "\n", encoding="utf-8")
    MR.mkdir(exist_ok=True)
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()
    empty = LAB / "results" / "_empty_diff.txt"
    empty.write_text("", encoding="utf-8")
    paths = "Esperimenti/r00_u01_k0_lo Evergreen AGENTS.md app Avvia_Tracegen.cmd requirements-desktop.txt docs"
    diff = subprocess.run(
        ["git", "diff", "baseline-pre-k0-024", "--"] + paths.split(),
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    diff_text = diff.stdout or ""
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--"] + paths.split(),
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
        f"{NAME}\nPROMPT 024 espansione linguistica + adapter desktop. Include 023B.\n"
        "NON LOCKED. EXE_READY=false. K0 CERTIFICATE_PROPOSED.\n"
        "Avvio: Avvia_Tracegen.cmd (radice Tracegen)\n"
        "Riproduzione:\n"
        "  .\\.venv_tracegen\\Scripts\\python.exe Esperimenti\\r00_u01_k0_lo\\run_k0_024.py\n"
        "  .\\.venv_tracegen\\Scripts\\python.exe app\\tests\\test_engine_parity_024.py\n"
        "  .\\.venv_tracegen\\Scripts\\python.exe Esperimenti\\r00_u01_k0_lo\\mcheck\\frozen_union_024.py\n"
        "  .\\.venv_tracegen\\Scripts\\python.exe Esperimenti\\r00_u01_k0_lo\\mcheck\\compat_graph_024.py\n"
        "Struttura ZIP: Evergreen/, app/, Avvia_Tracegen.cmd, r00_u01_k0_lo/ (lab completo).\n"
    )
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("changes.diff", diff_text or "# no diff\n")
        try:
            base = subprocess.check_output(["git", "rev-parse", "baseline-pre-k0-024"], cwd=str(ROOT), text=True)
        except subprocess.CalledProcessError:
            base = "missing\n"
        zf.writestr("BASELINE.txt", "tag=baseline-pre-k0-024\n" + base)
        zf.writestr("DUAL_RUN_024.json", json.dumps(dual, indent=2) + "\n")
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
        zf.writestr("README_MUST_REVIEW.md", readme)

    man = []
    with zipfile.ZipFile(zpath, "r") as zf:
        for info in zf.infolist():
            if not info.is_dir():
                man.append(f"{hashlib.sha256(zf.read(info.filename)).hexdigest()}  {info.filename}")
    with zipfile.ZipFile(zpath, "a") as zf:
        zf.writestr("MANIFEST_SHA256.txt", "\n".join(sorted(man)) + "\n")

    tmp = Path(tempfile.mkdtemp(prefix="k024_zip_", dir=str(ROOT / "Esperimenti")))
    smoke = {"dual": dual}
    try:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)
        p = subprocess.run(
            [str(PY), "mcheck/frozen_union_024.py"],
            cwd=str(tmp / "r00_u01_k0_lo"),
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
        )
        smoke["extract_union_rc"] = p.returncode
        smoke["has_avvia"] = (tmp / "Avvia_Tracegen.cmd").exists()
        smoke["has_app"] = (tmp / "app" / "main.py").exists()
        smoke["has_shot"] = (tmp / "r00_u01_k0_lo" / "results" / "screenshots_024" / "01_Progetto.png").exists()
        smoke["has_023b_audit"] = (tmp / "r00_u01_k0_lo" / "results" / "TEST_UI_AUDIT_023B.json").exists() or (
            tmp / "app" / "tests" / "test_ui_audit_023b.py"
        ).exists()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    digest = sha(zpath)
    (MR / "README.md").write_text(
        f"# Must review\n\n- `{zpath.name}`\n- SHA256: `{digest}`\n- Size: {zpath.stat().st_size}\n"
        f"- Dual-run union/graph match={dual.get('union_match')}/{dual.get('graph_match')}\n"
        f"- Smoke extract_union_rc={smoke.get('extract_union_rc')} app={smoke.get('has_app')} shot={smoke.get('has_shot')}\n"
        f"- Include 023B. EXE_READY=false. NON LOCKED. STOP GPT.\n",
        encoding="utf-8",
    )
    (LAB / "results" / "MUST_REVIEW_META.json").write_text(
        json.dumps({"zip": zpath.name, "sha256": digest, "bytes": zpath.stat().st_size, "smoke": smoke}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": zpath.name, "sha256": digest, "smoke": smoke}, indent=2))
    ok = (
        dual.get("union_match")
        and dual.get("graph_match")
        and smoke.get("extract_union_rc") == 0
        and smoke.get("has_app")
        and smoke.get("has_avvia")
        and smoke.get("has_shot")
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
