"""Riesegue tutti i giudizi dello snapshot REV.F. Non e un campione."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for folder in [HERE.parent / "sources", *HERE.parents]:
    if (folder / "studio").is_dir():
        sys.path.insert(0, str(folder))
        break


def main() -> int:
    from studio.services.oracle_porte_revf_check import verify

    done = verify()
    print(json.dumps({
        "ok": done["ok"],
        "sizes": done["sizes"],
        "product": done["product"],
        "distinct_texts": done["distinct_texts"],
        "formal": done["formal"],
        "semantic": done["semantic"],
        "snapshot_sha256": done["snapshot_sha256"],
        "judgment_sha256": done["judgment_sha256"],
        "reasons": done["reasons"],
    }, ensure_ascii=False, indent=2))
    return 0 if done["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
