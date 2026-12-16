"""Adapter EPUB minimale (ZIP+XHTML) senza dipendenze pesanti."""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

from studio.services.corpus_adapters.base import AdapterResult, RawRecord

_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")


def adapt_epub_plain(
    path: Path, *, source_id: str, genre: str = "prosa_riflessiva"
) -> AdapterResult:
    if not path.is_file():
        return AdapterResult(False, [], "epub_plain", reason="file_missing")
    texts: list[str] = []
    try:
        with zipfile.ZipFile(path, "r") as zf:
            names = [
                n
                for n in zf.namelist()
                if n.lower().endswith((".xhtml", ".html", ".htm"))
            ]
            names.sort()
            for n in names:
                raw = zf.read(n).decode("utf-8", errors="replace")
                # togli script/style grezzi
                raw = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", raw)
                raw = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", raw)
                raw = re.sub(r"(?i)<br\s*/?>", "\n", raw)
                raw = re.sub(r"(?i)</p>", "\n\n", raw)
                plain = _TAG.sub(" ", raw)
                plain = _WS.sub(" ", plain).strip()
                if plain:
                    texts.append(plain)
    except zipfile.BadZipFile:
        return AdapterResult(False, [], "epub_plain", reason="bad_epub_zip")
    if not texts:
        return AdapterResult(False, [], "epub_plain", reason="no_html_docs")
    # unisci e spezza in paragrafi
    blob = "\n\n".join(texts)
    rows: list[RawRecord] = []
    skipped = 0
    for part in re.split(r"\n\s*\n", blob):
        t = _WS.sub(" ", part).strip()
        if len(t.split()) < 5:
            skipped += 1
            continue
        rows.append(RawRecord(text=t, source_id=source_id, genre=genre))
    return AdapterResult(True, rows, "epub_plain", n_skipped=skipped)
