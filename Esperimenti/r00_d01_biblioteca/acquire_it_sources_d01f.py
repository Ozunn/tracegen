"""Acquisizione mirata fonti italiane D01-F (no traduzione)."""
from __future__ import annotations

import hashlib
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Biblioteca" / "ITALIAN_LIBRARY" / "raw"
SNAP = ROOT / "Biblioteca" / "ITALIAN_LIBRARY" / "snapshots"
META = ROOT / "results" / "SOURCE_ACQUISITION_D01F.json"


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fetch(url: str, dest: Path, timeout: int = 120) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "TracegenD01F/1.0 (research; offline lab)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    dest.write_bytes(data)
    return {"url": url, "path": str(dest.relative_to(ROOT)), "bytes": len(data), "sha256": sha_bytes(data)}


def github_api(path: str) -> list | dict:
    url = f"https://api.github.com/repos/suttacentral/bilara-data/contents/{path}?ref=published"
    req = urllib.request.Request(url, headers={"User-Agent": "TracegenD01F/1.0", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def walk_json_files(path: str, acc: list[str] | None = None) -> list[str]:
    acc = acc or []
    entries = github_api(path)
    if not isinstance(entries, list):
        return acc
    for e in entries:
        if e.get("type") == "dir":
            walk_json_files(e["path"], acc)
        elif e.get("type") == "file" and e["name"].endswith(".json") and e.get("download_url"):
            acc.append(e["download_url"])
    return acc


def bilara_json_to_units(obj: dict, author: str, collection: str) -> list[dict]:
    # Bilara: segment_id -> text; merge contiguous segments per sutta file into verses/paragraphs
    units = []
    # group by first two path parts of key before colon, then by integer verse if dhp-like
    items = sorted(obj.items(), key=lambda kv: kv[0])
    buf = []
    cur_prefix = None
    for key, text in items:
        if not isinstance(text, str) or not text.strip():
            continue
        prefix = key.split(":")[0]
        if cur_prefix is None:
            cur_prefix = prefix
        if prefix != cur_prefix:
            if buf:
                units.append(_flush(buf, author, collection, cur_prefix))
            buf = []
            cur_prefix = prefix
        buf.append((key, text.strip()))
    if buf:
        units.append(_flush(buf, author, collection, cur_prefix or "unk"))
    return units


def _flush(buf: list[tuple[str, str]], author: str, collection: str, locator: str) -> dict:
    text = " ".join(t for _, t in buf)
    text = re.sub(r"\s+", " ", text).strip()
    return {
        "text_it": text,
        "source_locator": locator,
        "author_original": "Tipitaka / early Buddhism",
        "translator": author,
        "collection_id": collection,
        "content_type": "sutta_segment_group",
        "segment_ids": [k for k, _ in buf],
    }


def main() -> int:
    report = {"downloads": [], "units_built": {}, "errors": [], "notes": []}
    OUT.mkdir(parents=True, exist_ok=True)
    SNAP.mkdir(parents=True, exist_ok=True)

    # --- A: Bilara IT Giovanni Zappa (CC0) ---
    try:
        urls = walk_json_files("translation/it/giovannizappa")
        report["notes"].append(f"bilara_zappa_files={len(urls)}")
        all_units = []
        for i, u in enumerate(urls):
            dest = OUT / "bilara_zappa" / f"{i:04d}.json"
            info = fetch(u, dest)
            report["downloads"].append(info)
            obj = json.loads(dest.read_text(encoding="utf-8"))
            all_units.extend(bilara_json_to_units(obj, "Giovanni Zappa", "sc_bilara_it_zappa"))
        # keep contemplative-length units (not ultra short UI crumbs)
        all_units = [u for u in all_units if len(u["text_it"].split()) >= 12]
        snap = SNAP / "sc_zappa_units.jsonl"
        with snap.open("w", encoding="utf-8") as f:
            for j, u in enumerate(all_units, 1):
                rec = {
                    **u,
                    "record_id": f"D01F-ZAP-{j:04d}",
                    "language": "it",
                    "provenance": "SUTTACENTRAL_BILARA",
                    "license_id": "CC0-1.0",
                    "rights_status": "ADMISSIBLE",
                    "editorial_status": "PENDING_EDITORIAL_REVIEW",
                    "source_id": "sc_bilara_it_giovannizappa",
                    "schema_version": "tracegen_it_import_v1",
                }
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        report["units_built"]["zappa"] = len(all_units)
    except Exception as e:
        report["errors"].append(f"zappa:{e}")

    # --- Liber Liber Castellani (text PD; packaging BY-NC-SA) ---
    # Prefer plain text if available via liberliber download page patterns
    for url, name in [
        (
            "https://www.liberliber.it/mediateca/libri/l/lao_tzu/la_regola_celeste/pdf/lao_tz_la_regola_celeste.pdf",
            "castellani_regola_celeste.pdf",
        ),
        (
            "https://www.liberliber.it/online/opere/libri/l/lao-tzu/la-regola-celeste/",
            None,
        ),
    ]:
        if name is None:
            continue
        try:
            info = fetch(url, OUT / name)
            report["downloads"].append(info)
        except Exception as e:
            report["errors"].append(f"castellani_pdf:{e}")

    # Archive.org Tagore OCR text candidate
    for url, name in [
        ("https://archive.org/download/tagoreuccellimigranti/tagoreuccellimigranti_djvu.txt", "tagore_uccelli_migranti_djvu.txt"),
        ("https://archive.org/stream/tagoreuccellimigranti/tagoreuccellimigranti_djvu.txt", "tagore_uccelli_migranti_stream.txt"),
        ("https://archive.org/download/LaoTseRegolaCelesteCastellani/LaoTseRegolaCelesteCastellani_djvu.txt", "castellani_ia_djvu.txt"),
    ]:
        try:
            info = fetch(url, OUT / name)
            report["downloads"].append(info)
        except Exception as e:
            report["errors"].append(f"{name}:{e}")

    # Heusos Xin Xin Ming HTML (rights of IT translation: RIGHTS_UNKNOWN / site claim)
    try:
        info = fetch("https://www.heusos.com/xinxin-ming.html", OUT / "heusos_xinxin_ming.html")
        report["downloads"].append(info)
    except Exception as e:
        report["errors"].append(f"heusos:{e}")

    # Ars Vajrae page for Pavolini pointer (not AI translations)
    try:
        info = fetch("https://arsvajrae.com/it/sources/books/dhp/", OUT / "arsvajrae_dhp_page.html")
        report["downloads"].append(info)
        html = (OUT / "arsvajrae_dhp_page.html").read_text(encoding="utf-8", errors="replace")
        m = re.search(r"https://[^\"'\s]+archive\.org[^\"'\s]+", html)
        if m:
            report["notes"].append(f"pavolini_archive_link:{m.group(0)}")
            try:
                # try common djvu.txt
                base = m.group(0).rstrip("/")
                for cand in [
                    base + "_djvu.txt",
                    base.replace("/details/", "/download/") + "/" + Path(base).name + "_djvu.txt",
                ]:
                    try:
                        info2 = fetch(cand, OUT / "pavolini_djvu.txt")
                        report["downloads"].append(info2)
                        break
                    except Exception:
                        continue
            except Exception as e:
                report["errors"].append(f"pavolini_fetch:{e}")
    except Exception as e:
        report["errors"].append(f"arsvajrae:{e}")

    META.parent.mkdir(exist_ok=True)
    META.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("units_built", "errors", "notes")}, ensure_ascii=False, indent=2))
    print("downloads", len(report["downloads"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
