"""Dual-run indipendente 022."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def once(tag: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / "run_k0_022.py")], cwd=str(ROOT), capture_output=True, text=True)
    rep = json.loads((ROOT / "results" / "RUN_K0_022.json").read_text(encoding="utf-8"))
    lim = json.loads((ROOT / "results" / "PAGE_DIVERSITY_LIMITS_022.json").read_text(encoding="utf-8"))
    studio = json.loads((ROOT / "results" / "TEST_BOOK_STUDIO_022.json").read_text(encoding="utf-8"))
    return {
        "tag": tag,
        "rc": p.returncode,
        "all_rc0": rep.get("all_rc0"),
        "mono26": lim["monofamily_max"]["verified"],
        "trap": lim["mixed_p1_trap"]["unrecoverable_within_H4"],
        "studio_pass": studio.get("passed") == studio.get("n"),
        "n_configs": len(rep.get("studio_configs") or []),
    }


def main() -> int:
    a = once("A")
    b = once("B")
    ok = (
        a["rc"] == 0 and b["rc"] == 0
        and a["all_rc0"] and b["all_rc0"]
        and a["mono26"] == b["mono26"] is True
        and a["trap"] == b["trap"] is True
        and a["studio_pass"] and b["studio_pass"]
        and a["n_configs"] == b["n_configs"]
    )
    out = {"A": a, "B": b, "match": ok}
    (ROOT / "results" / "DUAL_RUN_022.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
