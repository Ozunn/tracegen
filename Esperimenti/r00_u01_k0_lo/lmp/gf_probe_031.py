"""Probe GF runtime reale (non string-concat presentata come RGL)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

TRACE = Path(__file__).resolve().parents[3]
GF_EXE = TRACE / "Esperimenti" / "r00_lingua" / "gf" / "core" / "gf.exe"
PGF = TRACE / "Esperimenti" / "r00_d02_grammatica" / "gf" / "TracegenGram.pgf"
RGL = TRACE / "Esperimenti" / "r00_lingua" / "gf" / "rgl" / "gf-rgl-20260403"
ITA = TRACE / "Esperimenti" / "r00_d02_grammatica" / "gf" / "TracegenGramIta.gf"


def probe() -> dict:
    out = {
        "gf_exe": GF_EXE.exists(),
        "gf_exe_path": str(GF_EXE.relative_to(TRACE)) if GF_EXE.exists() else None,
        "pgf": PGF.exists(),
        "rgl_dir": RGL.exists(),
        "concrete_ita": ITA.exists(),
        "linearize_test": None,
        "NOTE": "mini TracegenGram != RGL completa; RGL presente come libreria",
    }
    if not (GF_EXE.exists() and PGF.exists()):
        out["state"] = "ACQUIRED_PARTIAL" if RGL.exists() else "STUDIED"
        return out
    try:
        # linearize tree if grammar exposes u1; fallback version probe
        proc = subprocess.run(
            [str(GF_EXE), "--version"],
            capture_output=True, text=True, timeout=15, encoding="utf-8", errors="replace",
        )
        out["gf_version_rc"] = proc.returncode
        out["gf_version_out"] = ((proc.stdout or "") + (proc.stderr or ""))[:400]
        proc2 = subprocess.run(
            [str(GF_EXE), "-s", str(PGF)],
            input="linearize u1\n",
            capture_output=True, text=True, timeout=30, encoding="utf-8", errors="replace",
        )
        out["linearize_rc"] = proc2.returncode
        out["linearize_out"] = ((proc2.stdout or "") + (proc2.stderr or ""))[:500]
        out["state"] = "TESTED" if proc.returncode == 0 else "ACQUIRED"
    except Exception as e:
        out["state"] = "ACQUIRED"
        out["error"] = str(e)
    return out


if __name__ == "__main__":
    print(json.dumps(probe(), indent=2, ensure_ascii=False))
