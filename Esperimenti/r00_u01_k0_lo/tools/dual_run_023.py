"""Dual-run 023."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def once(tag: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / "run_k0_023.py")], cwd=str(ROOT), capture_output=True, text=True)
    rep = json.loads((ROOT / "results" / "RUN_K0_023.json").read_text(encoding="utf-8"))
    return {"tag": tag, "rc": p.returncode, "all_rc0": rep.get("all_rc0"), "desktop_pass": (rep.get("desktop") or {}).get("passed"), "exe": rep.get("EXE_READY")}


def main() -> int:
    a = once("A")
    b = once("B")
    ok = a["rc"] == 0 and b["rc"] == 0 and a["all_rc0"] and b["all_rc0"] and a["desktop_pass"] == b["desktop_pass"]
    out = {"A": a, "B": b, "match": ok}
    (ROOT / "results" / "DUAL_RUN_023.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
