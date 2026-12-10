"""Spike Grammatical Framework reale su Windows (compiler + grammatica mini)."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GF_EXE = ROOT / "gf" / "core" / "gf.exe"
RGL = ROOT / "gf" / "rgl" / "gf-rgl-20260403"
OUT = ROOT / "results"

ABSTRACT = """abstract TraceMini = {
  flags startcat = S ;
  cat S ; NP ; VP ; V2 ; N ; Det ;
  fun
    Pred : NP -> VP -> S ;
    Compl : V2 -> NP -> VP ;
    DetCN : Det -> N -> NP ;
    UseN : N -> NP ;
    the_Det : Det ;
    every_Det : Det ;
    time_N : N ;
    wound_N : N ;
    silence_N : N ;
    truth_N : N ;
    heal_V2 : V2 ;
    teach_V2 : V2 ;
}
"""

CONCRETE = """concrete TraceMiniIta of TraceMini = {
  lincat
    S = Str ; NP = Str ; VP = Str ; V2 = Str ; N = Str ; Det = Str ;
  lin
    Pred np vp = np ++ vp ;
    Compl v2 np = v2 ++ np ;
    DetCN det n = det ++ n ;
    UseN n = n ;
    the_Det = "il" ;
    every_Det = "ogni" ;
    time_N = "tempo" ;
    wound_N = "ferite" ;
    silence_N = "silenzio" ;
    truth_N = "verita" ;
    heal_V2 = "cura" ;
    teach_V2 = "insegna" ;
}
"""


def run_gf_session(commands: str) -> dict:
    env = os.environ.copy()
    for cand in [RGL / "alltenses", RGL / "present", RGL]:
        if cand.exists():
            env["GF_LIB_PATH"] = str(cand)
            break
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        (td_path / "TraceMini.gf").write_text(ABSTRACT, encoding="ascii")
        (td_path / "TraceMiniIta.gf").write_text(CONCRETE, encoding="ascii")
        # GF 3.12: passare i .gf come argomenti; i comandi via stdin.
        # Non usare file .gfs (estensione non riconosciuta in questa build).
        proc = subprocess.run(
            [str(GF_EXE), "--run", "TraceMiniIta.gf"],
            input=commands,
            cwd=str(td_path),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=60,
        )
        return {
            "returncode": proc.returncode,
            "stdout": proc.stdout[-4000:],
            "stderr": proc.stderr[-4000:],
        }


def main() -> None:
    OUT.mkdir(exist_ok=True)
    report = {
        "gf_exe": str(GF_EXE),
        "gf_exists": GF_EXE.exists(),
        "rgl_exists": RGL.exists(),
        "pgf_pip": "FAILED: missing gu/mem.h without C runtime from package",
        "note": "GF shell via stdin; .gfs non supportato in questa build Windows",
    }
    if not GF_EXE.exists():
        report["blocker"] = "gf.exe missing"
        (OUT / "gf_spike.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2))
        return

    cmds = "\n".join(
        [
            "linearize Pred (DetCN the_Det time_N) (Compl heal_V2 (UseN wound_N))",
            'parse "il tempo cura ferite"',
            'parse "il ogni tempo cura"',
            'parse "il silenzio insegna verita"',
            "",
        ]
    )
    report["mini_session"] = run_gf_session(cmds)
    out = report["mini_session"]["stdout"]
    report["checks"] = {
        "linearize_ok": "il tempo cura ferite" in out,
        "parse_good_ok": "Pred (DetCN the_Det time_N)" in out
        or "Compl heal_V2" in out,
        "parse_bad_rejected": "failed" in out.lower() or "parser failed" in out.lower(),
    }
    gfo = list((RGL / "alltenses").glob("LangIta.gfo")) if (RGL / "alltenses").exists() else []
    report["langita_gfo"] = [str(p) for p in gfo[:3]]
    if gfo:
        # Probe non interattivo: --batch sul .gfo (evita hang della shell --run)
        try:
            proc = subprocess.run(
                [str(GF_EXE), "--batch", "-q", str(gfo[0])],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
            )
            report["rgl_probe"] = {
                "mode": "batch",
                "returncode": proc.returncode,
                "stdout_tail": proc.stdout[-500:],
                "stderr_tail": proc.stderr[-500:],
                "note": "LangIta.gfo presente; RGL usata come libreria, non come parser Tracegen",
            }
        except subprocess.TimeoutExpired:
            report["rgl_probe"] = {
                "mode": "batch",
                "status": "TIMEOUT",
                "note": "probe RGL interrotto; mini-grammatica TraceMini resta valida",
            }
    (OUT / "gf_spike.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "gf_exists": report["gf_exists"],
                "checks": report.get("checks"),
                "stdout_tail": report["mini_session"]["stdout"][-800:],
                "stderr_tail": report["mini_session"]["stderr"][-400:],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
