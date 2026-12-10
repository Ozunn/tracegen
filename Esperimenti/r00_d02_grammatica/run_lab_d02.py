"""Orchestratore laboratorio D02 (moduli sequenziali, risorse contenute)."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable


STEPS = [
    ("D02-A corpus", [PY, "build_pilot_corpus.py"]),
    ("D02-B GF", [PY, "gf/compile_and_probe.py"]),
    ("D02-F generation", [PY, "gf/generation_experiment.py"]),
    ("D02-C occurrence", [PY, "morph/occurrence_model.py"]),
    ("D02-E grammar_lib", [PY, "grammar_library/build_grammar_library.py"]),
    ("D02-D analyze", [PY, "analyze/analyze_pilot.py"]),
    ("benchmark build", [PY, "benchmark/build_benchmark.py"]),
    ("G1 regression", [PY, "verifier/g1_verifier.py"]),
    ("G1 benchmark", [PY, "verifier/run_benchmark.py"]),
    ("Morph-it hash", [PY, "tools/hash_morphit.py"]),
    ("dual run", [PY, "tools/dual_run_compare.py"]),
]


def main() -> int:
    results = []
    t0 = time.time()
    for name, cmd in STEPS:
        print(f"=== {name} ===", flush=True)
        st = time.time()
        p = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
        results.append(
            {
                "step": name,
                "rc": p.returncode,
                "seconds": round(time.time() - st, 2),
                "stdout_tail": (p.stdout or "")[-1200:],
                "stderr_tail": (p.stderr or "")[-800:],
            }
        )
        print((p.stdout or "")[-800:])
        if p.stderr:
            print("STDERR:", (p.stderr or "")[-400:])
    summary = {
        "elapsed_s": round(time.time() - t0, 2),
        "steps": results,
        "all_ok": all(r["rc"] == 0 for r in results),
    }
    (ROOT / "results" / "LAB_D02_RUN.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"elapsed_s": summary["elapsed_s"], "all_ok": summary["all_ok"]}, indent=2))
    return 0 if summary["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
