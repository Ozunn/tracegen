"""Registra hash Morph-it! o stato FIXTURE_ONLY."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = [
    ROOT.parent / "r00_lingua" / ".cache" / "current_version" / "morph-it_048.txt",
    ROOT.parent / "r00_d01_biblioteca" / "vendor" / "morph_it" / "morph-it_048.txt",
]
MINI = ROOT / "fixtures" / "morph_it_mini.txt"
OUT = ROOT / "results" / "MORPHIT_HASH.json"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    OUT.parent.mkdir(exist_ok=True)
    found = None
    for c in CANDIDATES:
        if c.exists():
            found = c
            break
    if found:
        report = {
            "status": "FULL_DICTIONARY",
            "path": str(found),
            "bytes": found.stat().st_size,
            "sha256": sha256(found),
            "version": "048",
            "install_doc": "docs/MORPHIT_REPRO.md",
        }
    else:
        report = {
            "status": "FIXTURE_ONLY",
            "path": str(MINI) if MINI.exists() else None,
            "sha256": sha256(MINI) if MINI.exists() else None,
            "warning": "Morph-it! completo assente: NON dichiarare PASS globale laboratorio",
            "install_doc": "docs/MORPHIT_REPRO.md",
        }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
