"""Audit empirico Libreria: OCR, spezzature, hide reasons."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from studio.services.project_store import load_project
from studio.services.rastrello_cascade import (
    black_keys,
    list_phrases_view,
    passport_phrase_ids,
    text_hits,
)

OUT = Path(__file__).resolve().parents[1] / "data" / "reports" / "library_quality_audit.json"


def main() -> None:
    p = load_project()
    ph = list(p.get("phrases") or [])
    bk = black_keys()
    passports = passport_phrase_ids(p)
    ocr_pat = re.compile(
        r"(ri\s+spose)|(\b1[''])|(stra\s+scico)|(\boa-\s*lice)|"
        r"(\bs[uù]\s+bito)|(\bgl['’]\s+istanti)",
        re.I,
    )
    defects = []
    for x in ph:
        t = x.get("text") or ""
        if ocr_pat.search(t):
            defects.append(
                {"n": x.get("n"), "text": t[:160], "source": x.get("source")}
            )
    # coppie spezzate: frase che inizia con E/Ed/Ma dopo una senza punto
    split_pairs = []
    by_n = {int(x.get("n") or 0): x for x in ph}
    for n, x in sorted(by_n.items()):
        nxt = by_n.get(n + 1)
        if not nxt:
            continue
        t1 = (x.get("text") or "").strip()
        t2 = (nxt.get("text") or "").strip()
        if not t1 or not t2:
            continue
        if t1[-1:] not in ".!?…»\"" and re.match(
            r"^(E|Ed|Ma|Per[oò]|Poi|Cos[iì])\b", t2, re.I
        ):
            if (x.get("source") or "") == (nxt.get("source") or ""):
                split_pairs.append(
                    {"a": t1[:100], "b": t2[:100], "n": n, "source": x.get("source")}
                )
    bh = sh = vis_ok = 0
    for x in ph:
        hits = text_hits(x.get("text") or "", bk)
        scr = x.get("screen") or {}
        screen_hide = bool(scr) and not scr.get("ok_mechanical")
        black_hide = bool(hits) and str(x.get("id") or "") not in passports
        if black_hide:
            bh += 1
        if screen_hide:
            sh += 1
        if not black_hide and not screen_hide:
            vis_ok += 1
    view = list_phrases_view("", show_hidden=False)
    report = {
        "total": len(ph),
        "by_source": dict(Counter(x.get("source") for x in ph)),
        "by_author": dict(Counter(x.get("author") or "?" for x in ph)),
        "ocr_defect_n": len(defects),
        "ocr_samples": defects[:20],
        "split_pair_n": len(split_pairs),
        "split_samples": split_pairs[:20],
        "black_hide": bh,
        "screen_hide": sh,
        "would_be_visible": vis_ok,
        "view_visible": len(view.get("rows") or []),
        "view_hidden": view.get("hidden_n"),
        "screen_status": dict(
            Counter((x.get("screen") or {}).get("status") for x in ph)
        ),
        "honesty": {
            "downloaded_thousands_psych": False,
            "sources_actual": [
                "Tagore curated from existing ITALIAN_LIBRARY jsonl (313)",
                "Laozi Castellani OCR chapters (393)",
                "Leonardo Wikisource seed (131)",
                "Oracolo author_owned reflections (40)",
            ],
            "not_done": [
                "no bulk download of thousands of psych/aphorism libraries",
                "OCR defects not cleaned before import",
                "Tagore units often already pre-split in source jsonl",
            ],
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "total", "ocr_defect_n", "split_pair_n", "black_hide", "screen_hide",
        "would_be_visible", "view_visible", "view_hidden", "by_source", "honesty"
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
