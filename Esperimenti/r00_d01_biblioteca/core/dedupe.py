"""Deduplicazione esatta e normalizzata; varianti conservate come gruppo."""
from __future__ import annotations

import hashlib
import unicodedata
from typing import Dict, List, Tuple


def _key(text: str) -> str:
    s = unicodedata.normalize("NFC", text).casefold()
    s = " ".join(s.split())
    return s


def fingerprint(text: str) -> str:
    return hashlib.sha256(_key(text).encode("utf-8")).hexdigest()


def dedupe_records(records: List[dict]) -> Tuple[List[dict], List[dict]]:
    """Marca DUPLICATE i successivi con stesso fingerprint; conserva il primo VERIFIED."""
    seen: Dict[str, str] = {}
    kept = []
    dups = []
    for r in records:
        fp = fingerprint(r.get("normalized_text") or r.get("original_text") or "")
        r = dict(r)
        r["content_fingerprint"] = fp
        if fp in seen:
            r["quality_status"] = "DUPLICATE"
            r["duplicate_group"] = seen[fp]
            reasons = list(r.get("quality_reasons") or [])
            reasons.append("exact_normalized_duplicate")
            r["quality_reasons"] = reasons
            dups.append(r)
        else:
            seen[fp] = r["record_id"]
            r["duplicate_group"] = r["record_id"]
            kept.append(r)
    return kept, dups
