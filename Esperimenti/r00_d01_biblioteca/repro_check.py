"""Riproducibilita: stesso snapshot => stessi fingerprint record."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from adapters.wikisource_leopardi import extract_all
from core.dedupe import fingerprint

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def main() -> None:
    a = extract_all()
    b = extract_all()
    fa = [fingerprint(r["normalized_text"]) for r in a]
    fb = [fingerprint(r["normalized_text"]) for r in b]
    ids_a = [r["record_id"] for r in a]
    ids_b = [r["record_id"] for r in b]
    same = fa == fb and ids_a == ids_b
    # confronto con corpus salvato se presente
    saved = ROOT / "corpus" / "verified.jsonl"
    match_saved = None
    if saved.exists():
        rows = [
            json.loads(l)
            for l in saved.read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        # ignora created_at
        saved_fp = sorted(fingerprint(r["normalized_text"]) for r in rows)
        cur_fp = sorted(
            fingerprint(r["normalized_text"])
            for r in a
            if r["quality_status"] == "VERIFIED"
        )
        match_saved = saved_fp == cur_fp
    report = {
        "double_extract_identical": same,
        "n": len(a),
        "match_saved_verified": match_saved,
        "PROPERTY_PASS": same and (match_saved is not False),
        "corpus_hash": hashlib.sha256("".join(fa).encode()).hexdigest(),
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "repro_check.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
