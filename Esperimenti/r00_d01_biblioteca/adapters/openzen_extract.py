"""Estrazione unita da TEI OpenZen (koan / Faith in Mind)."""
from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

TEI = "{http://www.tei-c.org/ns/1.0}"


def _text(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def load_manifest(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8-sig")
    return json.loads(raw)


def license_from_manifest(manifest: dict) -> Tuple[str, str]:
    for key in ("license", "license_id", "rights", "availability"):
        val = manifest.get(key)
        if isinstance(val, str) and val.strip():
            low = val.lower()
            if "cc0" in low or "public domain" in low or low == "pd":
                return "ADMISSIBLE", val
            if "by-nc" in low or "noncommercial" in low or "non-commercial" in low:
                return "RESTRICTED", val
            if "cc-by" in low or "cc by" in low:
                return "ADMISSIBLE", val
    witnesses = manifest.get("witnesses") or []
    notes = []
    for w in witnesses:
        lic = (w.get("license") or w.get("rights") or "") if isinstance(w, dict) else ""
        if lic:
            notes.append(str(lic))
    note = "; ".join(notes) if notes else "see_tei_header"
    prefix = str(manifest.get("publisher_prefix") or manifest.get("prefix") or "")
    slug = str(manifest.get("slug") or "")
    if "pd" in prefix or "/pd/" in slug:
        return "ADMISSIBLE", note + "|openzen_pd_prefix"
    if notes:
        joined = " ".join(notes).lower()
        if "public domain" in joined or "cc0" in joined:
            return "ADMISSIBLE", note
        if "by-nc" in joined:
            return "RESTRICTED", note
    return "UNKNOWN", note


def extract_divs(tei_path: Path) -> List[Dict[str, str]]:
    """Estrae unita dal body TEI: blocchi head+p (koan/versi), ignora teiHeader."""
    tree = ET.parse(tei_path)
    root = tree.getroot()
    body = root.find(f".//{TEI}body")
    if body is None:
        body = root.find(f".//{TEI}text")
    if body is None:
        return []

    units: List[Dict[str, str]] = []
    # Prefer div[@type]
    divs = [d for d in body.iter(f"{TEI}div")]
    if divs:
        for i, div in enumerate(divs, 1):
            children = list(div.findall(f"{TEI}div"))
            if children and len(_text(div)) > 2000:
                continue
            head = div.find(f"{TEI}head")
            title = _text(head) if head is not None else div.attrib.get("type") or f"div_{i}"
            body_txt = _text(div)
            if head is not None:
                ht = _text(head)
                if body_txt.startswith(ht):
                    body_txt = body_txt[len(ht) :].strip()
            if len(body_txt) < 40:
                continue
            units.append({"locator": title or f"u{i}", "text": body_txt, "div_type": div.attrib.get("type", "")})
        if units:
            return units

    # Gateless-style: sequence of head followed by paragraphs until next head
    children = list(body.iter())
    # walk direct structural: all heads in body order
    heads = [h for h in body.iter(f"{TEI}head")]
    if heads:
        flat_nodes = []
        for el in body.iter():
            if el.tag in {f"{TEI}head", f"{TEI}p", f"{TEI}lg"}:
                flat_nodes.append(el)
        current_title = None
        buf: List[str] = []

        def flush():
            nonlocal current_title, buf
            if current_title is None:
                buf = []
                return
            text = " ".join(buf).strip()
            text = re.sub(r"\s+", " ", text)
            if len(text) >= 40:
                units.append({"locator": current_title, "text": text, "div_type": "head_block"})
            buf = []

        for el in flat_nodes:
            if el.tag == f"{TEI}head":
                flush()
                current_title = _text(el) or f"h{len(units)+1}"
            else:
                t = _text(el)
                if t:
                    buf.append(t)
        flush()
        if units:
            return units

    # fallback paragraphs in body only
    for i, p in enumerate(body.iter(f"{TEI}p"), 1):
        t = _text(p)
        if len(t) > 40:
            units.append({"locator": f"p{i}", "text": t, "div_type": "p"})
    return units


def snapshot_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
