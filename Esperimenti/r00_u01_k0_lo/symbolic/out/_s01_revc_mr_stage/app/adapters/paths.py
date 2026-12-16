"""Percorsi verso laboratorio e dati reali."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "Esperimenti" / "r00_u01_k0_lo"
STUDIO = LAB / "book_studio"
BUNDLES = STUDIO / "bundles"
CATALOG = LAB / "catalog"
LEXDATA = LAB / "lexobj" / "data"
RESULTS = LAB / "results"
P3C = LAB / "p3c"
P3C_RESULTS = P3C / "results"
P3C_CANDIDATES = P3C / "candidates"
P3C_THOUGHTS = P3C / "thoughts"
P3C_POLICY = P3C / "policy"
EVERGREEN = ROOT / "Evergreen"


def ensure_lab_on_path() -> Path:
    import sys

    s = str(LAB)
    if s not in sys.path:
        sys.path.insert(0, s)
    return LAB
