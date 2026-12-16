"""Fixture famiglia S00 — definizione pura, senza motore."""
from __future__ import annotations

FAMILY_ID = "S0_SUPERVISOR_V2S_ADJFP"
SEED = 32001
STATUS = "CANDIDATE"

SYMBOLS = ("square", "triangle", "rhombus", "circle")
SYMBOL_LABELS = {
    "square": "quadrato",
    "triangle": "triangolo",
    "rhombus": "rombo",
    "circle": "cerchio",
}

# Lucchetto dichiarato (schema), non certificazione editoriale.
LOCK = {
    "square": {"role": "V", "require_tag_substr": ["VER:ind+pres+2+s"]},
    "triangle": {"role": "ADV", "require_tag_substr": ["ADV"]},
    "rhombus": {"role": "ADJ", "require_tag_substr": ["ADJ:pos+f+p"]},
    "circle": {"role": "NOUN", "require_tag_substr": ["NOUN-F:p"]},
}

LEXICA = {
    "square": ["meriti", "desideri", "cerchi"],
    "triangle": ["davvero", "ancora", "sempre"],
    "rhombus": ["nuove", "diverse", "migliori"],
    "circle": ["occasioni", "possibilità", "prospettive"],
}

N = 3
D = 2
P_SYMBOL = 3
R_MAX = 2
SCHEMA_NAME = "V.ind.pres.2s + ADV + ADJ.fp + NOUN.fp"
