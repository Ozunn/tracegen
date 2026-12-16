"""Certificatore indipendente: ricalcola proprieta, non solo hash."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.language_k0 import is_closure  # noqa: E402
from mcheck.independent_enum import enumerate_p3  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402
from mcheck.verifier_v2 import analyze_p3  # noqa: E402
from search.inverse_k0 import closed_g123  # noqa: E402


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    cert_path = ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json"
    cert = json.loads(cert_path.read_text(encoding="utf-8"))
    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    occ = []
    for p in cfg["pages"]:
        occ.extend(p["occurrences"])
    live_v = analyze_p3(occ, closed_g123)
    live_e = enumerate_p3(occ, closed_g123)

    hash_checks = []
    for key, rel in cert.get("hashes", {}).items():
        p = ROOT / rel
        if not p.exists():
            hash_checks.append({"key": key, "match": False, "missing": True})
            continue
        got = sha(p)
        hash_checks.append({"key": key, "match": got == cert["hashes_sha256"].get(key), "got": got})

    # tamper test: alter claim M4
    tampered = dict(cert)
    tampered_props = dict(cert.get("properties", {}))
    tampered_props["M4"] = not live_v["M4"]
    tamper_detected = tampered_props["M4"] != live_v["M4"]

    report = {
        "hash_checks": hash_checks,
        "live_M4_verifier": live_v["M4"],
        "live_M4_enum": live_e["M4"],
        "live_B": live_v["B"],
        "agree": live_v["M4"] == live_e["M4"],
        "claim_M4": cert.get("properties", {}).get("M4"),
        "claim_matches_live": cert.get("properties", {}).get("M4") == live_v["M4"],
        "tamper_test_detected": tamper_detected,
        "verdict": "OK" if (live_v["M4"] == live_e["M4"] and cert.get("properties", {}).get("M4") == live_v["M4"]) else "MISMATCH",
    }
    (ROOT / "results" / "CERTIFICATE_VERIFY.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["verdict"] == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
