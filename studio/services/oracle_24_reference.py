"""Conta il foglio di riferimento. Non lo adotta."""
from __future__ import annotations

import importlib.util
import json
from functools import lru_cache
from typing import Any

from studio.services.oracle_24_render import PACKAGE


def _tools():
    path = PACKAGE / "tools" / "verify_book.py"
    spec = importlib.util.spec_from_file_location("verify_book_reference", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=1)
def reference_measure() -> dict[str, Any]:
    tools = _tools()
    root = PACKAGE / "reference"
    families = json.loads((root / "families.json").read_text(encoding="utf-8"))
    manifest = json.loads((root / "page_manifest.json").read_text(encoding="utf-8"))
    counted = tools.exact_language_count(families)
    tokens = [
        token
        for family in families
        for bank in family["banks"]
        for fragment in bank
        for token in tools.words(fragment)
    ]
    pages = [page for page in manifest if page.get("kind") == "text"]
    page_forms = [
        len({token for row in page["records"] for token in tools.words(row["text"])})
        for page in pages
    ]
    paths = sum(len(family["banks"][0]) * len(family["banks"][1]) * len(family["banks"][2]) for family in families)
    mean = sum(page_forms) / len(page_forms)
    return {
        "adopted": False,
        "book_ready": False,
        "approved": False,
        "paths": paths,
        "distinct_union": counted["distinct_union"],
        "duplicate_paths": paths - counted["distinct_union"],
        "cross_type_overlap": counted["cross_type_overlap"],
        "distinct_forms": len(set(tokens)),
        "forms_min": min(page_forms),
        "forms_max": max(page_forms),
        "forms_mean": mean,
        "target_forms_per_page": 300,
        "note": (
            "Il foglio di riferimento non è questo libro. "
            f"Frasi distinte: {counted['distinct_union']}. Ripetute esatte: {paths - counted['distinct_union']}. "
            f"Forme diverse in tutto: {len(set(tokens))}. "
            f"A pagina, da {min(page_forms)} a {max(page_forms)}, media {round(mean)}. "
            "L'obiettivo di 300 forme a pagina resta."
        ),
    }
