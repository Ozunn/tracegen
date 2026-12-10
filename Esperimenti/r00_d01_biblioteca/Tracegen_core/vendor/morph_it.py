"""Caricamento Morph-it! (LGPL / CC BY-SA 2.0) in indice locale."""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent
# dizionario esterno (non redistribuito nello ZIP se troppo grande)
_CANDIDATES = [
    Path(__file__).resolve().parents[3] / "r00_lingua" / ".cache" / "current_version" / "morph-it_048.txt",
    ROOT / ".cache" / "current_version" / "morph-it_048.txt",
]
MORPH = next((p for p in _CANDIDATES if p.exists()), _CANDIDATES[0])
CACHE_IDX = ROOT / ".cache" / "morph_index_meta.json"


def parse_tag(tag: str) -> dict:
    out = {
        "raw": tag,
        "pos": "UNK",
        "gender": None,
        "number": None,
        "finite_3s": False,
        "finite_ind_pres": False,
    }
    if tag.startswith("NOUN"):
        out["pos"] = "NOUN"
        out["gender"] = "m" if "NOUN-M" in tag else ("f" if "NOUN-F" in tag else None)
        out["number"] = "p" if tag.endswith(":p") else ("s" if tag.endswith(":s") else None)
    elif tag.startswith("VER"):
        out["pos"] = "VER"
        if "ind+pres" in tag:
            out["finite_ind_pres"] = True
            if "+3+s" in tag:
                out["finite_3s"] = True
    elif tag.startswith("ADJ"):
        out["pos"] = "ADJ"
    elif tag.startswith("ADV"):
        out["pos"] = "ADV"
    elif tag.startswith("DET") or tag.startswith("ART"):
        out["pos"] = "DET"
        if "ART-M" in tag or "DET" in tag and ":m" in tag.lower():
            out["gender"] = "m" if "-M" in tag or ":m" in tag else out["gender"]
        if "ART-F" in tag:
            out["gender"] = "f"
        if "ART-M" in tag:
            out["gender"] = "m"
        out["number"] = "p" if "+p" in tag or tag.endswith(":p") else (
            "s" if "+s" in tag or tag.endswith(":s") else None
        )
    elif tag.startswith("PRE"):
        out["pos"] = "PRE"
    elif tag.startswith("CON"):
        out["pos"] = "CON"
    elif tag.startswith("PRO"):
        out["pos"] = "PRO"
    elif tag.startswith("NPR"):
        out["pos"] = "NOUN"
    return out


def _fold(s: str) -> str:
    # normalizza accenti: verita <-> verità per lookup secondario
    nk = unicodedata.normalize("NFD", s.casefold())
    return "".join(c for c in nk if unicodedata.category(c) != "Mn")


def load_index(limit_forms: int | None = None) -> Dict[str, List[dict]]:
    idx: Dict[str, List[dict]] = {}
    fold_map: Dict[str, str] = {}
    # Morph-it ufficiale e tipicamente Latin-1 / ISO-8859-1
    with MORPH.open(encoding="latin-1", errors="strict") as f:
        for i, line in enumerate(f):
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
    # alias senza accento -> forma accentata canonica
    for folded, accented in fold_map.items():
        if folded not in idx:
            idx[folded] = idx[accented]
    meta = {
        "forms": len(idx),
        "source": str(MORPH),
        "encoding": "latin-1",
        "license_note": "Morph-it! LGPL / CC BY-SA 2.0 - verificare redistribuzione",
    }
    CACHE_IDX.parent.mkdir(parents=True, exist_ok=True)
    CACHE_IDX.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return idx


def analyze(form: str, idx: Dict[str, List[dict]]) -> List[dict]:
    key = form.casefold()
    if key in idx:
        return idx[key]
    folded = _fold(key)
    return idx.get(folded, [])


def main() -> None:
    idx = load_index(limit_forms=None)
    samples = ["il", "ogni", "tempo", "cura", "ferite", "insegna", "silenzio", "verita", "verità"]
    out = {s: analyze(s, idx)[:3] for s in samples}
    path = ROOT / "results" / "morph_samples.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: [x.get("pos") for x in v] for k, v in out.items()}, ensure_ascii=False))
    print("forms", len(idx))


if __name__ == "__main__":
    main()
