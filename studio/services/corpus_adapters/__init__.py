"""Router adapter: riconosce formato e produce RawRecord."""
from __future__ import annotations

from pathlib import Path

from studio.services.corpus_adapters.base import AdapterResult, RawRecord
from studio.services.corpus_adapters.detect import detect_kind, sniff_report
from studio.services.corpus_adapters.impl_epub import adapt_epub_plain
from studio.services.corpus_adapters.impl_text import (
    adapt_csv_column,
    adapt_gutenberg_txt,
    adapt_json_list,
    adapt_jsonl,
    adapt_txt_lines,
)
from studio.services.corpus_adapters.impl_wikiquote import adapt_wikiquote_xml


def run_adapter(
    path: Path,
    *,
    source_id: str,
    registry_kind: str = "",
    author_filter: str = "",
    genre: str = "",
    max_pages: int = 0,
) -> AdapterResult:
    kind = detect_kind(path, registry_kind=registry_kind)
    g = genre or "aforisma"
    if kind == "jsonl_rows":
        return adapt_jsonl(
            path, source_id=source_id, author_filter=author_filter, genre=g
        )
    if kind == "json_list":
        return adapt_json_list(path, source_id=source_id, genre=genre or "citazione")
    if kind == "txt_lines":
        return adapt_txt_lines(path, source_id=source_id, genre=g)
    if kind == "gutenberg_txt":
        return adapt_gutenberg_txt(
            path, source_id=source_id, genre=genre or "prosa_riflessiva"
        )
    if kind == "csv_column":
        return adapt_csv_column(path, source_id=source_id, genre=genre or "citazione")
    if kind == "wikiquote_xml":
        return adapt_wikiquote_xml(
            path, source_id=source_id, max_pages=max_pages, reject_proverbs=True
        )
    if kind == "epub_plain":
        return adapt_epub_plain(
            path, source_id=source_id, genre=genre or "prosa_riflessiva"
        )
    return AdapterResult(
        False,
        [],
        "unknown",
        reason=f"unsupported_kind:{kind}",
    )


__all__ = [
    "AdapterResult",
    "RawRecord",
    "detect_kind",
    "sniff_report",
    "run_adapter",
]
