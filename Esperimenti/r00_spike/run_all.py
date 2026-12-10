"""Esegue tutti gli spike R00 e scrive summary.json."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / "venv" / "Scripts" / "python.exe"
SCRIPTS = ["exp_structure.py", "exp_linguistics.py", "exp_symbolic.py"]


def main() -> None:
    (ROOT / "results").mkdir(exist_ok=True)
    summary = {"started": time.strftime("%Y-%m-%dT%H:%M:%S"), "runs": []}
    exe = str(PY if PY.exists() else sys.executable)
    for script in SCRIPTS:
        t0 = time.perf_counter()
        proc = subprocess.run(
            [exe, str(ROOT / script)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        elapsed = round(time.perf_counter() - t0, 3)
        summary["runs"].append(
            {
                "script": script,
                "returncode": proc.returncode,
                "seconds": elapsed,
                "stdout": proc.stdout[-2000:],
                "stderr": proc.stderr[-2000:],
            }
        )
        print(script, "->", proc.returncode, f"{elapsed}s")
        if proc.returncode != 0:
            print(proc.stderr)
    summary["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    summary["all_ok"] = all(r["returncode"] == 0 for r in summary["runs"])
    out = ROOT / "results" / "summary.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("summary", summary["all_ok"], out)


if __name__ == "__main__":
    main()
