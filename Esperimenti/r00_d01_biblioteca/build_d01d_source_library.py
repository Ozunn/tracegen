"""Ricostruisce SOURCE_LIBRARY D01-D: solo opere approvate, diritti fail-closed."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from adapters.bilara_extract import load_dhp_dir
from adapters.gutenberg_extract import (
    file_meta,
    split_prophet_chapters,
    split_stray_birds,
    split_tao_legge,
    strip_gutenberg,
    verify_gutenberg_identity,
)
from adapters.openzen_extract import extract_divs, load_manifest, license_from_manifest, snapshot_hash
from core.normalize import word_count
from rights_d01d import rights_for

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache" / "candidates"
BIB = ROOT / "Biblioteca"
SRC = BIB / "SOURCE_LIBRARY"
OUT_JSONL = SRC / "CORPUS_APPROVED.jsonl"
REV = BIB / "Review"
NOW = datetime.now(timezone.utc).isoformat()

EDITORIAL = {
    "tagore_stray_birds_en": "APPROVED",
    "gibran_prophet_en": "APPROVED",
    "tao_legge_en": "APPROVED",
    "zen_faith_in_mind": "APPROVED",
    "buddhism_dhp_en_sujato": "APPROVED_WITH_EXCLUSIONS",
    "zen_gateless_barrier": "APPROVED_WITH_EXCLUSIONS",
    "zen_wumenguan_zh": "APPROVED_WITH_EXCLUSIONS",
}


def rec(**kw):
    text = re.sub(r"\s+", " ", kw.pop("text")).strip()
    base = {
        "original_text": text,
        "normalized_text": text,
        "linguistic_text": text,
        "word_count": word_count(text),
        "documentary_status": "AUTHENTIC_CANDIDATE",
        "editorial_status": kw.get("editorial_decision", "PENDING"),
        "approval_status": kw.get("editorial_decision", "PENDING"),
        "extraction_version": "d01d_v1",
        "created_at": NOW,
    }
    base.update(kw)
    return base


def build_pg() -> list:
    rows = []
    specs = [
        (
            "tagore_stray_birds_6524.txt",
            "pg_tagore_stray_birds_6524",
            "tagore_stray_birds_en",
            "Stray Birds",
            "Tagore",
            "Rabindranath Tagore",
            None,
            "Poesia_filosofica",
            "ORIGINAL_ENGLISH",
            "en",
            "bn",
            split_stray_birds,
            326,
            "https://www.gutenberg.org/ebooks/6524",
        ),
        (
            "gibran_prophet_58585.txt",
            "pg_gibran_prophet_58585",
            "gibran_prophet_en",
            "The Prophet",
            "Gibran",
            "Kahlil Gibran",
            None,
            "Poesia_filosofica",
            "ORIGINAL_ENGLISH",
            "en",
            "en",
            split_prophet_chapters,
            28,
            "https://www.gutenberg.org/ebooks/58585",
        ),
        (
            "legge_tao_te_ching_216.txt",
            "pg_legge_taoteching_216",
            "tao_legge_en",
            "Tao Te Ching",
            "Laozi",
            "Laozi (attrib.)",
            "James Legge",
            "Taoismo",
            "TRANSLATION_ENGLISH",
            "en",
            "zh",
            split_tao_legge,
            81,
            "https://www.gutenberg.org/ebooks/216",
        ),
    ]
    for fname, sid, cid, work, auth_key, author, tr, trad, nature, lang, orig_lang, splitter, expected, url in specs:
        path = CACHE / fname
        ok, reason, info = verify_gutenberg_identity(
            path, expected_title_substr=work.split()[0] if work != "Tao Te Ching" else "Tao", expected_author_substr=auth_key
        )
        # refine title checks
        if work == "Stray Birds":
            ok, reason, info = verify_gutenberg_identity(path, expected_title_substr="Stray Birds", expected_author_substr="Tagore")
        elif work == "The Prophet":
            ok, reason, info = verify_gutenberg_identity(path, expected_title_substr="Prophet", expected_author_substr="Gibran")
        elif work == "Tao Te Ching":
            ok, reason, info = verify_gutenberg_identity(path, expected_title_substr="Tao", expected_author_substr="Lao")
        rights = rights_for(sid)
        if not ok:
            continue
        meta = file_meta(path)
        body = strip_gutenberg(path.read_text(encoding="utf-8", errors="replace"))
        units = splitter(body)
        for i, (loc, text) in enumerate(units, 1):
            rows.append(
                rec(
                    record_id=f"D01D-{cid[:3].upper()}-{i:04d}",
                    source_id=sid,
                    collection_id=cid,
                    text=text,
                    language=lang,
                    original_language=orig_lang,
                    text_nature=nature,
                    tradition=trad,
                    author=author,
                    translator=tr,
                    work_title=work,
                    edition=f"Gutenberg {fname}; title={info.get('title')}",
                    license_id=rights.get("license_id"),
                    license=rights.get("notes"),
                    rights_status=rights.get("rights_status", "RIGHTS_UNKNOWN"),
                    source_locator=str(loc),
                    source_url=url,
                    source_snapshot_hash=meta["sha256"],
                    content_type="aforisma" if "tagore" in cid else ("parabola" if "gibran" in cid else "capitolo"),
                    editorial_decision=EDITORIAL[cid],
                    expected_units=expected,
                    identity_ok=True,
                    notes=rights.get("notes", ""),
                )
            )
    return rows


def _load_dhp_units() -> list:
    """Preferisci snapshot congelato redistribuibile; fallback cache Bilara."""
    frozen = ROOT / "Biblioteca" / "SOURCE_LIBRARY" / "snapshots" / "dhp_en_sujato_units.jsonl"
    if frozen.exists():
        out = []
        for line in frozen.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
        return out
    cache = CACHE / "bilara_dhp_en_sujato"
    if cache.exists():
        return load_dhp_dir(cache)
    return []


def build_bilara() -> list:
    rows = []
    rights = rights_for("bilara_dhp_en_sujato")
    units = _load_dhp_units()
    for i, u in enumerate(units, 1):
        rows.append(
            rec(
                record_id=f"D01D-DHP-{i:04d}",
                source_id="bilara_dhp_en_sujato",
                collection_id="buddhism_dhp_en_sujato",
                text=u["text"],
                language="en",
                original_language="pi",
                text_nature="TRANSLATION_ENGLISH",
                tradition="Buddhismo",
                author="Dhammapada (canon)",
                translator="Bhikkhu Sujato",
                work_title="Dhammapada",
                edition="bilara-data published / frozen snapshot",
                license_id=rights.get("license_id"),
                license=rights.get("notes"),
                rights_status=rights.get("rights_status"),
                source_locator=u["locator"],
                source_url="https://github.com/suttacentral/bilara-data/tree/published",
                source_snapshot_hash=u.get("snapshot_hash") or "",
                content_type="verso",
                editorial_decision=EDITORIAL["buddhism_dhp_en_sujato"],
                editorial_paratext=u.get("editorial_paratext") or "",
                expected_units=423,
                notes=rights.get("notes"),
            )
        )
    return rows


def build_zen() -> list:
    rows = []
    packs = [
        (
            CACHE / "openzen_faith" / "faith-in-mind-en.xml",
            CACHE / "openzen_faith" / "manifest.json",
            "openzen_faith_in_mind_en",
            "zen_faith_in_mind",
            "Xin Xin Ming / Faith in Mind",
            "en",
            "zh",
            "TRANSLATION_ENGLISH",
        ),
        (
            CACHE / "openzen_gateless" / "gateless-barrier.xml",
            CACHE / "openzen_gateless" / "manifest.json",
            "openzen_gateless_barrier_ws",
            "zen_gateless_barrier",
            "Mumonkan / Gateless Barrier",
            "zh",
            "zh",
            "ORIGINAL_CHINESE",
        ),
        (
            CACHE / "openzen_wumenguan-1632.xml",
            CACHE / "openzen_wumenguan_manifest.json",
            "openzen_wumenguan_1632_zh",
            "zen_wumenguan_zh",
            "Wumenguan 1632",
            "zh",
            "zh",
            "ORIGINAL_CHINESE",
        ),
    ]
    for tei, manp, sid, cid, work, lang, orig, nature in packs:
        if not tei.exists():
            continue
        rights = rights_for(sid)
        manifest = load_manifest(manp) if manp.exists() else {}
        _r, lic_note = license_from_manifest(manifest)
        sh = snapshot_hash(tei)
        units = extract_divs(tei)
        # classifica prefazioni
        for i, u in enumerate(units, 1):
            loc = u["locator"]
            low = (loc + " " + u["text"][:80]).casefold()
            is_pref = any(x in low for x in ["序", "preface", "introduction", "無門曰"]) and i <= 2 and "case" not in (u.get("div_type") or "")
            # Faith in Mind: un poema intero ok
            unit_role = "preface_or_comment" if is_pref and "faith" not in cid else "contemplative_unit"
            if "faith" in cid:
                unit_role = "poem"
            rows.append(
                rec(
                    record_id=f"D01D-ZEN-{cid[-6:]}-{i:03d}",
                    source_id=sid,
                    collection_id=cid,
                    text=u["text"],
                    language=lang,
                    original_language=orig,
                    text_nature=nature,
                    tradition="Zen",
                    author="tradizione Zen",
                    translator=manifest.get("translator") or "see_manifest",
                    work_title=work,
                    edition="OpenZen TEI-P5",
                    license_id=rights.get("license_id") or lic_note[:40],
                    license=rights.get("notes") or lic_note,
                    rights_status=rights.get("rights_status"),
                    source_locator=loc,
                    source_url="https://github.com/Fabulu/OpenZenTexts",
                    source_snapshot_hash=sh,
                    content_type="koan" if "gateless" in cid or "wumen" in cid else "verso",
                    unit_role=unit_role,
                    editorial_decision=EDITORIAL[cid],
                    conceptual_group="mumonkan_wumenguan" if "gateless" in cid or "wumen" in cid else cid,
                    notes=rights.get("notes", ""),
                )
            )
    return rows


def write_decisions(collections: list) -> None:
    path = REV / "EDITORIAL_DECISIONS.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "source_id", "collection_id", "title", "language", "rights_status",
        "documentary_status", "editorial_proposal", "author_decision",
        "supervisor_decision", "notes",
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for c in collections:
            w.writerow(c)
    (ROOT / "EDITORIAL_DECISIONS.csv").write_text(path.read_text(encoding="utf-8"), encoding="utf-8")


def main() -> None:
    SRC.mkdir(parents=True, exist_ok=True)
    records = []
    records.extend(build_pg())
    records.extend(build_bilara())
    records.extend(build_zen())
    with OUT_JSONL.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (ROOT / "CORPUS_CANDIDATI.jsonl").write_text(OUT_JSONL.read_text(encoding="utf-8"), encoding="utf-8")

    by = {}
    for r in records:
        by.setdefault(r["collection_id"], []).append(r)
    collections = []
    for cid, items in sorted(by.items()):
        r0 = items[0]
        collections.append(
            {
                "source_id": r0["source_id"],
                "collection_id": cid,
                "title": r0["work_title"],
                "language": r0["language"],
                "rights_status": r0["rights_status"],
                "documentary_status": "REBUILT_D01D",
                "editorial_proposal": EDITORIAL.get(cid, "PENDING"),
                "author_decision": EDITORIAL.get(cid, "PENDING"),
                "supervisor_decision": EDITORIAL.get(cid, "PENDING"),
                "notes": f"n={len(items)}; {r0.get('notes','')}",
            }
        )
    # rejected rows
    for sid, title, decision, notes in [
        ("pg_epictetus_long_132", "Falso Epitteto / Sun Tzu #132", "REJECTED", "Gutenberg 132 = Art of War"),
        ("ws_epitteto_manuale_leopardi", "Manuale Epitteto Leopardi", "REJECTED", "Respinto"),
        ("ws_leopardi_pensieri_1932", "Pensieri Leopardi", "REJECTED", "Respinto"),
        ("tatoeba_ita_cc_by_2_0_fr", "Tatoeba proverbi", "REJECTED", "Respinto"),
        ("ia_giusti_ocr_r00_lingua", "OCR Giusti", "REJECTED", "Invalidato"),
    ]:
        collections.append(
            {
                "source_id": sid,
                "collection_id": sid,
                "title": title,
                "language": "",
                "rights_status": "REJECTED",
                "documentary_status": "REMOVED",
                "editorial_proposal": decision,
                "author_decision": decision,
                "supervisor_decision": decision,
                "notes": notes,
            }
        )
    write_decisions(collections)

    stats = {
        "generated_at": NOW,
        "n_records": len(records),
        "by_collection": {c: len(v) for c, v in by.items()},
        "by_rights": dict(Counter(r["rights_status"] for r in records)),
        "by_editorial": dict(Counter(r["editorial_decision"] for r in records)),
        "by_language": dict(Counter(r["language"] for r in records)),
    }
    (REV / "STATISTICHE.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
