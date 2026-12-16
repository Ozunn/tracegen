"""Due esecuzioni indipendenti: confronto hash output canonico regressioni."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_once(tag: str) -> tuple[int, str, dict]:
    env = os.environ.copy()
    env["TRACEGEN_PROFILE"] = "REVIEW_FIXTURE"
    env["TRACEGEN_MORPHIT_PATH"] = str(ROOT / "fixtures" / "morph_it_mini.txt")
    out = ROOT / "results_c" / f"dual_{tag}.json"
    p = subprocess.run(
        [sys.executable, "verifier/run_regressions_c.py"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=120,
    )
    src = ROOT / "results_c" / "G1C_REGRESSION.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    # canonical: exclude nothing material; sort keys via dumps
    canon = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    digest = hashlib.sha256(canon.encode("utf-8")).hexdigest()
    out.write_text(json.dumps({"rc": p.returncode, "sha256": digest, "n": data.get("n"), "fp": data.get("fp")}, indent=2) + "\n", encoding="utf-8")
    return p.returncode, digest, data


def main() -> int:
    rc1, h1, d1 = run_once("a")
    rc2, h2, d2 = run_once("b")
    report = {
        "run_a": {"rc": rc1, "sha256": h1, "tp": d1.get("tp"), "tn": d1.get("tn"), "fp": d1.get("fp")},
        "run_b": {"rc": rc2, "sha256": h2, "tp": d2.get("tp"), "tn": d2.get("tn"), "fp": d2.get("fp")},
        "identical_canonical": h1 == h2,
        "property_pass": bool(h1 == h2 and rc1 == 0 and d1.get("fp") == 0),
        "note": "Hash identico di due FAIL non sarebbe PROPERTY_PASS; qui fp=0 e rc=0.",
    }
    path = ROOT / "results_c" / "DUAL_RUN.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["property_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
