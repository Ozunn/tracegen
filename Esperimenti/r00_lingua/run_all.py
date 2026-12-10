"""Esegue il ciclo R00-lingua e asserisce proprieta chiave."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / "venv" / "Scripts" / "python.exe"
OUT = ROOT / "results"

SCRIPTS = [
    "math_dp.py",
    "build_corpus.py",
    "g1_sequence.py",
    "benchmark_g1.py",
    "prefixes.py",
    "g2_g3.py",
    "gf_spike.py",
    "cegis_real.py",
    "microlibro.py",
]


def main() -> int:
    OUT.mkdir(exist_ok=True)
    exe = str(PY if PY.exists() else sys.executable)
    runs = []
    for s in SCRIPTS:
        t0 = time.perf_counter()
        proc = subprocess.run(
            [exe, str(ROOT / s)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        runs.append(
            {
                "script": s,
                "rc": proc.returncode,
                "seconds": round(time.perf_counter() - t0, 3),
                "stderr_tail": proc.stderr[-500:],
            }
        )
        if proc.returncode != 0:
            (OUT / "summary.json").write_text(
                json.dumps({"ok": False, "runs": runs}, indent=2), encoding="utf-8"
            )
            print(json.dumps(runs[-1], indent=2))
            return 1

    math = json.loads((OUT / "math_dp.json").read_text(encoding="utf-8"))
    bench = json.loads((OUT / "benchmark_g1.json").read_text(encoding="utf-8"))
    corpus = json.loads((ROOT / "corpus" / "manifest.json").read_text(encoding="utf-8"))
    cegis = json.loads((OUT / "cegis_real.json").read_text(encoding="utf-8"))
    micro = json.loads((OUT / "microlibro" / "report.json").read_text(encoding="utf-8"))

    fails = []
    if not (math["match_k4"] and math["match_k9"] and math["match_k10"]):
        fails.append("math_dp")
    if not bench.get("ce_gpt_ok"):
        fails.append("benchmark_ce")
    if bench.get("FP", 0) > 0:
        fails.append("benchmark_fp")
    if corpus.get("count", 0) < 100:
        fails.append("corpus_size")
    if not cegis["iterations"][-1]["verify_ok"]:
        fails.append("cegis_final")
    if cegis["iterations"][0]["candidate_pages"] == cegis["iterations"][-1]["candidate_pages"]:
        # ok only if already safe at iter1
        if not cegis["iterations"][0]["verify_ok"]:
            fails.append("cegis_no_change")
    interesting = micro["profiles"]["safe_C"]["interesting_unique"]

    summary = {
        "ok": not fails,
        "failed": fails,
        "runs": runs,
        "corpus_count": corpus["count"],
        "benchmark": {
            k: bench[k] for k in ("TP", "TN", "FP", "FN", "UNKNOWN", "ce_gpt_ok")
        },
        "math_ok": True if not fails or "math_dp" not in fails else False,
        "cegis_iters": len(cegis["iterations"]),
        "micro_interesting_safe_C": interesting,
    }
    (OUT / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if not fails else 2


if __name__ == "__main__":
    raise SystemExit(main())
