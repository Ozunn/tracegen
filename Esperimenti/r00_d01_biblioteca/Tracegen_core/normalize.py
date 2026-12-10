"""Normalizzazione non distruttiva del significato."""
from __future__ import annotations

import re
import unicodedata


def normalize_text(text: str) -> dict:
    original = text
    t = unicodedata.normalize("NFC", text)
    t = t.replace("\u00a0", " ").replace("\u200b", "")
    t = t.replace("’", "'").replace("‘", "'").replace("`", "'")
    t = t.replace("“", '"').replace("”", '"')
    t = re.sub(r"\[Illustration:[^\]]*\]", " ", t, flags=re.I)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    t = t.strip()
    return {
        "original_text": original,
        "normalized_text": t,
        "unicode_form": "NFC",
        "ops": ["NFC", "nbsp_zwsp", "apostrophe_unify", "illustration_marker_strip", "space_collapse"],
    }
