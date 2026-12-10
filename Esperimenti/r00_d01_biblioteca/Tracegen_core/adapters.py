"""Adattatori di importazione: JSONL, TXT, CSV."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from Tracegen_core.enrich import enrich_import_record
from Tracegen_core.schema import SCHEMA_VERSION


def load_jsonl(path: Path, defaults: dict | None = None) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rows.append(enrich_import_record(json.loads(line), defaults))
    return rows


def load_txt(path: Path, defaults: dict | None = None) -> list[dict]:
    text = path.read_text(encoding="utf-8").strip()
    blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
    rows = []
    for i, b in enumerate(blocks, 1):
        rows.append(
            enrich_import_record(
                {
                    "record_id": f"TXT-{path.stem}-{i:04d}",
                    "text_it": b,
                    "provenance": "AUTHOR_SUPPLIED",
                    "content_type": "plain_text_block",
                },
                defaults,
            )
        )
    return rows


def load_csv(path: Path, defaults: dict | None = None) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            text = row.get("text_it") or row.get("text") or row.get("italiano") or ""
            rid = row.get("record_id") or f"CSV-{path.stem}-{i:04d}"
            payload = {k: v for k, v in row.items() if v not in (None, "")}
            payload["record_id"] = rid
            payload["text_it"] = text
            rows.append(enrich_import_record(payload, defaults))
    return rows


def load_any(path: Path, defaults: dict | None = None) -> list[dict]:
    suf = path.suffix.lower()
    if suf == ".jsonl":
        return load_jsonl(path, defaults)
    if suf == ".txt":
        return load_txt(path, defaults)
    if suf == ".csv":
        return load_csv(path, defaults)
    raise ValueError(f"unsupported_format:{suf}")


def stub_future_formats() -> dict:
    return {
        "implemented": ["jsonl", "txt", "csv"],
        "planned_adapters": ["markdown", "epub", "docx", "pdf"],
        "schema_version": SCHEMA_VERSION,
    }
