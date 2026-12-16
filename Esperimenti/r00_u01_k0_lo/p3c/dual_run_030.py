"""Dual-run: rigenera artefatti e confronta SHA contenuto (senza elapsed)."""
from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LAB = REPO / "Esperimenti" / "r00_u01_k0_lo"
P3C = LAB / "p3c"
OUT = P3C / "results"
PY = REPO / ".venv_tracegen" / "Scripts" / "python.exe"


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def normalize(raw: str) -> bytes:
    try:
        obj = json.loads(raw)

        def strip(o):
            if isinstance(o, dict):
                return {k: strip(v) for k, v in o.items() if k not in {"elapsed_s", "response_stats", "log"}}
            if isinstance(o, list):
                return [strip(x) for x in o]
            return o

        return json.dumps(strip(obj), sort_keys=True, ensure_ascii=False).encode("utf-8")
    except json.JSONDecodeError:
        return raw.encode("utf-8")


def capture(scripts: list[str], dest: Path) -> dict:
    dest.mkdir(parents=True, exist_ok=True)
    codes = {}
    for s in scripts:
        r = subprocess.run([str(PY), str(P3C / s)], cwd=str(LAB), capture_output=True)
        codes[s] = r.returncode
    keys = [
        "ALLSTART_PROOF_030.json",
        "EXACT_COVER_030.json",
        "FAMILIES_EDITORIAL_030.json",
        "PROFILES_OPERATIVE_030.json",
        "COMPARE_PROFILES_030.json",
        "ALTER_TESTS_030.json",
        "VERIFY_INDEPENDENT_030.json",
    ]
    hashes = {}
    for k in keys:
        src = OUT / k
        if src.exists():
            data = normalize(src.read_text(encoding="utf-8"))
            (dest / k).write_bytes(data)
            hashes[k] = sha_bytes(data)
    return {"codes": codes, "hashes": hashes}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    scripts = [
        "allstart_proof_030.py",
        "exact_cover_cpsat_030.py",
        "families_editorial_030.py",
        "profiles_operative_030.py",
        "compare_profiles_030.py",
        "alter_tests_030.py",
        "verify_independent_030.py",
    ]
    with tempfile.TemporaryDirectory() as td:
        ra = capture(scripts, Path(td) / "A")
        rb = capture(scripts, Path(td) / "B")
    stable = {k: ra["hashes"].get(k) == rb["hashes"].get(k) for k in set(ra["hashes"]) | set(rb["hashes"])}
    report = {
        "run_A": ra,
        "run_B": rb,
        "content_stable": stable,
        "all_content_stable": all(stable.values()) if stable else False,
        "NOTE": "Confronto SHA artefatti rigenerati (non copie statiche).",
    }
    (OUT / "DUAL_RUN_030.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"all_content_stable": report["all_content_stable"], "unstable": [k for k, v in stable.items() if not v]}, indent=2))
    return 0 if report["all_content_stable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
