"""Due processi indipendenti: output canonici G1B completi."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKER = ROOT / "tools" / "_g1b_worker.py"

WORKER_SRC = r'''
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from verifier.g1_engine import verify
texts = [
    "Il tempo cura le ferite",
    "La memoria curiamo ricordi",
    "Il tempo cura ogni ferita",
    "Il tempo cura le ferite e",
    "I sogni apre nuove strade",
    "Il tempo cura xyz",
]
rows = []
for t in texts:
    r = verify(t)
    rows.append({
        "text": t,
        "status": r["status"],
        "surfaces": r.get("surfaces"),
        "unanalyzed": r.get("unanalyzed_words"),
        "n_trees": (r.get("fg") or {}).get("n_trees"),
        "tree0": (r.get("fg") or {}).get("trees_head"),
    })
Path(sys.argv[2]).write_text(json.dumps(rows, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
'''


def main() -> int:
    WORKER.write_text(WORKER_SRC, encoding="utf-8")
    out = ROOT / "results_b"
    out.mkdir(exist_ok=True)
    a, b = out / "DUAL_G1B_A.json", out / "DUAL_G1B_B.json"
    py = sys.executable
    p1 = subprocess.run([py, str(WORKER), str(ROOT), str(a)], capture_output=True, text=True, timeout=120)
    p2 = subprocess.run([py, str(WORKER), str(ROOT), str(b)], capture_output=True, text=True, timeout=120)
    ha = hashlib.sha256(a.read_bytes()).hexdigest() if a.exists() else None
    hb = hashlib.sha256(b.read_bytes()).hexdigest() if b.exists() else None
    data = json.loads(a.read_text(encoding="utf-8")) if a.exists() else []
    semantic = {
        "cura_ferite_pass": any(x["text"] == "Il tempo cura le ferite" and x["status"] == "PASS" for x in data),
        "curiamo_fail": any(x["text"] == "La memoria curiamo ricordi" and x["status"] == "FAIL" for x in data),
        "ogni_ferita_pass": any(x["text"] == "Il tempo cura ogni ferita" and x["status"] == "PASS" for x in data),
        "trailing_e_fail": any(x["text"] == "Il tempo cura le ferite e" and x["status"] == "FAIL" for x in data),
        "apre_fail": any(x["text"] == "I sogni apre nuove strade" and x["status"] == "FAIL" for x in data),
        "xyz_ood": any(x["text"] == "Il tempo cura xyz" and x["status"] == "OUT_OF_DOMAIN" for x in data),
    }
    report = {
        "identical_bytes": ha == hb and ha is not None,
        "hash_a": ha,
        "hash_b": hb,
        "rc": [p1.returncode, p2.returncode],
        "semantic_checks": semantic,
        "pass": ha == hb and all(semantic.values()),
    }
    (out / "DUAL_G1B_COMPARE.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
