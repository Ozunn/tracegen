"""Adapter testo: jsonl, json, txt lines, gutenberg, csv."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from studio.services.corpus_adapters.base import AdapterResult, RawRecord

_GUT_START = re.compile(
    r"\*\*\*\s*START OF .+PROJECT GUTENBERG.+\*\*\*", re.I
)
_GUT_END = re.compile(r"\*\*\*\s*END OF .+PROJECT GUTENBERG.+\*\*\*", re.I)


def adapt_jsonl(
    path: Path,
    *,
    source_id: str,
    text_keys: tuple[str, ...] = ("text", "text_it", "frase", "quote"),
    author_filter: str = "",
    genre: str = "aforisma",
) -> AdapterResult:
    rows: list[RawRecord] = []
    skipped = 0
    for ln in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if not ln.strip():
            continue
        try:
            o = json.loads(ln)
        except json.JSONDecodeError:
            skipped += 1
            continue
        if not isinstance(o, dict):
            if isinstance(o, str) and o.strip():
                rows.append(
                    RawRecord(text=o.strip(), source_id=source_id, genre=genre)
                )
            else:
                skipped += 1
            continue
        if author_filter and str(o.get("author") or "") != author_filter:
            skipped += 1
            continue
        text = ""
        for k in text_keys:
            if o.get(k):
                text = str(o.get(k)).strip()
                break
        if not text:
            skipped += 1
            continue
        rows.append(
            RawRecord(
                text=text,
                source_id=source_id,
                author=str(o.get("author") or ""),
                title=str(o.get("title") or ""),
                genre=str(o.get("genre") or genre),
                source_url=str(o.get("source_url") or ""),
                license=str(o.get("license") or ""),
                rights=str(o.get("rights") or ""),
                extra={"keys": list(o.keys())[:12]},
            )
        )
    return AdapterResult(True, rows, "jsonl_rows", n_skipped=skipped)


def adapt_json_list(path: Path, *, source_id: str, genre: str = "citazione") -> AdapterResult:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    rows: list[RawRecord] = []
    skipped = 0
    if isinstance(data, dict) and all(isinstance(v, list) for v in data.values()):
        # formato {author: [quotes]}
        for author, quotes in data.items():
            for q in quotes:
                t = str(q).strip()
                if not t:
                    skipped += 1
                    continue
                rows.append(
                    RawRecord(
                        text=t,
                        source_id=source_id,
                        author=str(author),
                        genre=genre,
                    )
                )
        return AdapterResult(True, rows, "json_list", n_skipped=skipped)
    if isinstance(data, list):
        for item in data:
            if isinstance(item, str):
                rows.append(RawRecord(text=item.strip(), source_id=source_id, genre=genre))
            elif isinstance(item, dict):
                t = str(
                    item.get("text")
                    or item.get("quote")
                    or item.get("frase")
                    or ""
                ).strip()
                if not t:
                    skipped += 1
                    continue
                rows.append(
                    RawRecord(
                        text=t,
                        source_id=source_id,
                        author=str(item.get("author") or ""),
                        genre=genre,
                    )
                )
            else:
                skipped += 1
        return AdapterResult(True, rows, "json_list", n_skipped=skipped)
    return AdapterResult(False, [], "json_list", reason="unsupported_json_shape")


def adapt_txt_lines(
    path: Path, *, source_id: str, genre: str = "aforisma"
) -> AdapterResult:
    rows: list[RawRecord] = []
    skipped = 0
    for ln in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            skipped += 1
            continue
        if s.startswith("- "):
            s = s[2:].strip()
        rows.append(RawRecord(text=s, source_id=source_id, genre=genre))
    return AdapterResult(True, rows, "txt_lines", n_skipped=skipped)


def adapt_gutenberg_txt(
    path: Path, *, source_id: str, genre: str = "prosa_riflessiva"
) -> AdapterResult:
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    m0 = _GUT_START.search(raw)
    m1 = _GUT_END.search(raw)
    body = raw
    if m0:
        body = raw[m0.end() :]
    if m1:
        # end may be in original; search in body
        m1b = _GUT_END.search(body)
        if m1b:
            body = body[: m1b.start()]
    # paragrafi
    parts = re.split(r"\n\s*\n", body)
    rows: list[RawRecord] = []
    skipped = 0
    for p in parts:
        t = re.sub(r"\s+", " ", p).strip()
        if len(t.split()) < 5:
            skipped += 1
            continue
        rows.append(RawRecord(text=t, source_id=source_id, genre=genre))
    return AdapterResult(True, rows, "gutenberg_txt", n_skipped=skipped)


def adapt_csv_column(
    path: Path, *, source_id: str, genre: str = "citazione"
) -> AdapterResult:
    rows: list[RawRecord] = []
    skipped = 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            return AdapterResult(False, [], "csv_column", reason="no_header")
        fields = [x.lower() for x in reader.fieldnames]
        text_col = None
        for cand in ("text", "text_it", "frase", "quote", "citazione"):
            if cand in fields:
                text_col = reader.fieldnames[fields.index(cand)]
                break
        if not text_col:
            text_col = reader.fieldnames[0]
        author_col = None
        for cand in ("author", "autore"):
            if cand in fields:
                author_col = reader.fieldnames[fields.index(cand)]
                break
        for row in reader:
            t = str(row.get(text_col) or "").strip()
            if not t:
                skipped += 1
                continue
            rows.append(
                RawRecord(
                    text=t,
                    source_id=source_id,
                    author=str(row.get(author_col) or "") if author_col else "",
                    genre=genre,
                )
            )
    return AdapterResult(True, rows, "csv_column", n_skipped=skipped)
