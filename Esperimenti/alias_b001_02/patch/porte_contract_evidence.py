"""Deterministic verification of externally annotated fragment contracts.
Checks declared structure and exact reviewed text. It is not a parser, not a
semantic oracle, not human approval, and cannot authorize publication.
"""
from __future__ import annotations

import hashlib
import itertools
import unicodedata
from collections import Counter
from typing import Any

FRAMES = {
    "NP_V_OBJ": ("NP_SUBJ", "V_FIN_OBJ", "NP_OBJ"),
    "NP_V_A_INF": ("NP_SUBJ", "V_FIN_A", "INF_COMPLEMENT"),
    "IMP_BEFORE_INF": ("IMP_COMPLETE", "BEFORE_DI", "INF_COMPLEMENT"),
}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canon(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).casefold().replace("’", "'").split())


def index_unique(rows: list[dict], key: str) -> dict:
    result = {}
    for row in rows:
        value = row.get(key)
        if not isinstance(value, str) or not value or value in result:
            raise ValueError(f"missing_or_duplicate:{key}:{value}")
        result[value] = row
    return result


def check_frame(parts: tuple[str, str, str], frame: str, annotations: dict) -> dict:
    """Returns a check of the reviewed contract, not universal Italian grammar."""
    roles = FRAMES.get(frame)
    if roles is None:
        return {"status": "UNKNOWN", "reasons": ["frame_missing"]}
    if len(parts) != 3 or any(not isinstance(p, str) or not p or p.strip() != p for p in parts):
        return {"status": "FAIL", "reasons": ["invalid_parts"]}
    entries = [annotations.get(digest(p)) for p in parts]
    if any(e is None for e in entries):
        return {"status": "UNKNOWN", "reasons": ["annotation_missing_or_stale"]}
    if any(e.get("text") != p or e.get("sha256") != digest(p) or e.get("status") != "AI_ANNOTATED"
           or not e.get("reviewer") for e, p in zip(entries, parts)):
        return {"status": "UNKNOWN", "reasons": ["annotation_invalid"]}
    if any(e.get("complete") is not True or not e.get("head") for e in entries):
        return {"status": "UNKNOWN", "reasons": ["annotation_incomplete"]}
    if tuple(e.get("kind") for e in entries) != roles:
        return {"status": "FAIL", "reasons": ["role_mismatch"]}
    a, b, c = entries
    failures = []
    if frame in ("NP_V_OBJ", "NP_V_A_INF"):
        if a.get("number") not in {"Sing", "Plur"} or b.get("number") not in {"Sing", "Plur"}:
            return {"status": "UNKNOWN", "reasons": ["agreement_not_annotated"]}
        if a.get("person") != 3 or b.get("person") != 3 or a["number"] != b["number"]:
            failures.append("agreement")
        if b.get("requires") != c.get("kind"):
            failures.append("required_argument")
        if frame == "NP_V_A_INF":
            if b.get("marker") != "a" or parts[1].split()[-1] != "a":
                failures.append("preposition_a")
            if c.get("verbform") != "Inf" or c.get("controller") != 3 or c.get("arguments_reviewed") is not True:
                failures.append("infinitive_contract")
    else:
        if a.get("person") != 2 or a.get("number") != "Sing" or a.get("object_present") is not True:
            failures.append("imperative_contract")
        if b.get("marker") != "prima di" or parts[1].casefold() != "prima di":
            failures.append("temporal_connector")
        if c.get("verbform") != "Inf" or c.get("controller") != 2 or c.get("arguments_reviewed") is not True:
            failures.append("infinitive_contract")
    if not parts[2].endswith(".") or any(p.endswith((".", "!", "?")) for p in parts[:2]):
        failures.append("sentence_boundary")
    return {"status": "FAIL" if failures else "ANNOTATED_CONTRACT_PASS", "reasons": failures}


