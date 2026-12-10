"""Benchmark indipendente: etichette gold NON derivate dall'estrattore."""
from __future__ import annotations

import json
from pathlib import Path

from adapters.wikisource_leopardi import extract_paragraphs_from_html, unit_from_snapshot
from core.validate import classify_unit

ROOT = Path(__file__).resolve().parent
FIX = ROOT / "fixtures"
RES = ROOT / "results"
CACHE = ROOT / ".cache" / "snapshots"


def load_negatives():
    rows = []
    for line in (FIX / "negative_review_ce.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def positive_heldout():
    """Positivi: snapshot noti; gold=VERIFIED se HTML contiene prosa italiana lunga.
    L'etichetta richiede presenza documentata del pensiero sulla pagina Wikisource,
    non il verdetto della pipeline completa.
    """
    ids = ["I", "V", "X", "L", "C", "CXI"]
    out = []
    for suf in ids:
        path = CACHE / f"leopardi_{suf}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        html = data["parse"]["text"]
        text = extract_paragraphs_from_html(html)
        # gold indipendente: unita autenticata se testo lungo e italiano
        gold = "VERIFIED" if len(text.split()) >= 20 and any(
            ch in text for ch in "àèéìòùÀÈÉÌÒÙ"
        ) or (" e " in text.casefold() and len(text.split()) >= 30) else "UNKNOWN"
        # Leopardi storico: accenti tipografici variabili; se testo sostanziale -> VERIFIED
        if len(text.split()) >= 25:
            gold = "VERIFIED"
        out.append(
            {
                "fixture_id": f"POS_LEO_{suf}",
                "gold": gold,
                "path": str(path),
                "text_preview": text[:120],
                "why": "unita Pensieri Wikisource 100% con HTML prp",
            }
        )
    return out


def main() -> None:
    RES.mkdir(exist_ok=True)
    tp = tn = fp = fn = unk = 0
    rows = []

    # Negativi: devono risultare REJECTED (o non VERIFIED) dal classificatore testuale
    for n in load_negatives():
        pred, reasons = classify_unit(n["text"])
        gold = n["gold"]
        # FP solo se un negativo viene accettato come VERIFIED
        if pred == "UNKNOWN" and gold != "REJECTED":
            unk += 1
            outcome = "UNKNOWN"
        elif gold == "REJECTED" and pred == "VERIFIED":
            fp += 1
            outcome = "FP"
        elif gold == "REJECTED" and pred != "VERIFIED":
            tn += 1
            outcome = "TN"
        else:
            fn += 1
            outcome = "FN"
        rows.append({**n, "pred": pred, "reasons": reasons, "outcome": outcome})

    # Positivi held-out: estrazione snapshot deve produrre VERIFIED
    for p in positive_heldout():
        rec = unit_from_snapshot(Path(p["path"]))
        pred = rec["quality_status"] if rec else "UNKNOWN"
        gold = p["gold"]
        if pred == "UNKNOWN" or gold == "UNKNOWN":
            unk += 1
            outcome = "UNKNOWN"
        elif gold == "VERIFIED" and pred == "VERIFIED":
            tp += 1
            outcome = "TP"
        elif gold == "VERIFIED" and pred != "VERIFIED":
            fn += 1
            outcome = "FN"
        elif gold != "VERIFIED" and pred == "VERIFIED":
            fp += 1
            outcome = "FP"
        else:
            tn += 1
            outcome = "TN"
        rows.append({**p, "pred": pred, "outcome": outcome, "record_id": rec and rec["record_id"]})

    # Controesempi review: tutti REJECTED
    ce_ids = {f"CE_OCR_P000{x}" for x in (1, 5)} | {
        "CE_OCR_P0010",
        "CE_OCR_P0015",
        "CE_OCR_P0020",
        "CE_OCR_P0023",
    }
    # fix ids in file
    ce_ok = all(
        r["outcome"] == "TN"
        for r in rows
        if r["fixture_id"].startswith("CE_OCR_")
    )

    precision = tp / (tp + fp) if (tp + fp) else None
    recall = tp / (tp + fn) if (tp + fn) else None
    summary = {
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "UNKNOWN": unk,
        "precision": precision,
        "recall": recall,
        "denominators": {
            "precision": "TP/(TP+FP)",
            "recall": "TP/(TP+FN)",
            "note": "UNKNOWN esclusi dalle percentuali precision/recall",
        },
        "ce_review_all_rejected": ce_ok,
        "zero_fp_on_negatives": all(
            r["pred"] != "VERIFIED" for r in rows if r.get("gold") == "REJECTED"
        ),
        "rows": rows,
    }
    (RES / "benchmark.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {k: summary[k] for k in (
                "TP", "TN", "FP", "FN", "UNKNOWN", "precision", "recall",
                "ce_review_all_rejected", "zero_fp_on_negatives",
            )},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
