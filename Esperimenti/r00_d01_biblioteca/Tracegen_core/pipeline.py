"""Pipeline ingestione italiana deterministica."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterable

from Tracegen_core.language_check import check_language
from Tracegen_core.morph import analyze_tokens
from Tracegen_core.normalize import normalize_text
from Tracegen_core.rights_gate import evaluate_rights
from Tracegen_core.schema import SCHEMA_VERSION, validate_record
from Tracegen_core.tokenize import segment_sentences, tokenize


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ingest_record(rec: object) -> dict:
    ok, errors = validate_record(rec)
    if not ok and "type:text_it_not_str" in errors:
        return {
            "record_id": getattr(rec, "get", lambda *_: None)("record_id") if isinstance(rec, dict) else None,
            "schema_ok": False,
            "schema_errors": errors,
            "original_text": None,
            "normalized_text": "",
            "normalized_hash": sha(""),
            "language_check": {"status": "LANGUAGE_UNKNOWN", "reason": "schema"},
            "sentences": [],
            "tokens": [],
            "morph_stats": {"known": 0, "unknown": 0, "ambiguous": 0, "partial": 0, "n_tokens": 0},
            "rights_eval": {"ok": False, "reason": "schema"},
            "gate": "QUARANTINE_SCHEMA",
            "documentary_valid": False,
            "linguistic_candidate": False,
            "productive_corpus": False,
            "schema_version": SCHEMA_VERSION,
        }

    assert isinstance(rec, dict)
    original = rec.get("text_it") if isinstance(rec.get("text_it"), str) else ""
    try:
        norm = normalize_text(original)
        sents = segment_sentences(norm["normalized_text"])
        tokens = tokenize(norm["normalized_text"])
        morph = analyze_tokens(tokens)
    except Exception as e:
        return {
            "record_id": rec.get("record_id"),
            "schema_ok": ok,
            "schema_errors": errors + [f"runtime:{e}"],
            "original_text": original,
            "normalized_text": "",
            "normalized_hash": sha(""),
            "language_check": {"status": "LANGUAGE_UNKNOWN", "reason": "runtime_error"},
            "sentences": [],
            "tokens": [],
            "morph_stats": {"known": 0, "unknown": 0, "ambiguous": 0, "partial": 0, "n_tokens": 0},
            "rights_eval": evaluate_rights(rec) if ok else {"ok": False},
            "gate": "QUARANTINE_RUNTIME",
            "documentary_valid": ok,
            "linguistic_candidate": False,
            "productive_corpus": False,
            "schema_version": SCHEMA_VERSION,
        }

    content = [t for t in morph if t.get("kind") == "WORD"]
    known = sum(1 for t in morph if t["status"] == "KNOWN")
    unk = sum(1 for t in morph if t["status"] == "UNKNOWN")
    amb = sum(1 for t in morph if t["status"] == "AMBIGUOUS")
    partial = sum(1 for t in morph if t["status"] == "PARTIAL_COMPONENTS")
    morph_ratio = ((known + amb) / len(content)) if content else 0.0
    lang = check_language(norm["normalized_text"], morph_known_ratio=morph_ratio)
    rights = evaluate_rights(rec) if ok else {"ok": False, "reason": "schema", "effective_rights": "RIGHTS_UNKNOWN", "linguistic_candidate": False, "productive_corpus": False}

    gate = "ACCEPT_CANDIDATE"
    if not ok:
        gate = "QUARANTINE_SCHEMA"
    elif rec.get("editorial_status") == "REJECTED":
        gate = "QUARANTINE_EDITORIAL"
    elif lang["status"] in {"NON_ITALIAN", "MIXED_LANGUAGE"}:
        gate = "QUARANTINE_LANGUAGE"
    elif lang["status"] == "LANGUAGE_UNKNOWN":
        gate = "QUARANTINE_LANGUAGE_UNKNOWN"
    elif not rights.get("ok"):
        gate = "QUARANTINE_RIGHTS"

    documentary_valid = ok
    experimental = (
        gate == "ACCEPT_CANDIDATE"
        and lang["status"] == "ITALIAN_COMPATIBLE"
        and bool(rights.get("linguistic_candidate"))
    )
    editorially_approved = experimental and bool(rights.get("editorially_approved"))
    production_eligible = editorially_approved and rights.get("effective_rights") == "ADMISSIBLE"
    if gate == "ACCEPT_CANDIDATE" and not production_eligible:
        # candidato sperimentale, non produttivo
        gate = "EXPERIMENTAL_CANDIDATE"

    status_label = "QUARANTINED"
    if gate == "QUARANTINE_EDITORIAL" or rec.get("editorial_status") == "REJECTED":
        status_label = "REJECTED"
    elif production_eligible:
        status_label = "PRODUCTION_ELIGIBLE"
    elif editorially_approved:
        status_label = "EDITORIALLY_APPROVED"
    elif experimental:
        status_label = "EXPERIMENTAL_CANDIDATE"
    elif documentary_valid:
        status_label = "DOCUMENTARY_VALID"

    return {
        "record_id": rec.get("record_id"),
        "schema_ok": ok,
        "schema_errors": errors,
        "original_text": original,
        "normalized_text": norm["normalized_text"],
        "normalized_hash": sha(norm["normalized_text"]),
        "language_check": lang,
        "sentences": sents,
        "tokens": morph,
        "morph_stats": {
            "known": known,
            "unknown": unk,
            "ambiguous": amb,
            "partial": partial,
            "n_tokens": len(morph),
        },
        "rights_status_declared": rec.get("rights_status"),
        "rights_eval": rights,
        "editorial_status": rec.get("editorial_status"),
        "provenance": rec.get("provenance"),
        "source_id": rec.get("source_id"),
        "source_locator": rec.get("source_locator"),
        "content_type": rec.get("content_type"),
        "gate": gate,
        "documentary_valid": documentary_valid,
        "experimental_candidate": experimental and not production_eligible,
        "editorially_approved": editorially_approved,
        "linguistic_candidate": experimental,
        "productive_corpus": production_eligible,
        "production_eligible": production_eligible,
        "status_label": status_label,
        "schema_version": SCHEMA_VERSION,
    }


def ingest_many(records: Iterable[object]) -> list[dict]:
    """Dedupe: solo hash gia' ACCETTATI bloccano successivi ACCEPT."""
    accepted_hashes: set[str] = set()
    alt_prov: dict[str, list[str]] = {}
    out = []
    for rec in records:
        try:
            r = ingest_record(rec)
        except Exception as e:
            r = {
                "record_id": None,
                "gate": "QUARANTINE_RUNTIME",
                "schema_errors": [str(e)],
                "normalized_hash": sha(""),
                "productive_corpus": False,
                "linguistic_candidate": False,
            }
        h = r.get("normalized_hash") or sha("")
        rid = str(r.get("record_id"))
        if r.get("gate", "") in {"ACCEPT_CANDIDATE", "EXPERIMENTAL_CANDIDATE"} or r.get(
            "gate", ""
        ).startswith("ACCEPT"):
            if h in accepted_hashes:
                r["gate"] = "QUARANTINE_DUPLICATE"
                r["productive_corpus"] = False
                r["production_eligible"] = False
                r["alternate_of_hash"] = h
                alt_prov.setdefault(h, []).append(rid)
            else:
                accepted_hashes.add(h)
                alt_prov.setdefault(h, []).append(rid)
        else:
            # quarantena non blocca un successivo ACCEPT con stesso testo
            alt_prov.setdefault(h, []).append(rid)
        r["provenance_alternates"] = list(alt_prov.get(h, []))
        out.append(r)
    return out


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
