"""Arricchisce scheda LMP da indici acquisiti (G2, mandato autore interno)."""
from __future__ import annotations

import json
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "Evergreen" / "LMP" / "acquired" / "lmp_sources.sqlite"


def db_ready() -> bool:
    return DB.is_file()


@lru_cache(maxsize=1)
def _con() -> sqlite3.Connection | None:
    if not db_ready():
        return None
    con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def source_status() -> dict[str, Any]:
    con = _con()
    if con is None:
        return {"ok": False, "reason": "index_missing", "sources": []}
    rows = list(con.execute("SELECT * FROM source_meta ORDER BY source"))
    return {
        "ok": True,
        "db": str(DB),
        "sources": [dict(r) for r in rows],
        "mandate": "AUTHOR_USE_MANDATE_20261212",
    }


def _lookup_lemma_keys(form: str, lemmas: list[str]) -> list[str]:
    keys: list[str] = []
    for x in [form] + list(lemmas):
        k = str(x or "").strip().casefold()
        if k and k not in keys:
            keys.append(k)
    return keys


def enrich_snapshot(snap: dict[str, Any]) -> dict[str, Any]:
    """Aggiorna porte UNKNOWN con fatti da fonti; aggiunge blocco sources_hit."""
    con = _con()
    form = str(snap.get("form") or "")
    lemmas = list(snap.get("lemmas") or [])
    # lemmas may be embedded only in readings
    if not lemmas:
        for r in snap.get("readings") or []:
            # readings from profile_from_tags don't have lemma; morph rows do
            pass
    keys = _lookup_lemma_keys(form, lemmas)
    if con is None or not keys:
        snap["enrichment"] = {"ok": False, "reason": "no_index_or_keys"}
        return snap

    hits: dict[str, Any] = {
        "omw_synsets": [],
        "wiki_glosses": [],
        "unimorph_feats": [],
        "tpas_patterns": [],
    }

    for k in keys:
        for row in con.execute(
            "SELECT synset, pack FROM omw_lemma WHERE lemma=? LIMIT 24", (k,)
        ):
            hits["omw_synsets"].append(
                {"lemma": k, "synset": row["synset"], "pack": row["pack"]}
            )
        for row in con.execute(
            "SELECT pos, gloss FROM wiki_lemma WHERE lemma=? LIMIT 8", (k,)
        ):
            hits["wiki_glosses"].append(
                {"lemma": k, "pos": row["pos"], "gloss": row["gloss"]}
            )
        for row in con.execute(
            "SELECT lemma, feats FROM unimorph_form WHERE form=? LIMIT 16", (k,)
        ):
            hits["unimorph_feats"].append(
                {"form": k, "lemma": row["lemma"], "feats": row["feats"]}
            )
        row = con.execute(
            "SELECT patterns_json, pattern_n FROM tpas_verb WHERE lemma=?", (k,)
        ).fetchone()
        if row:
            pats = json.loads(row["patterns_json"] or "[]")
            hits["tpas_patterns"].append(
                {
                    "lemma": k,
                    "pattern_n": row["pattern_n"],
                    "patterns": pats[:12],
                }
            )

    doors = list(snap.get("doors") or [])
    by = {d["field_id"]: d for d in doors}

    def _set(
        fid: str,
        value: Any,
        source: str,
        note: str,
        *,
        meaning_it: str = "",
        door_class: str = "DOOR_HARD_WHEN_VALIDATED",
    ) -> None:
        d = by.get(fid)
        if d is None:
            d = {
                "field_id": fid,
                "meaning_it": meaning_it,
                "door_class": door_class,
                "status": "UNKNOWN",
                "value": None,
                "note": "",
            }
            doors.append(d)
            by[fid] = d
        if d.get("status") == "OBSERVED" and d.get("value") not in (None, ""):
            return
        d["status"] = "VALIDATED_SOURCE"
        d["value"] = value
        d["note"] = note
        d["source"] = source

    if hits["omw_synsets"]:
        syns = sorted({x["synset"] for x in hits["omw_synsets"]})[:20]
        packs = sorted({x["pack"] for x in hits["omw_synsets"]})
        _set(
            "semantics.synset_ids",
            syns,
            "omw_" + "+".join(packs),
            "OMW MultiWordNet/ItalWordNet",
            meaning_it="Identita dei gruppi semantici",
        )

    if hits["wiki_glosses"]:
        glosses = [x["gloss"] for x in hits["wiki_glosses"][:5]]
        _set(
            "semantics.definition_ref",
            glosses,
            "wiktionary_it",
            "Kaikki it-extract (glosse IT)",
            meaning_it="Definizione italiana con provenienza",
        )

    if hits["unimorph_feats"]:
        feats = sorted({x["feats"] for x in hits["unimorph_feats"]})[:12]
        um_lemmas = sorted({x["lemma"] for x in hits["unimorph_feats"]})
        if "identity.lemma" in by and by["identity.lemma"].get("status") != "OBSERVED":
            if len(um_lemmas) == 1:
                _set("identity.lemma", um_lemmas[0], "unimorph_ita", "UniMorph")
        _set(
            "morphology.unimorph_feats",
            feats,
            "unimorph_ita",
            "UniMorph feature bundles",
        )
        if "morphology.unimorph_feats" not in by:
            doors.append(
                {
                    "field_id": "morphology.unimorph_feats",
                    "meaning_it": "Tratti UniMorph",
                    "door_class": "DOOR_HARD_OBSERVABLE",
                    "status": "VALIDATED_SOURCE",
                    "value": feats,
                    "note": "UniMorph Italian",
                    "source": "unimorph_ita",
                }
            )

    if hits["tpas_patterns"]:
        block = hits["tpas_patterns"][0]
        patterns = [
            p.get("pattern_string")
            for p in block.get("patterns") or []
            if p.get("pattern_string")
        ]
        _set(
            "syntax.argument_slots",
            patterns[:10],
            "tpas_sketch",
            "T-PAS patterns (archivio locale; LICENSE_UNKNOWN+mandato)",
        )
        for alt in (
            "syntax.valency_patterns",
            "syntax.predicate_argument_structure",
            "semantics.selectional_constraints",
        ):
            if alt in by:
                _set(alt, patterns[:10], "tpas_sketch", "T-PAS")

    observed_n = sum(
        1
        for d in doors
        if d.get("status") in ("OBSERVED", "VALIDATED_SOURCE")
    )
    snap["doors"] = doors
    snap["observed_n"] = observed_n
    snap["unknown_n"] = len(doors) - observed_n
    snap["doors_n"] = len(doors)
    snap["enrichment"] = {
        "ok": True,
        "keys": keys,
        "hits": {
            "omw_n": len(hits["omw_synsets"]),
            "wiki_n": len(hits["wiki_glosses"]),
            "unimorph_n": len(hits["unimorph_feats"]),
            "tpas_n": len(hits["tpas_patterns"]),
        },
        "mandate": "AUTHOR_USE_MANDATE_20261212",
    }
    snap["sources_hit"] = hits
    return snap
