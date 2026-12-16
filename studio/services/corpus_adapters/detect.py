"""Riconoscimento formato sorgente (path / kind registry)."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def detect_kind(path: Path, *, registry_kind: str = "") -> str:
    """Restituisce id adapter. Sconosciuto -> unknown (fail-closed a valle)."""
    if registry_kind:
        mapping = {
            "local_jsonl": "jsonl_rows",
            "local_txt": "txt_lines",
            "remote_gutenberg": "gutenberg_txt",
            "wikiquote_xml": "wikiquote_xml",
            "epub": "epub_plain",
            "gutenberg_txt": "gutenberg_txt",
        }
        if registry_kind in mapping:
            return mapping[registry_kind]
    suf = path.suffix.lower()
    name = path.name.lower()
    if suf == ".jsonl":
        return "jsonl_rows"
    if suf == ".json":
        return "json_list"
    if suf == ".csv":
        return "csv_column"
    if suf == ".epub":
        return "epub_plain"
    if suf in {".xml", ".bz2"} or "wikiquote" in name or "pages-articles" in name:
        return "wikiquote_xml"
    if suf in {".txt", ".md"}:
        # Gutenberg header heuristic
        try:
            head = path.read_text(encoding="utf-8", errors="replace")[:2000]
        except OSError:
            return "txt_lines"
        if "project gutenberg" in head.casefold():
            return "gutenberg_txt"
        return "txt_lines"
    return "unknown"


def sniff_report(path: Path, registry_kind: str = "") -> dict[str, Any]:
    kind = detect_kind(path, registry_kind=registry_kind)
    return {
        "ok": kind != "unknown",
        "path": str(path),
        "adapter": kind,
        "suffix": path.suffix.lower(),
        "exists": path.is_file(),
        "bytes": path.stat().st_size if path.is_file() else 0,
        "registry_kind": registry_kind,
    }
