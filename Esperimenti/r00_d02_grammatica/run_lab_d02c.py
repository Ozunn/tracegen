"""Runner D02-C."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
os.environ["TRACEGEN_PROFILE"] = "REVIEW_FIXTURE"
os.environ["TRACEGEN_MORPHIT_PATH"] = str(ROOT / "fixtures" / "morph_it_mini.txt")

STEPS = [
    ("regressions", [PY, "verifier/run_regressions_c.py"]),
    ("gf_batch", [PY, "gf/gf_generate_batch.py"]),
    ("mutations", [PY, "mutations/systematic.py"]),
    ("composition", [PY, "grammar_library/composition_matrix.py"]),
    ("literary", [PY, "analyze/literary_parse_c.py"]),
]


def main() -> int:
    (ROOT / "results_c").mkdir(exist_ok=True)
    results = []
    t0 = time.time()
    for name, cmd in STEPS:
        print("===", name, flush=True)
        st = time.time()
        p = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
        results.append({"step": name, "rc": p.returncode, "seconds": round(time.time() - st, 2), "stdout_tail": (p.stdout or "")[-1200:], "stderr_tail": (p.stderr or "")[-500:]})
        print((p.stdout or "")[-800:])
        if p.stderr:
            print("ERR", (p.stderr or "")[-400:])
    # verify sample of GF surfaces with G1
    gf_path = ROOT / "results_c" / "GF_GENERATION_BATCH.jsonl"
    checked = {"n": 0, "verified": 0, "rejected": 0, "ood": 0}
    if gf_path.exists():
        sys.path.insert(0, str(ROOT))
        import portable.morph_bridge as mb
        mb._INDEX = None
        from verifier.g1_engine_c import verify
        seen = set()
        for line in gf_path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            s = (r.get("surface") or "").strip()
            if not s or s in seen:
                continue
            seen.add(s)
            if len(seen) > 80:
                break
            st = verify(s)["status"]
            checked["n"] += 1
            if st == "VERIFIED_IN_DOMAIN":
                checked["verified"] += 1
            elif st == "REJECTED_IN_DOMAIN":
                checked["rejected"] += 1
            else:
                checked["ood"] += 1
    summary = {"elapsed_s": round(time.time() - t0, 2), "steps": results, "gf_g1_sample": checked, "execution_success": all(r["rc"] == 0 for r in results)}
    (ROOT / "results_c" / "LAB_D02C_RUN.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"elapsed_s": summary["elapsed_s"], "execution_success": summary["execution_success"], "gf_g1_sample": checked}, indent=2))
    return 0 if summary["execution_success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
