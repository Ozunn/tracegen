"""Due processi Python indipendenti: confronta output canonici completi."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D01 = ROOT.parent / "r00_d01_biblioteca"
WORKER = ROOT / "tools" / "_canonical_worker.py"


WORKER_SRC = r'''
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from Tracegen_core.pipeline import ingest_many

records = [
    {"record_id": "T1", "text_it": "Il tempo cura le ferite.", "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "APPROVED", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
    {"record_id": "T2", "text_it": "La pace nasce within the heart.", "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "APPROVED", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
    {"record_id": "T3", "text_it": "La pace nasce dentro di noi. \u05e9\u05dc\u05d5\u05dd \u05e2\u05d5\u05dc\u05dd", "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "APPROVED", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
    {"record_id": "T4", "text_it": "La pace nasce dentro di noi. \u0395\u03bb\u03bb\u03b7\u03bd\u03b9\u03ba\u03ac", "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "APPROVED", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
    {"record_id": "T5", "text_it": 12345, "language": "it",
     "source_id": "author_supplied_pilot", "rights_status": "ADMISSIBLE",
     "editorial_status": "PENDING_EDITORIAL_REVIEW", "provenance": "FIXTURE", "schema_version": "tracegen_it_import_v1"},
]
rows = ingest_many(records)
# canonico: campi stabili ordinati
canon = []
for r in rows:
    canon.append({
        "record_id": r.get("record_id"),
        "gate": r.get("gate"),
        "status_label": r.get("status_label"),
        "productive_corpus": r.get("productive_corpus"),
        "language_status": (r.get("language_check") or {}).get("status"),
        "normalized_hash": r.get("normalized_hash"),
    })
out = json.dumps(canon, ensure_ascii=False, sort_keys=True, indent=2)
Path(sys.argv[2]).write_text(out + "\n", encoding="utf-8")
print(hashlib.sha256(out.encode("utf-8")).hexdigest())
'''


def main() -> int:
    tools = ROOT / "tools"
    tools.mkdir(exist_ok=True)
    WORKER.write_text(WORKER_SRC, encoding="utf-8")
    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    a = out_dir / "DUAL_RUN_A.json"
    b = out_dir / "DUAL_RUN_B.json"
    py = sys.executable
    p1 = subprocess.run([py, str(WORKER), str(D01), str(a)], capture_output=True, text=True, timeout=60)
    p2 = subprocess.run([py, str(WORKER), str(D01), str(b)], capture_output=True, text=True, timeout=60)
    ha = hashlib.sha256(a.read_bytes()).hexdigest() if a.exists() else None
    hb = hashlib.sha256(b.read_bytes()).hexdigest() if b.exists() else None
    identical = ha == hb and ha is not None
    data_a = json.loads(a.read_text(encoding="utf-8")) if a.exists() else []
    # correttezza etichette (non solo hash)
    checks = {
        "T2_not_italian_auto": any(
            x.get("record_id") == "T2" and x.get("language_status") in {"MIXED_LANGUAGE", "NON_ITALIAN", "LANGUAGE_UNKNOWN"}
            for x in data_a
        ),
        "T3_mixed": any(x.get("record_id") == "T3" and x.get("language_status") == "MIXED_LANGUAGE" for x in data_a),
        "T4_mixed": any(x.get("record_id") == "T4" and x.get("language_status") == "MIXED_LANGUAGE" for x in data_a),
        "T5_not_productive": any(x.get("record_id") == "T5" and x.get("productive_corpus") is False for x in data_a),
        "no_all_quarantine_runtime": not all(x.get("gate") == "QUARANTINE_RUNTIME" for x in data_a),
    }
    report = {
        "identical_bytes": identical,
        "hash_a": ha,
        "hash_b": hb,
        "rc_a": p1.returncode,
        "rc_b": p2.returncode,
        "stderr_a": (p1.stderr or "")[-500:],
        "stderr_b": (p2.stderr or "")[-500:],
        "label_checks": checks,
        "pass": identical and all(checks.values()),
    }
    (out_dir / "DUAL_RUN_COMPARE.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
