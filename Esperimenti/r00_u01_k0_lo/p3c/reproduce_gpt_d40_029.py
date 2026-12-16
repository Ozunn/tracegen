"""Riproduce la prova GPT: 100 pagine densita 40 sul catalogo ricostruito 028."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
OUT = ROOT / "p3c" / "results"

from cpsat_book_029 import load_catalog, solve, write_bundle  # noqa: E402
from p3c_core_029 import continuation_sets, coverage_stats  # noqa: E402


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sentences, src = load_catalog("rebuilt028")
    stats = coverage_stats(sentences)
    cont = continuation_sets(sentences)
    sing = sorted({next(iter(s)) for s in cont if len(s) == 1})
    # verifica claim GPT: 12 singleton + verso
    claim = {
        "forms_42": stats["D"] == 42,
        "formulations_390": len(sentences) == 390,
        "cont_sets_incl_root": len(continuation_sets(sentences, include_closed=False)) + (1 if True else 0),
        "singletons_12": len(sing) == 12,
        "singletons": sing,
        "verso_needed": "verso" in stats["forms"] and "verso" not in sing,
    }
    # continuation sets including root: use all open + check root separately
    from collections import defaultdict
    nxt = defaultdict(set)
    closed = set(sentences)
    for s in sentences:
        for i in range(len(s)):
            nxt[tuple(s[:i])].add(s[i])
    sets_all = {frozenset(v) for v in nxt.values() if v}
    claim["continuation_sets_including_root"] = len(sets_all)
    claim["sets_23"] = len(sets_all) == 23

    r = solve("rebuilt028", 100, 40, K=1)
    if r.get("pages"):
        write_bundle(r, "p3c_rebuilt_d40_100distinct", sentences)
    report = {
        "claim_checks": claim,
        "compatible_enumerated": r.get("compatible_pages_enumerated"),
        "gpt_claimed_compatible": 433,
        "status": r.get("status"),
        "unique_selected": r.get("unique_content_selected"),
        "verification": r.get("verification"),
        "K_EFFECTIVE": r.get("K_EFFECTIVE"),
        "stats": r.get("stats"),
        "NOTE": "Controllo combinatorio, NON candidato editoriale.",
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "REPRO_GPT_D40_029.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "status": report["status"],
        "compat": report["compatible_enumerated"],
        "unique": report["unique_selected"],
        "verify_ok": (report.get("verification") or {}).get("ok"),
        "sets": claim["continuation_sets_including_root"],
        "singletons": len(sing),
    }, indent=2))
    return 0 if report["status"] in {"OPTIMAL", "FEASIBLE"} and (report.get("verification") or {}).get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
