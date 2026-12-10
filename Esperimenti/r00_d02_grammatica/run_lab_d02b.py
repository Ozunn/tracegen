"""Runner laboratorio D02-B."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable

STEPS = [
    ("GF compile", [PY, "gf/compile_and_probe.py"]),
    ("GF generation", [PY, "gf/generation_experiment.py"]),
    ("G1 regression", [PY, "verifier/g1_verifier.py"]),
    ("Benchmark build", [PY, "benchmark/build_benchmark_b.py"]),
    ("Benchmark run", [PY, "verifier/run_benchmark_b.py"]),
    ("Mutations", [PY, "mutations/mutate.py"]),
    ("Generation batch", [PY, "generation/generate_batch.py"]),
    ("Pilot syntax", [PY, "analyze/parse_pilot_syntax.py"]),
    ("Grammar lib", [PY, "grammar_library/build_grammar_library_b.py"]),
    ("Morph hash", [PY, "tools/hash_morphit.py"]),
]


def main() -> int:
    (ROOT / "results_b").mkdir(exist_ok=True)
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
                "stdout_tail": (p.stdout or "")[-1500:],
                "stderr_tail": (p.stderr or "")[-600:],
            }
        )
        print((p.stdout or "")[-900:])
        if p.returncode != 0:
            print("STDERR:", (p.stderr or "")[-500:])
    summary = {
        "elapsed_s": round(time.time() - t0, 2),
        "steps": results,
        "execution_success": all(r["rc"] == 0 for r in results),
        "note": "execution_success != property_pass globale D02",
    }
    (ROOT / "results_b" / "LAB_D02B_RUN.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"elapsed_s": summary["elapsed_s"], "execution_success": summary["execution_success"]}, indent=2))
    return 0 if summary["execution_success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
