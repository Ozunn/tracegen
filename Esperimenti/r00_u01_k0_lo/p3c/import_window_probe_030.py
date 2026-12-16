"""Importa Tracegen_prova_finestre_030.zip (non ricostruisce i dati)."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
PILOT = ROOT / "p3c" / "pilot"
DEST = PILOT / "window_probe_030"
OUT = ROOT / "p3c" / "results"
EXPECTED = "7a24cb38a284cbd00e24f9ecc494d9be1e52ea0e33926d9c13bf351f0ecfb7aa"
ZIP_NAME = "Tracegen_prova_finestre_030.zip"
PY = REPO / ".venv_tracegen" / "Scripts" / "python.exe"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()


def find_zip() -> Path | None:
    cands = [
        PILOT / ZIP_NAME,
        DEST / ZIP_NAME,
        REPO / ZIP_NAME,
        Path.home() / "Downloads" / ZIP_NAME,
        Path.home() / "Desktop" / ZIP_NAME,
    ]
    for p in cands:
        if p.exists():
            return p
    return None


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    DEST.mkdir(parents=True, exist_ok=True)
    z = find_zip()
    if not z:
        report = {
            "ok": False,
            "reason": "ZIP_MISSING",
            "expected_sha256": EXPECTED,
            "search_paths": [
                str(PILOT / ZIP_NAME),
                str(REPO / ZIP_NAME),
                str(Path.home() / "Downloads" / ZIP_NAME),
            ],
            "action_required": (
                f"Copiare {ZIP_NAME} in Esperimenti/r00_u01_k0_lo/p3c/pilot/"
            ),
        }
        (OUT / "IMPORT_WINDOW_PROBE_030.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(json.dumps(report, indent=2))
        return 2
    digest = sha256(z)
    if digest != EXPECTED:
        report = {"ok": False, "reason": "SHA_MISMATCH", "got": digest, "expected": EXPECTED}
        (OUT / "IMPORT_WINDOW_PROBE_030.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps(report, indent=2))
        return 1
    # extract into DEST (flat content folder)
    extract_root = DEST / "extracted"
    if extract_root.exists():
        shutil.rmtree(extract_root)
    extract_root.mkdir(parents=True)
    with zipfile.ZipFile(z, "r") as zf:
        zf.extractall(extract_root)
    # find folder containing verify_windows.py
    probes = list(extract_root.rglob("verify_windows.py"))
    work = probes[0].parent if probes else extract_root
    # copy zip into DEST for archive
    shutil.copy2(z, DEST / ZIP_NAME)
    runs = {}
    py = str(PY if PY.exists() else "python")
    for script in ("build_windows.py", "verify_windows.py"):
        sp = work / script
        if not sp.exists():
            runs[script] = {"code": None, "missing": True}
            continue
        r = subprocess.run([py, str(sp)], cwd=str(work), capture_output=True, text=True, encoding="utf-8", errors="replace")
        runs[script] = {
            "code": r.returncode,
            "stdout_tail": (r.stdout or "")[-800:],
            "stderr_tail": (r.stderr or "")[-400:],
        }
    # optional solve_core with scipy; else note CP-SAT fallback elsewhere
    solve = work / "solve_core.py"
    if solve.exists():
        r = subprocess.run([py, str(solve)], cwd=str(work), capture_output=True, text=True, encoding="utf-8", errors="replace")
        runs["solve_core.py"] = {
            "code": r.returncode,
            "stdout_tail": (r.stdout or "")[-800:],
            "stderr_tail": (r.stderr or "")[-400:],
        }
    report = {
        "ok": True,
        "sha256_ok": True,
        "zip": str(z),
        "work_dir": str(work),
        "runs": runs,
        "files": sorted(p.name for p in work.iterdir() if p.is_file())[:40],
        "EDITORIALLY_APPROVED": False,
        "P3C_STRICT": False,
    }
    (OUT / "IMPORT_WINDOW_PROBE_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"ok": True, "work": str(work), "build": runs.get("build_windows.py", {}).get("code"), "verify": runs.get("verify_windows.py", {}).get("code")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