def audit(pilot: dict, evidence: dict) -> dict[str, Any]:
    annotations = index_unique(evidence["annotations"], "sha256")
    reviews = index_unique(evidence["reviews"], "text_sha256")
    originals = index_unique(pilot["originals"], "id")
    families = index_unique(pilot["families"], "letter")
    result = []
    seen_texts, seen_fragments, used_reviews, recovered = set(), set(), set(), set()
    for letter, family in families.items():
        banks = family["banks"]
        if len(banks) != 3:
            raise ValueError("bad_bank_count")
        if not any(banks):
            continue
        if not all(banks) or max(map(len, banks)) > 100:
            raise ValueError("empty_or_oversized_domain")
        contract = evidence["contracts"].get(letter, {})
        for bank in banks:
            for fragment in bank:
                key = canon(fragment)
                if key in seen_fragments:
                    raise ValueError("duplicate_fragment")
                seen_fragments.add(key)
        for coords in itertools.product(*(range(1, len(b)+1) for b in banks)):
            parts = tuple(banks[i][n-1] for i, n in enumerate(coords))
            text = " ".join(parts)
            if canon(text) in seen_texts:
                raise ValueError("duplicate_text")
            seen_texts.add(canon(text))
            frame = check_frame(parts, contract.get("frame", ""), annotations)
            rev = reviews.get(digest(text), {})
            exact = (rev.get("text") == text and rev.get("door") == letter and rev.get("coordinates") == list(coords)
                     and rev.get("grammar_review") == "AI_REVIEWED_OK")
            if exact:
                used_reviews.add(digest(text))
            original = originals.get(rev.get("id"), {}) if exact else {}
            if original and original["text"] == text and original["text_sha256"] == digest(text):
                recovered.add(original["id"])
            result.append({"porta": letter, "coordinate": list(coords), "testo": text,
                           "text_sha256": digest(text), "contract_frame": contract.get("frame", ""),
                           "contract_evidence": frame["status"], "contract_reasons": frame["reasons"],
                           "grammar_review": "AI_REVIEWED_OK" if exact else "UNKNOWN",
                           "editorial_recommendation": rev.get("editorial_recommendation") if exact else "UNKNOWN",
                           "review_reason": rev.get("reason", "") if exact else "",
                           "type": contract.get("type", "UNKNOWN"),
                           "semantic_machine": "UNKNOWN", "human_approved": False, "production_allowed": False})
    if used_reviews != set(reviews):
        raise ValueError("review_set_drift")
    if recovered != set(originals):
        raise ValueError("protected_original_missing")
    return {"rows": result, "fragments": len(seen_fragments), "originals_recovered": len(recovered),
            "contract_counts": dict(Counter(r["contract_evidence"] for r in result)),
            "editorial_counts": dict(Counter(r["editorial_recommendation"] for r in result)),
            "types": dict(Counter(r["type"] for r in result)), "admitted": 0}


def validate_author_decisions(payload: dict, items: list[dict], items_sha256: str) -> list[dict]:
    """Validation only. The caller must persist a transaction and keep rights/gates separate."""
    if (payload.get("schema") != "tracegen_author_editorial_review_v1"
            or payload.get("scope") != "EDITORIAL_ONLY"
            or payload.get("items_sha256") != items_sha256):
        raise ValueError("review_manifest_mismatch")
    by_id = index_unique(items, "id")
    decisions = payload.get("decisions")
    if not isinstance(decisions, list):
        raise ValueError("decisions_not_list")
    index_unique(decisions, "id")
    output = []
    for row in decisions:
        item = by_id.get(row["id"])
        if (item is None or row.get("text_sha256") != item["sha256"]
                or digest(item["text"]) != item["sha256"] or row.get("kind") != item["kind"]
                or row.get("decision") not in {"ACCEPT", "REVISE", "REJECT"}):
            raise ValueError("decision_invalid_or_stale")
        output.append({"id": row["id"], "text_sha256": item["sha256"], "kind": item["kind"],
                       "editorial_decision": row["decision"], "note": str(row.get("note", "")),
                       "production_allowed": False})
    return output
