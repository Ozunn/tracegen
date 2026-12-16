"""Runner 024: adapter, unione, grafo, LexDB, capacita, catalogo (dual-run friendly)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]  # Tracegen/
PY = REPO / ".venv_tracegen" / "Scripts" / "python.exe"
if not PY.exists():
    PY = Path(sys.executable)
OUT = ROOT / "results"


def run(args: list[str], cwd: Path | None = None) -> dict:
    p = subprocess.run(args, cwd=str(cwd or ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {
        "cmd": args,
        "rc": p.returncode,
        "tail": ((p.stdout or "") + (p.stderr or ""))[-1200:],
    }


def main() -> int:
    OUT.mkdir(exist_ok=True)
    steps = [
        [str(PY), str(ROOT / "book_studio/compile_studio_bundle.py")],
        [str(PY), str(REPO / "app/tests/test_engine_parity_024.py")],
        [str(PY), str(ROOT / "lexobj/integrate_lex_imp_024.py")],
        [str(PY), str(ROOT / "mcheck/frozen_union_024.py")],
        [str(PY), str(ROOT / "mcheck/compat_graph_024.py")],
        [str(PY), str(ROOT / "mcheck/linguistic_diagnosis_024.py")],
        [str(PY), str(ROOT / "mcheck/capacity_probe_024.py")],
        [str(PY), str(ROOT / "catalog/expand_thoughts_024.py")],
    ]
    rows = []
    for cmd in steps:
        rows.append(run(cmd))
    ok = all(r["rc"] == 0 for r in rows)
    report = {
        "CLAIM": "LINGUISTIC_EXPANSION_RESEARCH_024",
        "R00": "PARTIAL",
        "U01": "PARTIAL",
        "LOCK": False,
        "K0": "CERTIFICATE_PROPOSED",
        "EXE_READY": False,
        "ok": ok,
        "steps": rows,
    }
    (OUT / "RUN_K0_024.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"ok": ok, "failed": [r["cmd"][-1] for r in rows if r["rc"] != 0]}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
