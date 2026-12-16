"""Test pressione N=4: tutto,cambia,oggi,nasce con chiusure esatte len=3 R_FLEX."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.engine_k03 import analyze_sequence  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.analyze_k03 import analyze_config  # noqa: E402
from mcheck.three_valued import FALSE, TRUE  # noqa: E402


def main() -> int:
    db = load_db()
    forms = ["tutto", "cambia", "oggi", "nasce"]
    occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]
    pages = [{"page_id": f"p{i}", "occurrences": [o]} for i, o in enumerate(occ)]

    def closed_flex_exact3(seq: list[str]) -> str:
        # regola storica illustrativa: solo R_FLEX su INDEF+V1+ADV, len==3
        if len(seq) != 3:
            return FALSE
        r = analyze_sequence(db, seq)
        if r.get("status") == "PASS_IN_DOMAIN" and r.get("construction") == "FLEX":
            return TRUE
        return FALSE

    live = analyze_config(occ, closed_flex_exact3, pages=pages, min_len=3)
    # manual path accounting
    paths = list(itertools.permutations(forms))
    assert len(paths) == 24
    with_c, without = 0, 0
    details = []
    for p in paths:
        closed_at = None
        for k in range(1, 5):
            st = closed_flex_exact3(list(p[:k]))
            if st == TRUE:
                closed_at = k
                break
        if closed_at is not None:
            with_c += 1
        else:
            without += 1
        details.append({"path": list(p), "closed_at": closed_at})

    report = {
        "config": forms,
        "rule": "R_FLEX exact len=3 only",
        "n_paths": 24,
        "paths_with_closure": with_c,
        "paths_without_closure": without,
        "expected": {"with": 12, "without": 12, "M4": "M4_FALSE"},
        "matches_expected": with_c == 12 and without == 12 and live["M4_status"] == "M4_FALSE",
        "live_M4": live["M4_status"],
        "principle": (
            "Se tutte le chiusure hanno lunghezza esatta 3, ogni tripla fisicamente "
            "selezionabile deve essere chiusura valida in tutti gli ordini legali. "
            "Aggiungere 'nasce' crea triple {tutto,nasce,oggi} ecc. che non sono R_FLEX "
            "complete in tutti gli ordini del percorso completo N=4; M4 fallisce."
        ),
        "sample_fail_paths": [d for d in details if d["closed_at"] is None][:5],
    }
    (ROOT / "results" / "PRESSURE_N4_016.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"with": with_c, "without": without, "M4": live["M4_status"], "ok": report["matches_expected"]}, indent=2))
    return 0 if report["matches_expected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
