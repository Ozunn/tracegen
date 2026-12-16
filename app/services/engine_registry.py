"""Selezione esplicita del motore di chiusura per bundle (no fallback silenzioso)."""
from __future__ import annotations

from collections.abc import Callable

from app.adapters.paths import ensure_lab_on_path

ensure_lab_on_path()
from expansion.closed_imp import closed_imp, interpret as interpret_imp  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

# Motori conosciuti (riferimenti reali)
ENGINES = {
    "k0_s08_closed_k03": {
        "engine_id": "k0_s08_closed_k03",
        "language_version": "K0.5_S08",
        "lexicon_version": "lexobj/data@k0.3",
        "semantic_model": "compose.engine_k03+LexDB",
        "closure_policy": "compose.closed_k03.closed_fn",
        "min_len": 3,
        "horizon": 3,
        "evidence_reference": "certificate/K0 + book/config_k0.json",
    },
    "probe019_closed_imp": {
        "engine_id": "probe019_closed_imp",
        "language_version": "MODEL_019_PARTIAL",
        "lexicon_version": "expansion/lex_tags.json",
        "semantic_model": "expansion.closed_imp",
        "closure_policy": "R_IMP_2ADV|R_IMP_3ADV",
        "min_len": 3,
        "horizon": 4,
        "evidence_reference": "expansion probe 019",
    },
    "probe025_closed_expand": {
        "engine_id": "probe025_closed_expand",
        "language_version": "MODEL_025_PARTIAL",
        "lexicon_version": "expansion/lex_expand_025.json",
        "semantic_model": "expansion.closed_expand_025",
        "closure_policy": "IMP/ADV+NOM+MOD+DUP+TRAIL_IMP",
        "min_len": 3,
        "horizon": 7,
        "evidence_reference": "results/BOOK_GLOBAL_M4_027.json",
    },
    "p3c_catalog": {
        "engine_id": "p3c_catalog",
        "language_version": "P3C_CATALOG_029",
        "lexicon_version": "bundle.active_catalog_L",
        "semantic_model": "engines.p3c_catalog",
        "closure_policy": "CLOSED_CATALOG via trie formulazioni",
        "min_len": 3,
        "horizon": 8,
        "evidence_reference": "p3c/engines/p3c_catalog + bundle catalog_source",
        "navigation_profile": "P3C_COMPATIBLE_CHOICE",
    },
}


def infer_engine_id(bundle: dict) -> str | None:
    meta = bundle.get("engine") or {}
    explicit = meta.get("engine_id")
    # engine_id esplicito sconosciuto: NON inferire dai tag (Prompt 030)
    if explicit:
        return explicit if explicit in ENGINES else None
    bid = (bundle.get("id") or "")
    tags = set(bundle.get("tags") or [])
    if (
        "p3c" in tags
        or (bundle.get("profile") or "").startswith("P3C")
        or bid.startswith("p3c_")
    ):
        return "p3c_catalog"
    if bid == "k0_s08" or "k0" in tags or "certified_technical" in tags:
        return "k0_s08_closed_k03"
    if (
        "expand025" in tags
        or "research027" in tags
        or "block_sat_only" in tags
        or bid.startswith("expand_025")
        or bid.startswith("feasible_026")
    ):
        return "probe025_closed_expand"
    if "diverse" in tags or "historical" in tags or "printed_repeat" in tags or "P1" in (bundle.get("profile") or ""):
        return "probe019_closed_imp"
    if (bundle.get("profile") or "").startswith("P3_STUDY"):
        return "probe019_closed_imp"
    return None


def resolve(bundle: dict) -> dict:
    eid = infer_engine_id(bundle)
    if not eid:
        return {"engine_id": None, "closed_fn": None, "meta": None, "status": "NOT_EVALUATED"}
    meta = dict(ENGINES[eid])
    meta["navigation_profile"] = bundle.get("profile") or "UNKNOWN"
    if eid == "k0_s08_closed_k03":
        from compose.closed_k03 import closed_fn, get_db  # noqa: WPS
        get_db()  # ensure load
        gated = editorial_gate(closed_fn, meta["min_len"])
        return {"engine_id": eid, "closed_fn": gated, "meta": meta, "status": "READY", "interpret": None}
    if eid == "probe019_closed_imp":
        gated = editorial_gate(closed_imp, meta["min_len"])
        return {
            "engine_id": eid,
            "closed_fn": gated,
            "meta": meta,
            "status": "READY",
            "interpret": interpret_imp,
        }
    if eid == "probe025_closed_expand":
        from expansion.closed_expand_025 import closed_expand, interpret as interpret_025

        gated = editorial_gate(closed_expand, meta["min_len"])
        return {
            "engine_id": eid,
            "closed_fn": gated,
            "meta": meta,
            "status": "READY",
            "interpret": interpret_025,
        }
    if eid == "p3c_catalog":
        from engines.p3c_catalog import closed_fn_factory  # noqa: E402

        catalog = bundle.get("active_catalog_L") or []
        sentences = [tuple(s) for s in catalog if isinstance(s, (list, tuple)) and len(s) >= 1]
        if not sentences:
            return {
                "engine_id": eid,
                "closed_fn": None,
                "meta": meta,
                "status": "UNKNOWN",
                "interpret": None,
                "note": "catalogo mancante nel bundle",
            }
        closed_raw, interpret, _trie = closed_fn_factory(sentences)
        gated = editorial_gate(closed_raw, meta["min_len"])
        meta = dict(meta)
        meta["catalog_source"] = (bundle.get("engine") or {}).get("catalog_source") or bundle.get("catalog_source")
        meta["catalog_n"] = len(sentences)
        return {
            "engine_id": eid,
            "closed_fn": gated,
            "meta": meta,
            "status": "READY",
            "interpret": interpret,
        }
    return {"engine_id": eid, "closed_fn": None, "meta": meta, "status": "NOT_EVALUATED"}


def stamp_engine_fields(bundle: dict) -> dict:
    r = resolve(bundle)
    if r["meta"]:
        bundle["engine"] = r["meta"]
    else:
        bundle["engine"] = {
            "engine_id": None,
            "note": "motore non dichiarato: valutazione NOT_EVALUATED",
        }
    return bundle
