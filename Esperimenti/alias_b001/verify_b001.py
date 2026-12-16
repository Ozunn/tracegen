# -*- coding: utf-8 -*-
"""Verifica Alias_Input_B001.zip. Solo libreria standard."""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

ZIP_NAME = "Alias_Input_B001.zip"
REQUIRED = (
    "id",
    "text",
    "author",
    "source_title",
    "source_url",
    "edition",
    "license",
    "rights",
    "provenance",
)
MARKERS = (
    "demo_",
    "hold-out",
    "holdout",
    "goldprep",
    "sample_phrases",
    "gold set",
    "gold_set",
)
def norm_key(text: str) -> str:
    raw = unicodedata.normalize("NFC", text)
    raw = raw.casefold()
    return re.sub(r"\s+", " ", raw).strip()


def marker_hit(row: dict) -> str:
    blob = "\n".join(str(row.get(key) or "") for key in REQUIRED)
    low = blob.casefold()
    for marker in MARKERS:
        if marker in low:
            return marker
    return ""


def main() -> int:
    root = Path(__file__).resolve().parent
    zip_path = root / ZIP_NAME
    failures: list[str] = []
    if not zip_path.is_file():
        print("FAIL")
        print("manca lo zip")
        return 1
    with zipfile.ZipFile(zip_path) as zf:
        names = set(zf.namelist())
        for name in ("README.md", "pensieri.jsonl", "inventario.json", "licenze.md"):
            if name not in names:
                failures.append("manca " + name)
        blob = zf.read("pensieri.jsonl") if "pensieri.jsonl" in names else b""
        raw = blob.decode("utf-8")
        readme = zf.read("README.md").decode("utf-8") if "README.md" in names else ""
    found = re.search(r"SHA256 di pensieri.jsonl: `([0-9a-f]{64})`", readme)
    actual_sha = hashlib.sha256(blob).hexdigest() if blob else ""
    if not found:
        failures.append("readme senza hash del jsonl")
    elif found.group(1) != actual_sha:
        failures.append("hash jsonl nel readme non coincide coi byte")
    rows = []
    seen_id: set[str] = set()
    seen_text: set[str] = set()
    empty = 0
    bad_rights = 0
    missing = 0
    dup_text = 0
    dup_id = 0
    markers = 0
    by_author: dict[str, int] = {}
    for lineno, line in enumerate(raw.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            failures.append(f"json rotto riga {lineno}")
            continue
        rows.append(row)
        absent = [key for key in REQUIRED if not str(row.get(key) or "").strip()]
        if absent:
            missing += 1
            if missing <= 5:
                failures.append(f"{row.get('id')} campi vuoti: {', '.join(absent)}")
        if str(row.get("rights") or "") != "ADMISSIBLE":
            bad_rights += 1
        text = str(row.get("text") or "")
        if not text.strip():
            empty += 1
        key = norm_key(text)
        if key in seen_text:
            dup_text += 1
        elif key:
            seen_text.add(key)
        ident = str(row.get("id") or "")
        if ident in seen_id:
            dup_id += 1
        elif ident:
            seen_id.add(ident)
        hit = marker_hit(row)
        if hit:
            markers += 1
            if markers <= 5:
                failures.append(f"{ident} marker {hit}")
        author = str(row.get("author") or "?")
        by_author[author] = by_author.get(author, 0) + 1
    if len(rows) > 1000:
        failures.append("piu di 1000 righe")
    if len(rows) == 0:
        failures.append("nessuna riga")
    if empty:
        failures.append(f"testi vuoti: {empty}")
    if bad_rights:
        failures.append(f"diritti non ADMISSIBLE: {bad_rights}")
    if missing:
        failures.append(f"campi mancanti: {missing}")
    if dup_text:
        failures.append(f"testi duplicati: {dup_text}")
    if dup_id:
        failures.append(f"id duplicati: {dup_id}")
    if markers:
        failures.append(f"marker vietati: {markers}")
    status = "PASS" if not failures else "FAIL"
    print(status)
    print(f"righe: {len(rows)}")
    print(f"autori: {json.dumps(by_author, ensure_ascii=False)}")
    print(f"vuoti: {empty}")
    print(f"diritti_non_admissible: {bad_rights}")
    print(f"campi_mancanti: {missing}")
    print(f"duplicati_testo: {dup_text}")
    print(f"duplicati_id: {dup_id}")
    print(f"marker: {markers}")
    print(f"jsonl_sha: {actual_sha}")
    if failures:
        print("motivi:")
        for item in failures:
            print("- " + item)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
