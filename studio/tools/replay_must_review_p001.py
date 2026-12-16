"""Riproduce la misura P001. La chiusura non ha bisogno di Morph-it.

Dal tree Tracegen:
  python studio/tools/replay_must_review_p001.py
Morph-it locale serve solo alla parte sulle porte e alla GUI.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    os.environ["TRACEGEN_DATA_DIR"] = tempfile.mkdtemp(prefix="tg_p001_replay_")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.path.insert(0, str(ROOT))
    from studio.services import closed_corpus_oracle as OR
    from studio.services import closed_corpus_parse as PARSE

    rows = PARSE.load_csv()
    validation = PARSE.validate_rows(rows, PARSE.load_txt_lines())
    oracle = OR.full_oracle(rows)
    print("n", validation["n"], "ok", validation["ok"])
    print("blocchi_chiusi", oracle["blocks"]["closed_n"], "/", oracle["blocks"]["blocks_n"])
    print("senza_intrusi", oracle["best_closed"]["sentences"])
    for stat in oracle["signatures"]:
        print(
            "firma",
            ">".join(stat["signature"]),
            "frasi",
            stat["n"],
            "prodotto",
            stat["product"],
            "intrusi",
            stat["intruder_n"],
        )
    if not validation["ok"] or oracle["blocks"]["closed_n"] != 40:
        return 1
    if oracle["best_closed"]["sentences"] != 25:
        return 1
    print("ORACOLO_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
