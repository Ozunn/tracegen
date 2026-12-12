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
        "complit_glosses": [],
        "complit_known": [],
        "ud_frames": [],
        "flexit": [],
        "morphud": [],
        "ud_aux": [],
        "ud_noun": [],
    }
    tables = {
        r[0]
        for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }
    from studio.services import lmp_enrich_lexextra as LEX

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
            "SELECT form, lemma, feats FROM unimorph_form "
            "WHERE form=? OR lemma=? LIMIT 32",
            (k, k),
        ):
            hits["unimorph_feats"].append(
                {
                    "form": row["form"],
                    "lemma": row["lemma"],
                    "feats": row["feats"],
                }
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
        if "complit_lemma" in tables:
            row = con.execute(
                "SELECT 1 FROM complit_lemma WHERE lemma=? LIMIT 1", (k,)
            ).fetchone()
            if row:
                hits["complit_known"].append(k)
        if "complit_def" in tables:
            for row in con.execute(
                "SELECT gloss FROM complit_def WHERE lemma=? LIMIT 6", (k,)
            ):
                hits["complit_glosses"].append({"lemma": k, "gloss": row["gloss"]})
        if "ud_verb_frame" in tables:
            for row in con.execute(
                "SELECT frame, count FROM ud_verb_frame WHERE lemma=? "
                "ORDER BY count DESC LIMIT 8",
                (k,),
            ):
                hits["ud_frames"].append(
                    {"lemma": k, "frame": row["frame"], "count": row["count"]}
                )

    extra = LEX.collect_hits(con, keys, tables)
    hits["flexit"] = extra.get("flexit") or []
    hits["morphud"] = extra.get("morphud") or []
    hits["ud_aux"] = extra.get("ud_aux") or []
    hits["ud_noun"] = extra.get("ud_noun") or []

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
        st = d.get("status")
        # N/A resta chiuso; DEFERRED si puo' promuovere se arriva fonte reale
        if st == "NOT_APPLICABLE":
            return
        if st == "OBSERVED" and d.get("value") not in (None, ""):
            return
        if st == "VALIDATED_SOURCE" and d.get("value") not in (None, ""):
            return
        d["status"] = "VALIDATED_SOURCE"
        d["value"] = value
        d["note"] = note
        d["source"] = source
        if "door_class" not in d or not d.get("door_class"):
            d["door_class"] = door_class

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
    elif hits["complit_glosses"]:
        glosses = [x["gloss"] for x in hits["complit_glosses"][:5]]
        _set(
            "semantics.definition_ref",
            glosses,
            "complit_v1",
            "CompL-it glosse (GitHub v1.0)",
            meaning_it="Definizione italiana con provenienza",
        )

    # Tratti semantici: CompL se c'e'; altrimenti POS Wiki come tratto debole
    if hits["complit_glosses"]:
        _set(
            "semantics.semantic_traits",
            [x["gloss"] for x in hits["complit_glosses"][:5]],
            "complit_v1",
            "CompL-it glosse come tratti",
            meaning_it="Tratti / glosse CompL-it",
        )
    elif hits["wiki_glosses"]:
        pos_tags = sorted(
            {str(x.get("pos") or "") for x in hits["wiki_glosses"] if x.get("pos")}
        )
        if pos_tags:
            _set(
                "semantics.semantic_traits",
                pos_tags,
                "wiktionary_it",
                "POS Wikizionario come tratto debole",
                meaning_it="Tratti / glosse CompL-it",
            )
    if hits["complit_known"]:
        _set(
            "identity.complit_attested",
            True,
            "complit_v1",
            "Forma presente in CompL-it (~594k)",
            meaning_it="Attestata in CompL-it",
            door_class="ANAGRAFE",
        )

    if hits["unimorph_feats"]:
        from studio.services import lmp_enrich_derive as DER

        feats = sorted({x["feats"] for x in hits["unimorph_feats"]})[:12]
        um_lemmas = sorted(
            {str(x["lemma"]) for x in hits["unimorph_feats"] if x.get("lemma")}
        )
        if "identity.lemma" in by and by["identity.lemma"].get("status") != "OBSERVED":
            if len(um_lemmas) == 1:
                _set("identity.lemma", um_lemmas[0], "unimorph_ita", "UniMorph")
        _set(
            "morphology.unimorph_feats",
            feats,
            "unimorph_ita",
            "UniMorph feature bundles",
        )
        DER.apply_unimorph(feats, _set)
        if um_lemmas:
            pid = um_lemmas[0] if len(um_lemmas) == 1 else um_lemmas[:6]
            _set(
                "morphology.paradigm_id",
                pid,
                "unimorph_ita",
                "lemma paradigma UniMorph",
            )
            # inflection_class: solo Flex It (classe reale), non proxy UniMorph

    LEX.apply_flexit(hits["flexit"], _set)
    LEX.apply_morphud(hits["morphud"], _set)
    LEX.apply_verb_conj_from_lemma(lemmas or keys, _set)
    LEX.apply_ud_aux(hits["ud_aux"], _set)
    LEX.apply_ud_noun_mods(hits["ud_noun"], _set)
    LEX.apply_underspec_na(doors)
    # allomorfi: varianti Morph stesso lemma (dopo fill Morph)
    try:
        from studio.services import lmp_allomorph as ALLO

        ALLO.apply_morph_variants(form, lemmas, _set)
    except Exception:  # noqa: BLE001
        pass
    # order_constraints / modifier ADJ: ricerca 2026-12-12 esausta (LexIt no dump)
    od = by.get("syntax.order_constraints")
    if od and od.get("status") == "UNKNOWN":
        od["note"] = "sources_exhausted_no_lemma_order_lexicon_20261212"
    md = by.get("syntax.modifier_slots")
    if md and md.get("status") == "UNKNOWN":
        md["note"] = "sources_exhausted_no_adj_modifier_lexicon_20261212"

    if hits["tpas_patterns"]:
        from studio.services import lmp_enrich_derive as DER

        block = hits["tpas_patterns"][0]
        raw_pats = list(block.get("patterns") or [])
        patterns = [
            p.get("pattern_string")
            for p in raw_pats
            if p.get("pattern_string")
        ]
        labels = [
            str(p.get("label") or "")
            for p in raw_pats
            if p.get("label") is not None
        ]
        _set(
            "syntax.argument_slots",
            patterns[:10],
            "tpas_sketch",
            "T-PAS completo (permesso autore; 1165 verbi)",
        )
        if labels:
            _set(
                "syntax.frame_ids",
                labels[:20],
                "tpas_sketch",
                "id pattern T-PAS",
            )
        DER.apply_tpas_derived(raw_pats[:12], _set)
        # UD in parallelo: slot/modificatori complementari (non sovrascrive argument_slots)
        if hits["ud_frames"]:
            frames = [
                f"{x['frame']} (n={x['count']})" for x in hits["ud_frames"][:8]
            ]
            _set(
                "syntax.modifier_slots",
                frames,
                "ud_isdt_lexit_proxy",
                "frame UD come proxy slot/modificatori",
            )
            deps = sorted(
                {
                    str(x["frame"]).split(":")[0]
                    for x in hits["ud_frames"]
                    if x.get("frame")
                }
            )
            if deps:
                _set(
                    "syntax.dependent_types",
                    deps,
                    "ud_isdt_lexit_proxy",
                    "tipi dipendenza UD",
                )
    elif hits["ud_frames"]:
        frames = [f"{x['frame']} (n={x['count']})" for x in hits["ud_frames"][:8]]
        _set(
            "syntax.argument_slots",
            frames,
            "ud_isdt_lexit_proxy",
            "Proxy LexIt da UD ISDT (LexIt ufficiale non ha dump)",
        )
        deps = sorted(
            {
                str(x["frame"]).split(":")[0]
                for x in hits["ud_frames"]
                if x.get("frame")
            }
        )
        if deps:
            _set(
                "syntax.dependent_types",
                deps,
                "ud_isdt_lexit_proxy",
                "tipi dipendenza UD",
            )
            _set(
                "syntax.modifier_slots",
                frames,
                "ud_isdt_lexit_proxy",
                "frame UD proxy",
            )

    from studio.services import lmp_sheet_polish as POL

    snap["doors"] = doors
    snap.update(POL.recount(doors))
    snap["enrichment"] = {
        "ok": True,
        "keys": keys,
        "hits": {
            "omw_n": len(hits["omw_synsets"]),
            "wiki_n": len(hits["wiki_glosses"]),
            "unimorph_n": len(hits["unimorph_feats"]),
            "tpas_n": len(hits["tpas_patterns"]),
            "complit_n": len(hits["complit_known"]) + len(hits["complit_glosses"]),
            "ud_lexit_n": len(hits["ud_frames"]),
            "flexit_n": len(hits["flexit"]),
            "morphud_n": len(hits["morphud"]),
            "ud_aux_n": len(hits["ud_aux"]),
            "ud_noun_n": len(hits["ud_noun"]),
        },
        "mandate": "AUTHOR_USE_MANDATE_20261212",
    }
    snap["sources_hit"] = hits
    return snap
