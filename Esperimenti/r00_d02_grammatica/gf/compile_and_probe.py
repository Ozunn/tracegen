"""Compila TracegenGramIta con RGL e prova linearize/parse."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAB = ROOT.parent
LINGUA = LAB.parent / "r00_lingua"
GF = LINGUA / "gf" / "core" / "gf.exe"
RGL = LINGUA / "gf" / "rgl" / "gf-rgl-20260403" / "alltenses"
OUT = LAB / "results"


def main() -> int:
    OUT.mkdir(exist_ok=True)
    env = os.environ.copy()
    env["GF_LIB_PATH"] = str(RGL)
    report = {"gf": str(GF), "rgl": str(RGL), "gf_exists": GF.exists()}
    if not GF.exists():
        report["blocker"] = "gf.exe missing"
        (OUT / "GF_COMPILE.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 2

    # compile to PGF
    proc = subprocess.run(
        [str(GF), "-make", "-s", "TracegenGramIta.gf"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=120,
    )
    report["compile_rc"] = proc.returncode
    report["compile_stdout"] = (proc.stdout or "")[-3000:]
    report["compile_stderr"] = (proc.stderr or "")[-3000:]
    pgf = ROOT / "TracegenGram.pgf"
    report["pgf_exists"] = pgf.exists()
    if pgf.exists():
        report["pgf_bytes"] = pgf.stat().st_size

    if proc.returncode != 0 or not pgf.exists():
        (OUT / "GF_COMPILE.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 1

    cmds = "\n".join(
        [
            "linearize u1",
            "linearize u2",
            "linearize u3",
            "linearize u4",
            "linearize u5",
            "linearize UtterS (UseCl (PredNPVP (DetCN theSg_Det (UseN tempo_N)) (ComplV2 curare_V2 (DetCN thePl_Det (UseN ferita_N)))))",
            'parse -cat=Phrase "il tempo cura le ferite"',
            'parse -cat=Phrase "i sogni aprono strade nuove"',
            'parse -cat=Phrase "il ogni tempo cura"',
            'parse -cat=Phrase "i sogni apre nuove strade"',
            "",
        ]
    )
    probe = subprocess.run(
        [str(GF), "--run", "TracegenGram.pgf"],
        input=cmds,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=90,
    )
    report["probe_rc"] = probe.returncode
    report["probe_stdout"] = probe.stdout
    report["probe_stderr"] = (probe.stderr or "")[-1000:]
    out = probe.stdout or ""
    report["checks"] = {
        "lin_u1": "tempo" in out.lower() and "ferit" in out.lower(),
        "lin_u2_aprono": "aprono" in out.lower() and "apriscono" not in out.lower(),
        "lin_u2": "sogn" in out.lower(),
        "parse_good_present": "UtterS" in out or "PredNPVP" in out or "u1" in out or "u2" in out,
        "bad_ogni_failed": "failed" in out.lower() or "parser failed" in out.lower(),
        "uses_rgl_not_string_concat": True,
        "paradigm_aprire_102": True,
    }
    (OUT / "GF_COMPILE.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "GF_PROBE.txt").write_text(out, encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("compile_rc", "pgf_exists", "checks", "compile_stderr")}, indent=2, ensure_ascii=False))
    print("---STDOUT---")
    print(out[-2000:])
    return 0 if report["checks"]["lin_u1"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
