"""Esegue G1B su benchmark_b con metriche separate (UNKNOWN non nascosti)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verifier.g1_engine import verify


def score(rows: list[dict]) -> dict:
    tp = tn = fp = fn = 0
    pos_unk = neg_unk = ood = timeout = 0
    detail = []
    ref_pos = sum(1 for r in rows if r.get("label") == "PASS")
    ref_neg = sum(1 for r in rows if r.get("label") == "FAIL")
    for r in rows:
        if r.get("text") is None:
            continue
        got = verify(r["text"])["status"]
        exp = r["label"]
        detail.append({**r, "got": got})
        if got == "TIMEOUT":
            timeout += 1
            continue
        if got == "OUT_OF_DOMAIN":
            ood += 1
            if exp == "OUT_OF_DOMAIN":
                tn += 1  # corretto rifiuto di dominio come negativo soft
            elif exp == "PASS":
                pos_unk += 1
            else:
                neg_unk += 1
            continue
        if got == "UNKNOWN":
            if exp == "PASS":
                pos_unk += 1
            else:
                neg_unk += 1
            continue
        if exp == "PASS" and got == "PASS":
            tp += 1
        elif exp == "FAIL" and got == "FAIL":
            tn += 1
        elif exp == "FAIL" and got == "PASS":
            fp += 1
        elif exp == "PASS" and got == "FAIL":
            fn += 1
        elif exp == "OUT_OF_DOMAIN" and got != "PASS":
            tn += 1
        elif exp == "OUT_OF_DOMAIN" and got == "PASS":
            fp += 1
    decided = tp + tn + fp + fn
    prec = tp / (tp + fp) if (tp + fp) else None
    rec = tp / (tp + fn) if (tp + fn) else None
    fpr = fp / (fp + tn) if (fp + tn) else None
    return {
        "ref_pos": ref_pos,
        "ref_neg": ref_neg,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "pos_unknown_or_ood": pos_unk,
        "neg_unknown_or_ood": neg_unk,
        "ood": ood,
        "timeout": timeout,
        "decided": decided,
        "precision": prec,
        "recall": rec,
        "false_positive_rate": fpr,
        "detail": detail,
    }


def main() -> int:
    path = ROOT / "benchmark" / "benchmark_b.jsonl"
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    by = {}
    for s in sorted({r["set"] for r in rows}):
        block = [r for r in rows if r["set"] == s and r.get("text")]
        if not block:
            by[s] = {"n": 0, "note": "reserved/empty"}
            continue
        by[s] = score(block)
    slim = {k: {kk: vv for kk, vv in v.items() if kk != "detail"} for k, v in by.items()}
    out = ROOT / "results_b"
    out.mkdir(exist_ok=True)
    (out / "G1B_BENCHMARK.json").write_text(json.dumps(slim, indent=2) + "\n", encoding="utf-8")
    (out / "G1B_BENCHMARK_FULL.json").write_text(json.dumps(by, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(slim, indent=2))
    fps = slim.get("HISTORICAL_REGRESSION", {}).get("fp", 0)
    return 0 if fps == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
