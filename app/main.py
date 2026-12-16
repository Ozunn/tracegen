"""Launcher produzione: solo Editorial Studio QML (035 REV.A). Vecchia GUI non accessibile."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Nessun import della shell Widgets storica / views legacy.


def main() -> int:
    from studio.main import main as studio_main

    return studio_main()


if __name__ == "__main__":
    raise SystemExit(main())
