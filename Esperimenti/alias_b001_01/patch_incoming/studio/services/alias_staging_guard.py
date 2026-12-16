"""Pure deterministic guard. No database or parser required.
Staging must never feed production; this is not an approval operation.
"""
from __future__ import annotations
import hashlib
import json
import unicodedata
from pathlib import Path

BLOCKED = {"candidato", "candidate", "ai_proposed", "staging_candidate",
           "revisione", "review", "pending_review", "defer_context",
           "excluded_this_wave", "rejected", "rifiutato", "sospeso_black",
           "draft", "bozza"}


def canon(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).casefold()
                    .replace("’", "'").split())


def block_reason(alias: dict, source: dict | None = None, *, require_source=False) -> str:
    """Extra veto, never an authorization. Invoke before existing Lock logic.
    At pool construction require_source=True and pass the actual parent record.
    """
    if not isinstance(alias, dict) or (require_source and not isinstance(source, dict)):
        return "MISSING_PARENT_OR_ALIAS"
    for row in (alias, source):
        if row is None:
            continue
        if not isinstance(row, dict):
            return "INVALID_RECORD"
        if row.get("staging_lot") or row.get("production_allowed") is False:
            return "STAGING_ONLY"
        if row.get("productive") is False:
            return "NOT_PRODUCTIVE"
        for field in ("status", "preview_state"):
            val = row.get(field)
            if val is not None and (not isinstance(val, str) or canon(val) in BLOCKED):
                return "NON_ELIGIBLE_STATE"
    return ""


def read_index(path: Path, expected_sha: str) -> dict:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_sha:
        raise ValueError("SOURCE_INDEX_HASH_MISMATCH")
    obj = json.loads(data)
    if not isinstance(obj, dict) or len(obj) != 928:
        raise ValueError("SOURCE_INDEX_INVALID")
    return obj


def source_errors(proposed: list, decisions: list, frozen: dict) -> list[str]:
    """Validate complete provenance against frozen B001, not self-declared rights.
    Source metadata integrity is NOT legal clearance.
    """
    errors = []
    if not proposed or not isinstance(proposed, list) or not isinstance(decisions, list):
        return ["EMPTY_OR_INVALID_BATCH"]
    if not all(isinstance(d, dict) for d in decisions):
        return ["INVALID_DECISION"]
    ids = [d.get("source_id") for d in decisions]
    if not all(isinstance(i, str) and i for i in ids) or len(set(ids)) != len(ids):
        return ["INVALID_DECISION_IDS"]
    if set(ids) != set(frozen):
        return ["DECISION_SCOPE_MISMATCH"]
    by_src = dict(zip(ids, decisions))
    consumed = set()
    output_ids = set()
    texts = set()
    fields = ("author", "source_title", "source_url", "edition", "license", "rights", "provenance", "source_text_sha256")
    for row in proposed:
        if not isinstance(row, dict):
            errors.append("INVALID_ROW")
            continue
        ident = row.get("id")
        text = row.get("text")
        if not isinstance(ident, str) or not ident.strip() or ident != ident.strip() or ident in output_ids:
            errors.append("INVALID_OR_DUPLICATE_OUTPUT_ID")
            continue
        output_ids.add(ident)
        if not isinstance(text, str) or not canon(text) or canon(text) in texts:
            errors.append(ident + ":EMPTY_OR_DUPLICATE_TEXT")
        else:
            texts.add(canon(text))
        src = row.get("source_ids")
        links = row.get("sources")
        if (not isinstance(src, list) or not src or not all(isinstance(s, str) and s in frozen for s in src)
                or len(set(src)) != len(src) or not isinstance(links, list)
                or not all(isinstance(l, dict) for l in links)):
            errors.append(ident + ":INVALID_PROVENANCE")
            continue
        linkids = [l.get("id") for l in links]
        if not all(isinstance(s, str) for s in linkids) or len(linkids) != len(src) or set(linkids) != set(src):
            errors.append(ident + ":SOURCE_LINK_MISMATCH")
            continue
        for link in links:
            s = link["id"]
            d = by_src[s]
            if s in consumed or d.get("status") != "REINTERPRETED" or d.get("output_id") != ident:
                errors.append(ident + ":SOURCE_DECISION_MISMATCH:" + s)
            consumed.add(s)
            if any(link.get(f) != frozen[s].get(f) for f in fields) or frozen[s].get("rights") != "ADMISSIBLE":
                errors.append(ident + ":SOURCE_METADATA_MISMATCH:" + s)
    expected = {s for s, d in by_src.items() if d.get("status") == "REINTERPRETED"}
    if consumed != expected:
        errors.append("UNMATCHED_REINTERPRETED_SOURCE")
    return errors
