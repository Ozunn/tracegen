"""Selezione curatoriale Dhammapada e Zen (proposta, non G3)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Biblioteca" / "SOURCE_LIBRARY" / "CORPUS_APPROVED.jsonl"
OUT = ROOT / "Biblioteca" / "SOURCE_LIBRARY" / "SELECTION_DHP_ZEN.jsonl"

KEEP_KW = [
    "mind", "aware", "self", "compassion", "listen", "patience", "change",
    "desire", "attachment", "suffer", "free", "balance", "anger", "hate",
    "love", "thought", "silence", "still", "empty", "path", "wise", "fool",
    "heart", "peace", "fear", "grief", "joy", "friend",
]
DROP_KW = [
    "brahmin", "hell", "heaven realm", "rebirth as", "ritual", "worship",
    "inferior caste", "superior birth", "punish", "demon", "convert",
]


def classify_dhp(text: str) -> tuple[str, str]:
    low = text.casefold()
    drop_hits = [k for k in DROP_KW if k in low]
    keep_hits = [k for k in KEEP_KW if k in low]
    if drop_hits and not keep_hits:
        return "EDITORIAL_EXCLUSION_PROPOSED", f"keywords={drop_hits}"
    if drop_hits and keep_hits:
        return "CONTEXT_REQUIRED", f"keep={keep_hits}; drop={drop_hits}"
    if keep_hits:
        return "EDITORIAL_CANDIDATE", f"keywords={keep_hits}"
    return "EDITORIAL_UNKNOWN", "no_keyword_match"


def classify_zen(rec: dict) -> tuple[str, str]:
    if rec.get("unit_role") == "preface_or_comment":
        return "CONTEXT_REQUIRED", "preface_or_comment"
    if rec.get("collection_id") == "zen_wumenguan_zh":
        return "CONTEXT_REQUIRED", "duplicate_witness_of_gateless; prefer_primary_selection"
    text = rec.get("normalized_text", "")
    if len(text) < 40:
        return "EDITORIAL_UNKNOWN", "too_short"
    if any(x in text for x in ["？", "?", "無", "空"]):
        return "EDITORIAL_CANDIDATE", "paradox_or_emptiness_signal"
    return "EDITORIAL_CANDIDATE", "koan_block_kept_with_context"


def main() -> None:
    out = []
    with SRC.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            cid = r["collection_id"]
            if cid == "buddhism_dhp_en_sujato":
                st, why = classify_dhp(r["normalized_text"])
            elif cid.startswith("zen_"):
                st, why = classify_zen(r)
            else:
                continue
            out.append(
                {
                    "record_id": r["record_id"],
                    "collection_id": cid,
                    "locator": r["source_locator"],
                    "selection_status": st,
                    "selection_reason": why,
                    "text_preview": r["normalized_text"][:180],
                }
            )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    counts = {}
    for r in out:
        counts[r["selection_status"]] = counts.get(r["selection_status"], 0) + 1
    print(json.dumps({"n": len(out), "counts": counts}, indent=2))


if __name__ == "__main__":
    main()
