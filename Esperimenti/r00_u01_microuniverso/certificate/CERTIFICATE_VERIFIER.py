"""Verifica indipendente del certificato U01 (hash + proprieta dichiarate)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mcheck.verifier_exact import analyze_config  # noqa: E402


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    cert = json.loads((ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").read_text(encoding="utf-8"))
    checks = []
    mapping = {
        "sources": ROOT / "data" / "SOURCES_U01.jsonl",
        "concepts": ROOT / "data" / "CONCEPT_LIBRARY_U01.jsonl",
        "vocabulary": ROOT / "data" / "VOCABULARY_U01.jsonl",
        "reformulations": ROOT / "data" / "REFORMULATIONS_U01.jsonl",
        "g1": ROOT / "grammar" / "g1_u01.py",
        "config": ROOT / "book" / "config_candidate.json",
    }
    for k, p in mapping.items():
        got = sha(p)
        exp = cert["hashes"].get(k)
        checks.append({"key": k, "match": got == exp, "got": got, "expected": exp})
    cfg = json.loads(mapping["config"].read_text(encoding="utf-8"))
    live = {p: analyze_config(cfg, p, max_states=10000) for p in ("P0", "P3")}
    report = {
        "hash_checks": checks,
        "all_hashes_ok": all(c["match"] for c in checks),
        "live_P0_M4": live["P0"]["M4_inevitable_closure"],
        "live_P3_M4": live["P3"]["M4_inevitable_closure"],
        "cert_status": cert.get("status"),
        "lock_eligible_claimed": cert.get("lock_eligible"),
        "verdict": "HASH_OK_PARTIAL" if all(c["match"] for c in checks) else "HASH_MISMATCH",
    }
    out = ROOT / "results" / "CERTIFICATE_VERIFY.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["all_hashes_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
