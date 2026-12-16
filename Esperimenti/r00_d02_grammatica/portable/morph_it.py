"""Caricamento Morph-it! (formato ufficiale: form\\tlemma\\ttag)."""
from __future__ import annotations

import json
import os
import unicodedata
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent
LAB = ROOT.parent


def _candidates() -> list[Path]:
    env = os.environ.get("TRACEGEN_MORPHIT_PATH")
    profile = os.environ.get("TRACEGEN_PROFILE", "FULL_RESOURCE")
    fixture = LAB / "fixtures" / "morph_it_mini.txt"
    full = LAB.parent / "r00_lingua" / ".cache" / "current_version" / "morph-it_048.txt"
    out = []
    if env:
        out.append(Path(env))
    if profile == "REVIEW_FIXTURE":
        out.extend([fixture, full, ROOT / ".cache" / "current_version" / "morph-it_048.txt"])
    else:
        out.extend([full, fixture, ROOT / ".cache" / "current_version" / "morph-it_048.txt"])
    return out


def resolve_morph_path() -> Path:
    for p in _candidates():
        if p.exists():
            return p
    return _candidates()[-1]


def parse_tag(tag: str) -> dict:
    t = tag.upper()
    out = {
        "raw": tag,
        "pos": "UNK",
        "gender": None,
        "number": None,
        "finite_3s": False,
        "finite_ind_pres": False,
    }
    if t.startswith("NOUN") or t.startswith("NPR"):
        out["pos"] = "NOUN"
        if "NOUN-M" in t or t.startswith("NPR"):
            out["gender"] = "m" if "NOUN-F" not in t else "f"
        if "NOUN-F" in t:
            out["gender"] = "f"
        if "NOUN-M" in t:
            out["gender"] = "m"
        out["number"] = "p" if t.endswith(":P") else ("s" if t.endswith(":S") else None)
    elif t.startswith("VER"):
        out["pos"] = "VER"
        low = tag.lower()
        if "ind+pres" in low:
            out["finite_ind_pres"] = True
            if "+3+s" in low:
                out["finite_3s"] = True
    elif t.startswith("ADJ"):
        out["pos"] = "ADJ"
        if "+F+" in t or t.endswith("+F") or ":F" in t:
            out["gender"] = "f"
        elif "+M+" in t or ":M" in t:
            out["gender"] = "m"
        if "+P" in t or t.endswith(":P"):
            out["number"] = "p"
        elif "+S" in t or t.endswith(":S"):
            out["number"] = "s"
    elif t.startswith("ADV"):
        out["pos"] = "ADV"
    elif t.startswith("DET") or t.startswith("ART"):
        out["pos"] = "DET"
        if "ART-F" in t or ":F" in t or "-F" in t:
            out["gender"] = "f"
        if "ART-M" in t or ":M" in t or "-M" in t:
            out["gender"] = "m"
        out["number"] = "p" if (":P" in t or "+P" in t) else ("s" if (":S" in t or "+S" in t) else None)
    elif t.startswith("PRE") or t.startswith("ADP"):
        out["pos"] = "PRE"
    elif t.startswith("CON"):
        out["pos"] = "CON"
    elif t.startswith("PRO"):
        out["pos"] = "PRO"
    elif t.startswith("AUX"):
        out["pos"] = "AUX"
    return out


def _fold(s: str) -> str:
    nk = unicodedata.normalize("NFD", s.casefold())
    return "".join(c for c in nk if unicodedata.category(c) != "Mn")


def load_index(limit_forms: int | None = None, path: Path | None = None) -> Dict[str, List[dict]]:
    morph = path or resolve_morph_path()
    idx: Dict[str, List[dict]] = {}
    fold_map: Dict[str, str] = {}
    enc = "utf-8"
    raw = morph.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
        enc = "latin-1"
    for i, line in enumerate(text.splitlines()):
        if limit_forms and i >= limit_forms:
            break
        parts = line.strip().split("\t")
        if len(parts) < 3:
            continue
        form, lemma, tag = parts[0], parts[1], parts[2]
        key = form.casefold()
        entry = {"form": form, "lemma": lemma, **parse_tag(tag)}
        idx.setdefault(key, []).append(entry)
        folded = _fold(key)
        if folded != key:
            fold_map[folded] = key
    for folded, accented in fold_map.items():
        if folded not in idx:
            idx[folded] = idx[accented]
    meta = {
        "forms": len(idx),
        "source": str(morph),
        "encoding": enc,
        "profile": "FIXTURE" if "morph_it_mini" in morph.name else "FULL",
    }
    cache = ROOT / ".cache"
    cache.mkdir(parents=True, exist_ok=True)
    (cache / "morph_index_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return idx


def analyze(form: str, idx: Dict[str, List[dict]]) -> List[dict]:
    key = form.casefold()
    if key in idx:
        return idx[key]
    return idx.get(_fold(key), [])
