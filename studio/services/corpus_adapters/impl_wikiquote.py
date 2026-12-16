"""Adapter Wikiquote pages-articles XML (dump ufficiale Wikimedia)."""
from __future__ import annotations

import bz2
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from studio.services.corpus_adapters.base import AdapterResult, RawRecord

_NS = {"mw": "http://www.mediawiki.org/xml/export-0.11/"}
_QUOTE_LINE = re.compile(r"^\*\s*(.+)$")
_BOLD_Q = re.compile(r"'''(.+?)'''")
_LINK = re.compile(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]")
_REF = re.compile(r"<ref[\s\S]*?</ref>|<ref[^/]*/>", re.I)
_HTML = re.compile(r"<[^>]+>")
_SKIP_TITLE = re.compile(
    r"(?i)^(Categoria:|Template:|File:|MediaWiki:|Aiuto:|Speciale:|Proverbi)"
)


def _open_xml(path: Path):
    if path.suffix.lower() == ".bz2":
        return bz2.open(path, "rt", encoding="utf-8", errors="replace")
    return path.open("r", encoding="utf-8", errors="replace")


def _clean_wiki(s: str) -> str:
    t = _REF.sub("", s)
    t = _LINK.sub(r"\1", t)
    t = _HTML.sub("", t)
    t = t.replace("'''", "").replace("''", "")
    t = re.sub(r"\s+", " ", t).strip()
    # togli attribution breve tipo — Autore
    t = re.sub(r"\s*[—–-]\s*[^—–-]{0,40}$", "", t).strip()
    return t


def _quotes_from_wikitext(text: str) -> list[str]:
    out: list[str] = []
    for ln in (text or "").splitlines():
        s = ln.strip()
        if not s.startswith("*"):
            # a volte citazioni in grassetto su riga
            m = _BOLD_Q.search(s)
            if m and len(m.group(1).split()) >= 4:
                out.append(_clean_wiki(m.group(1)))
            continue
        m = _QUOTE_LINE.match(s)
        if not m:
            continue
        body = m.group(1).strip()
        if body.startswith("["):
            continue
        if body.lower().startswith("categoria:"):
            continue
        q = _clean_wiki(body)
        if len(q.split()) < 4 or len(q) > 400:
            continue
        out.append(q)
    return out


def adapt_wikiquote_xml(
    path: Path,
    *,
    source_id: str,
    max_pages: int = 0,
    reject_proverbs: bool = True,
) -> AdapterResult:
    """Estrae citazioni da dump pages-articles. Fail-closed su XML rotto."""
    if not path.is_file():
        return AdapterResult(False, [], "wikiquote_xml", reason="file_missing")
    rows: list[RawRecord] = []
    skipped = 0
    pages = 0
    # namespace-agnostic iter
    try:
        with _open_xml(path) as f:
            context = ET.iterparse(f, events=("end",))
            for _event, elem in context:
                tag = elem.tag.split("}")[-1]
                if tag != "page":
                    continue
                title_el = None
                text_el = None
                for ch in elem.iter():
                    ctag = ch.tag.split("}")[-1]
                    if ctag == "title" and title_el is None:
                        title_el = ch
                    if ctag == "text" and text_el is None:
                        text_el = ch
                title = (title_el.text or "").strip() if title_el is not None else ""
                if not title or _SKIP_TITLE.match(title):
                    skipped += 1
                    elem.clear()
                    continue
                if reject_proverbs and title.casefold().startswith("proverbi"):
                    skipped += 1
                    elem.clear()
                    continue
                wikitext = text_el.text or "" if text_el is not None else ""
                for q in _quotes_from_wikitext(wikitext):
                    rows.append(
                        RawRecord(
                            text=q,
                            source_id=source_id,
                            author=title,
                            title=title,
                            genre="citazione",
                            license="CC-BY-SA-3.0",
                            rights="WIKIMEDIA_COMPAT_CHECK",
                            extra={"page_title": title},
                        )
                    )
                pages += 1
                elem.clear()
                if max_pages and pages >= max_pages:
                    break
    except ET.ParseError as e:
        return AdapterResult(
            False, rows, "wikiquote_xml", reason=f"xml_parse:{e}", n_skipped=skipped
        )
    except OSError as e:
        return AdapterResult(
            False, [], "wikiquote_xml", reason=f"io:{e}", n_skipped=skipped
        )
    return AdapterResult(True, rows, "wikiquote_xml", n_skipped=skipped)
