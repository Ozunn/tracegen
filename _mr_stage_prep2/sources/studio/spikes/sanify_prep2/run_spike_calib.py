"""Spike isolato PREP.2: baseline corpus_ocr vs riparazioni calibrate su 111 casi.

Non tocca Libreria live, blacklist, Lock, B000. Vendor solo sotto spikes/sanify_prep2/vendor.
"""
from __future__ import annotations

import json
import sqlite3
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))

from studio.spikes.sanify_prep2.sanify_baselines import (  # noqa: E402
    b0_corpus_ocr,
    b1_ftfy,
    b2_rules,
    b3_rapidfuzz_morph,
    b4_pysbd_units,
    cer,
    morph_buckets,
    norm,
    try_import,
    wer,
)

CALIB = ROOT / "studio" / "data" / "goldprep" / "sanify_calib" / "SANIFY_CALIBRAZIONE.jsonl"
MORPH = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "p3c" / "data" / "morphit_048.sqlite"
OUT_DIR = Path(__file__).resolve().parent / "out"


def load_morph_forms(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    con = sqlite3.connect(str(path))
    try:
        rows = con.execute("SELECT form FROM morph").fetchall()
    except sqlite3.Error as exc:
        tables = con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        raise RuntimeError(f"morph schema unexpected: {tables}; {exc}") from exc
    finally:
        con.close()
    return {str(r[0]).lower() for r in rows if r and r[0]}


def dep_probe() -> dict:
    out = {}
    for name in (
        "ftfy",
        "rapidfuzz",
        "pysbd",
        "symspellpy",
        "lingua",
        "fasttext",
        "language_tool_python",
    ):
        mod, ok, err = try_import(name)
        ver = getattr(mod, "__version__", None) if ok else None
        out[name] = {"available": ok, "version": ver, "error": err}
    out["morphit_sqlite"] = {
        "available": MORPH.is_file(),
        "path": str(MORPH.relative_to(ROOT)).replace("\\", "/"),
    }
    out["tesseract"] = {"available": False, "note": "NOT_TESTED_no_scan_batch_in_prep2"}
    out["ocrd"] = {"available": False, "note": "methodology_only_not_runtime"}
    return out


def _score_row(row: dict, out: dict) -> dict:
    raw = row.get("raw") or ""
    ref = row.get("reference_text")
    exp = row.get("expected_action")
    mut = row.get("mutation")
    hyp = out.get("text") or ""
    act = out.get("action")
    detail = {
        "id": row.get("id"),
        "mutation": mut,
        "expected": exp,
        "action": act,
        "exact": False,
        "cer": None,
    }
    metrics = {
        "has_ref": ref is not None,
        "exact": False,
        "cer": 0.0,
        "wer": 0.0,
        "repairable": mut
        in ("SPLIT_WORD", "DIGIT_SUBSTITUTION", "INSERT_EDITORIAL_META"),
        "exact_repairable": False,
        "healthy_regressed": False,
        "meaning_risk": False,
        "action_ok": False,
        "false_repair_on_abstain": False,
    }
    if ref is not None:
        nr, nh = norm(ref), norm(hyp)
        c = cer(nr, nh)
        w = wer(nr, nh)
        hit = nr == nh
        detail["exact"] = hit
        detail["cer"] = round(c, 4)
        metrics.update({"exact": hit, "cer": c, "wer": w})
        if metrics["repairable"] and hit:
            metrics["exact_repairable"] = True
        if mut is None and row.get("reference_status") == "AUTHORING_GPT_CANDIDATE":
            if nh != nr and act not in ("KEEP", "NEEDS_CONTEXT"):
                metrics["healthy_regressed"] = True
        if c > 0.15 and act != "NEEDS_CONTEXT" and not hit:
            metrics["meaning_risk"] = True
    if exp == "NEEDS_CONTEXT":
        if act == "NEEDS_CONTEXT":
            metrics["action_ok"] = True
        elif out.get("changed"):
            metrics["false_repair_on_abstain"] = True
    elif exp == "KEEP" and act == "KEEP":
        metrics["action_ok"] = True
    elif exp in ("PROPOSE_REPAIR", "REPAIR_CANDIDATE", "AUTO_SAFE") and act in (
        "PROPOSE_REPAIR",
        "AUTO_SAFE",
    ):
        metrics["action_ok"] = True
    elif exp and act == exp:
        metrics["action_ok"] = True
    return {"detail": detail, "metrics": metrics}


def evaluate(rows: list[dict], forms: set[str]) -> dict:
    buckets = morph_buckets(forms)
    pipelines = {
        "B0": lambda r: b0_corpus_ocr(r["raw"]),
        "B1": lambda r: b1_ftfy(r["raw"]),
        "B2": lambda r: b2_rules(r["raw"], forms),
        "B3": lambda r: b3_rapidfuzz_morph(r["raw"], forms, buckets),
    }
    report: dict = {"n": len(rows), "by_pipeline": {}, "by_mutation": {}, "deps": {}}
    for name, fn in pipelines.items():
        t0 = time.perf_counter()
        totals = defaultdict(float)
        details = []
        n_ref = n_repairable = 0
        for row in rows:
            scored = _score_row(row, fn(row))
            m = scored["metrics"]
            details.append(scored["detail"])
            if m["has_ref"]:
                n_ref += 1
                totals["exact"] += int(m["exact"])
                totals["cer"] += m["cer"]
                totals["wer"] += m["wer"]
                totals["meaning_risk"] += int(m["meaning_risk"])
                totals["healthy_regressed"] += int(m["healthy_regressed"])
            if m["repairable"]:
                n_repairable += 1
                totals["exact_repairable"] += int(m["exact_repairable"])
            totals["action_ok"] += int(m["action_ok"])
            totals["false_repair_on_abstain"] += int(m["false_repair_on_abstain"])
        report["by_pipeline"][name] = {
            "seconds": round(time.perf_counter() - t0, 4),
            "exact_vs_ref": int(totals["exact"]),
            "n_with_ref": n_ref,
            "exact_rate_ref": round(totals["exact"] / max(1, n_ref), 4),
            "exact_repairable": int(totals["exact_repairable"]),
            "n_repairable": n_repairable,
            "exact_repairable_rate": round(
                totals["exact_repairable"] / max(1, n_repairable), 4
            ),
            "mean_cer": round(totals["cer"] / max(1, n_ref), 4),
            "mean_wer": round(totals["wer"] / max(1, n_ref), 4),
            "action_matchish": int(totals["action_ok"]),
            "false_repair_on_abstain": int(totals["false_repair_on_abstain"]),
            "healthy_regressed": int(totals["healthy_regressed"]),
            "meaning_risk_cer_gt_015": int(totals["meaning_risk"]),
        }
        if name == "B2":
            by_m: dict = defaultdict(lambda: {"n": 0, "exact": 0})
            for d in details:
                key = d["mutation"] or "NONE"
                by_m[key]["n"] += 1
                if d["exact"]:
                    by_m[key]["exact"] += 1
            report["by_mutation"]["B2"] = dict(by_m)
            report["sample_misses_B2"] = [
                d for d in details if d.get("cer") and d["cer"] > 0 and not d["exact"]
            ][:12]
    report["pysbd_probe"] = [
        {"id": row["id"], **b4_pysbd_units(row["raw"])} for row in rows[:15]
    ]
    return report


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = [
        json.loads(line)
        for line in CALIB.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    forms = load_morph_forms(MORPH)
    deps = dep_probe()
    t0 = time.perf_counter()
    report = evaluate(rows, forms)
    report["deps"] = deps
    report["morph_forms"] = len(forms)
    report["wall_seconds"] = round(time.perf_counter() - t0, 4)
    report["note"] = (
        "Calibrazione train_cal only; nessun hold-out. "
        "B3 RapidFuzz e' PROPOSE_REPAIR non AUTO_SAFE."
    )
    out_path = OUT_DIR / "spike_calib_report.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Spike sanificazione PREP.2 — report",
        "",
        f"Casi: {report['n']} | Morph-it forms: {len(forms)} | wall_s: {report['wall_seconds']}",
        "",
        "## Pipeline",
    ]
    for name, block in report["by_pipeline"].items():
        lines.append(
            f"- {name}: exact_ref={block['exact_vs_ref']}/{block['n_with_ref']} "
            f"({block['exact_rate_ref']}); repairable={block['exact_repairable']}/"
            f"{block['n_repairable']} ({block['exact_repairable_rate']}); "
            f"CER={block['mean_cer']} WER={block['mean_wer']}; "
            f"false_abstain_repair={block['false_repair_on_abstain']}; "
            f"s={block['seconds']}"
        )
    lines.append("")
    lines.append("## Dipendenze spike")
    for k, v in deps.items():
        lines.append(f"- {k}: {v}")
    (OUT_DIR / "spike_calib_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "out": str(out_path), **report["by_pipeline"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
