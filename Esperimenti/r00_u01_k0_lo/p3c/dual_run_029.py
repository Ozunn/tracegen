"""Dual-run: confronta output rigenerati (contenuto), non solo return code."""
from __future__ import annotations

import hashlib
import json
import shutil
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


def capture(scripts: list[str], dest: Path) -> dict:
    dest.mkdir(parents=True, exist_ok=True)
    codes = {}
    for s in scripts:
        r = subprocess.run([str(PY), str(P3C / s)], cwd=str(LAB), capture_output=True)
        codes[s] = r.returncode
    # copia artefatti chiave
    keys = [
        "REPRO_GPT_D40_029.json",
        "CPSAT_RUNS_029.json",
        "THOUGHTS_EDITORIAL_SUMMARY_029.json",
        "PROFILES_MATRIX_SUMMARY_029.json",
        "SCALE_ANALYSIS_029.json",
        "VERIFY_INDEPENDENT_029.json",
        "ALTER_TESTS_029.json",
        "P3C_CATALOG_ENGINE_TESTS_029.json",
    ]
    hashes = {}
    for k in keys:
        src = OUT / k
        if src.exists():
            raw = src.read_text(encoding="utf-8")
            # normalizza campi volatili (tempo) prima del confronto contenuto
            try:
                obj = json.loads(raw)

                def _strip(o):
                    if isinstance(o, dict):
                        return {kk: _strip(vv) for kk, vv in o.items() if kk not in {"elapsed_s"}}
                    if isinstance(o, list):
                        return [_strip(x) for x in o]
                    return o

                data = json.dumps(_strip(obj), sort_keys=True, ensure_ascii=False).encode("utf-8")
            except json.JSONDecodeError:
                data = raw.encode("utf-8")
            (dest / k).write_bytes(data)
            hashes[k] = sha_bytes(data)
    # bundle pages content
    for bname in ("p3c_rebuilt_d40_100distinct.json", "p3c_original_pilot_200.json"):
        bp = LAB / "book_studio" / "bundles" / bname
        if bp.exists():
            data = bp.read_bytes()
            (dest / bname).write_bytes(data)
            hashes[bname] = sha_bytes(data)
    return {"codes": codes, "hashes": hashes}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    scripts = [
        "thoughts_editorial_029.py",
        "reproduce_gpt_d40_029.py",
        "cpsat_book_029.py",
        "scale_analysis_029.py",
        "verify_independent_029.py",
        "alter_tests_029.py",
        "test_p3c_catalog_029.py",
    ]
    with tempfile.TemporaryDirectory() as td:
        a = Path(td) / "A"
        b = Path(td) / "B"
        ra = capture(scripts, a)
        rb = capture(scripts, b)
    stable = {k: ra["hashes"].get(k) == rb["hashes"].get(k) for k in set(ra["hashes"]) | set(rb["hashes"])}
    report = {
        "run_A": ra,
        "run_B": rb,
        "content_stable": stable,
        "all_content_stable": all(stable.values()) if stable else False,
        "codes_A_zero": all(v == 0 for v in ra["codes"].values()),
        "codes_B_zero": all(v == 0 for v in rb["codes"].values()),
        "NOTE": "Confronto SHA256 degli artefatti, non solo exit code.",
    }
    (OUT / "DUAL_RUN_029.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "all_content_stable": report["all_content_stable"],
        "unstable": [k for k, v in stable.items() if not v],
        "codes_ok": report["codes_A_zero"] and report["codes_B_zero"],
    }, indent=2))
    return 0 if report["all_content_stable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
