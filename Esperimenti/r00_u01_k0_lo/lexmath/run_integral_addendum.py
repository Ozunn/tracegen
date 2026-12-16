"""Runner addendum: profilazione integrale + bidirezionale + scoperta + metriche."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "p3c" / "results"
CAND = ROOT / "p3c" / "candidates"

from lexmath.bidirectional import profiles_to_candidate_thoughts, thoughts_to_profiles  # noqa: E402
from lexmath.discovery_cpsat import discover_book, discover_mini_demo  # noqa: E402
from lexmath.integral_profile import profile_all_candidates  # noqa: E402
from lexmath.resource_audit import write_audit  # noqa: E402


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    CAND.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    audit = write_audit(OUT / "RESOURCE_AUDIT_INTEGRAL.json")
    prof = profile_all_candidates()
    cards = prof.pop("cards")
    # dump schede individuali (100% candidate)
    (CAND / "INTEGRAL_CARDS.jsonl").write_text(
        "\n".join(json.dumps(v, ensure_ascii=False) for v in cards.values()) + "\n",
        encoding="utf-8",
    )
    # esempio cura: letture multiple
    cura = cards.get("cura") or next((c for c in cards.values() if c["form"]["value"] == "cura"), None)

    dir_a = thoughts_to_profiles(cards)
    dir_b = profiles_to_candidate_thoughts(cards, limit=120)
    (OUT / "BIDIR_A_THOUGHTS.json").write_text(
        json.dumps({"n": dir_a["n"], "sample": dir_a["rows"][:5]}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (OUT / "BIDIR_B_PROPOSALS.json").write_text(
        json.dumps(dir_b, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    discovery = discover_book(P=100, d=60, r=25, K=1, time_limit=15)
    demo = discover_mini_demo()
    (OUT / "DISCOVERY_CPSAT_INTEGRAL.json").write_text(
        json.dumps({"primary_100x60": discovery, "mini_demo": demo}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    metrics = {
        "dictionary_forms_n": prof["dictionary_forms_n"],
        "candidates_n": prof["candidates_n"],
        "candidates_profiled_n": prof["profiled_n"],
        "candidates_validated_n": prof["validated_n"],
        "readings_n": prof["readings_n"],
        "frames_pertinenti_n": prof["frames_pertinenti_n"],
        "senses_n": prof["senses_n"],
        "unknown_properties_n": prof["unknown_properties_n"],
        "operative_words_n": prof["operative_words_n"],
        "profile_coverage_pct": round(100.0 * prof["profiled_n"] / max(1, prof["candidates_n"]), 2),
        "validated_pct_of_candidates": round(100.0 * prof["validated_n"] / max(1, prof["candidates_n"]), 2),
        "empty_profiles_counted_as_complete": False,
        "goal_100pct_candidate_sheets": prof["profiled_n"] == prof["candidates_n"],
        "goal_100pct_ops_validated": False,  # all-start ancora bloccato sul patrimonio
        "cura_multiple_readings_n": (cura or {}).get("n_letture"),
        "cura_sample_categories": sorted({
            (r.get("category_hint") or r.get("tag") or "")
            for r in ((cura or {}).get("letture") or {}).get("value") or []
        }),
    }
    (OUT / "COMPLETENESS_METRICS_INTEGRAL.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    summary = {
        "elapsed_s": round(time.perf_counter() - t0, 4),
        "metrics": metrics,
        "resources": {k: {"integrated": v.get("integrated"), "limits": v.get("limits")} for k, v in audit.items()},
        "discovery_status": discovery.get("status"),
        "discovery_reason": (discovery.get("counterexample") or {}).get("reason"),
        "bidir_proposals_n": dir_b.get("proposals_n"),
        "auto_approved_formulations": 0,
        "single_active_book": True,
        "LOCK": False,
        "EDITORIALLY_APPROVED": False,
        "P3C_WINDOW_NOT_ADOPTED": True,
        "ALL_START_REQUIREMENT": True,
        "INTEGRAL_PROFILING_CONTRACT": True,
    }
    (OUT / "RUN_INTEGRAL_ADDENDUM.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
