"""Esegue G1 su benchmark DEV/VAL/HELD_OUT con metriche separate."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "verifier"))
from g1_verifier import verify  # noqa: E402


def score(rows: list[dict]) -> dict:
    tp = tn = fp = fn = unk = ood = 0
    detail = []
    for r in rows:
        text = r["text"]
        expected = r["label"]
        got_raw = verify(text)
        got = got_raw["status"]
        # OUT_OF_DOMAIN: se mixed/non-it nei token o pattern noti
        if expected == "OUT_OF_DOMAIN":
            # G1 feature verifier: trattiamo UNKNOWN o FAIL come accettabili per OOD
            # (non devono diventare PASS)
            ok = got != "PASS"
            if got == "PASS":
                fp += 1
            else:
                ood += 1
            detail.append({**r, "got": got, "match_ood": ok, "detail": got_raw})
            continue
        if expected == "UNKNOWN":
            if got == "UNKNOWN":
                unk += 1
            elif got == "PASS":
                fp += 1
            else:
                unk += 1  # FAIL su UNKNOWN atteso: ancora fuori dominio stretto
            detail.append({**r, "got": got, "detail": got_raw})
            continue
        if got == "UNKNOWN":
            unk += 1
        elif expected == "PASS" and got == "PASS":
            tp += 1
        elif expected == "FAIL" and got == "FAIL":
            tn += 1
        elif expected == "FAIL" and got == "PASS":
            fp += 1
        elif expected == "PASS" and got == "FAIL":
            fn += 1
        else:
            unk += 1
        detail.append({**r, "got": got, "detail": got_raw})
    return {
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "unknown": unk,
        "ood_handled": ood,
        "n": len(rows),
        "detail": detail,
    }


def main() -> int:
    path = ROOT / "benchmark" / "benchmark_full.jsonl"
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_set = {}
    for s in ("DEVELOPMENT", "VALIDATION", "HELD_OUT"):
        by_set[s] = score([r for r in rows if r["set"] == s])
    # minimal pairs
    pairs = json.loads((ROOT / "benchmark" / "minimal_pairs.json").read_text(encoding="utf-8"))
    pair_rows = []
    for p in pairs:
        g = verify(p["good"])
        b = verify(p["bad"])
        pair_rows.append(
            {
                **p,
                "good_status": g["status"],
                "bad_status": b["status"],
                "pair_ok": g["status"] == "PASS" and b["status"] == "FAIL",
            }
        )
    report = {
        "by_set": {k: {kk: vv for kk, vv in v.items() if kk != "detail"} for k, v in by_set.items()},
        "held_out_fp": by_set["HELD_OUT"]["fp"],
        "minimal_pairs": pair_rows,
        "independence": (
            "Etichette gold scritte a mano nel benchmark; G1 non le legge come whitelist. "
            "GF non e' usato in questo runner."
        ),
    }
    # full detail
    full = {k: v for k, v in by_set.items()}
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "G1_BENCHMARK.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "G1_BENCHMARK_FULL.json").write_text(json.dumps(full, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report["by_set"], indent=2))
    print("minimal_pairs_ok", sum(1 for p in pair_rows if p["pair_ok"]), "/", len(pair_rows))
    return 0 if report["held_out_fp"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
