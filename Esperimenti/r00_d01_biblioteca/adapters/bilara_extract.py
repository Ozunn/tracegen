"""Estrazione versi Dhammapada da JSON Bilara (traduzioni EN Sujato)."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Dict, List


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verse_units_from_file(path: Path) -> List[Dict[str, str]]:
    """Aggrega segmenti Bilara per verso (dhpN:1 + dhpN:2 -> unita dhpN)."""
    data = load_json(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    buckets: Dict[str, List[tuple[int, str]]] = {}
    for key, val in data.items():
        if not isinstance(val, str):
            continue
        m = re.fullmatch(r"(dhp\d+):(\d+(?:\.\d+)?)", key)
        if not m:
            continue
        verse, seg = m.group(1), m.group(2)
        if seg.startswith("0"):
            continue
        text = re.sub(r"\s+", " ", val).strip()
        if not text:
            continue
        try:
            seg_n = int(float(seg))
        except ValueError:
            seg_n = 0
        buckets.setdefault(verse, []).append((seg_n, text))
    units = []
    for verse, segs in buckets.items():
        segs.sort(key=lambda x: x[0])
        text = " ".join(t for _, t in segs).strip()
        if len(text) < 8:
            continue
        # separa formula editoriale di chiusura (non linguistica)
        editorial_tail = ""
        for marker in (
            "The Sayings of the Dhamma are complete.",
            "The Dhammapada is finished.",
        ):
            if marker in text:
                text, _, rest = text.partition(marker)
                text = text.strip()
                editorial_tail = (marker + " " + rest).strip()
                break
        units.append(
            {
                "locator": verse,
                "text": text,
                "editorial_paratext": editorial_tail,
                "snapshot_hash": digest,
                "file": path.name,
            }
        )
    return units


def load_dhp_dir(dir_path: Path) -> List[Dict[str, str]]:
    out = []
    for p in sorted(dir_path.glob("*_translation-en-sujato.json")):
        out.extend(verse_units_from_file(p))

    def verse_key(u: Dict[str, str]) -> int:
        m = re.search(r"(\d+)$", u["locator"])
        return int(m.group(1)) if m else 0

    out.sort(key=verse_key)
    return out
