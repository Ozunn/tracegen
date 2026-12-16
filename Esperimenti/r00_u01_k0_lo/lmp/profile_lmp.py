"""Profilazione LMP: fatti tipizzati sulle 173 dimensioni (UNKNOWN onesto)."""
from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB / "p3c"))

from lmp.fields_registry import empty_fact, load_fields_registry  # noqa: E402
from lmp.morph_map import parse_morphit_tag  # noqa: E402
from lexmath.integral_profile import candidate_pool, load_lex_indexes, morph_all_readings  # noqa: E402

DB = LAB / "p3c" / "data" / "morphit_048.sqlite"
OUT = LAB / "p3c" / "candidates"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def facts_for_form(form: str, con, lex: dict, field_ids: list[str]) -> list[dict]:
    morph = morph_all_readings(form, con)
    lf = lex["forms"].get(form.casefold())
    lex_readings = [r for r in lex["readings"] if lf and r.get("form_id") == lf.get("form_id")] if lf else []
    eid = f"form:{form}"
    ts = _now()
    facts = []
    base = dict(
        timestamp=ts, domain="it",
        source_version="morphit_048|lexdb", source_locator=str(DB.name),
    )

    facts.append(empty_fact(
        "identity.surface_nfc", eid, "form", value=form, status="OBSERVED",
        method="literal", evidence_id="surface", validation_status="VALIDATED",
        license="progetto", **base,
    ))
    facts.append(empty_fact(
        "identity.form_id", eid, "form",
        value=(lf or {}).get("form_id") or f"morph:{form}",
        status="OBSERVED", method="lexdb_or_morph", evidence_id="id",
        license="progetto/Morph-it", **base,
    ))
    lemmas = sorted({m["lemma"] for m in morph if m.get("lemma")})
    facts.append(empty_fact(
        "identity.lemma", eid, "lexeme",
        value=lemmas[0] if len(lemmas) == 1 else (lemmas or None),
        status="OBSERVED" if lemmas else "UNKNOWN",
        method="morphit", evidence_id="lemma", license="CC-BY-SA", **base,
    ))
    facts.append(empty_fact(
        "identity.lexeme_ids", eid, "form",
        value=lemmas or None, status="OBSERVED" if lemmas else "UNKNOWN",
        method="morphit", evidence_id="lemmas", license="CC-BY-SA", **base,
    ))
    reading_ids = [f"{m['lemma']}:{m['tag']}" for m in morph]
    facts.append(empty_fact(
        "identity.reading_ids", eid, "reading",
        value=reading_ids or None, status="OBSERVED" if reading_ids else "UNKNOWN",
        method="morphit_all_readings", evidence_id="readings", license="CC-BY-SA",
        validation_status="VALIDATED" if reading_ids else "NOT_VALIDATED", **base,
    ))
    facts.append(empty_fact(
        "identity.language", eid, "form", value="it", status="OBSERVED",
        method="project_domain", evidence_id="lang", validation_status="VALIDATED",
        license="progetto", **base,
    ))

    # morphology from first+all readings (preserve multiplicity in reading_ids)
    mapped = [parse_morphit_tag(m.get("tag") or "") for m in morph]
    upos_set = sorted({m.get("morphology.upos") for m in mapped if m.get("morphology.upos")})
    facts.append(empty_fact(
        "morphology.upos", eid, "reading",
        value=upos_set if len(upos_set) > 1 else (upos_set[0] if upos_set else None),
        status="OBSERVED" if upos_set else "UNKNOWN",
        method="morphit_map", evidence_id="upos", license="CC-BY-SA",
        parameters={"n_readings": len(morph), "mapping_loss": [x.get("mapping_loss") for x in mapped]},
        **base,
    ))
    # LexDB categories conservate in evidence di identity.reading_ids se presenti
    if lex_readings:
        facts.append(empty_fact(
            "identity.sense_ids", eid, "sense",
            value=[sid for r in lex_readings for sid in (r.get("sense_ids") or [])] or None,
            status="OBSERVED" if any(r.get("sense_ids") for r in lex_readings) else "UNKNOWN",
            method="lexdb", evidence_id="sense_ids", license="progetto", **base,
        ))

    filled = {f["field_id"] for f in facts}
    for fid in field_ids:
        if fid in filled:
            continue
        if fid == "ergonomics.grapheme_count":
            facts.append(empty_fact(
                fid, eid, "form", value=len(form), status="OBSERVED",
                method="len_unicode", evidence_id="graphemes", validation_status="VALIDATED",
                license="progetto", **base,
            ))
            continue

        if fid.startswith("mathematics."):
            facts.append(empty_fact(
                fid, eid, "form", status="UNKNOWN", method="deferred_catalog_math",
                evidence_id=None, **base,
            ))
            continue
        facts.append(empty_fact(
            fid, eid, "form", status="UNKNOWN",
            method="resource_pending_or_not_applicable_unchecked",
            evidence_id=None, **base,
        ))
    return facts


def profile_candidates_lmp(limit: int | None = None) -> dict:
    reg = load_fields_registry()
    field_ids = [f["field_id"] for f in reg["fields"]]
    pool = candidate_pool()
    if limit:
        pool = pool[:limit]
    lex = load_lex_indexes()
    con = sqlite3.connect(str(DB)) if DB.exists() else None
    sheets = []
    counts = {"OBSERVED": 0, "DERIVED": 0, "INFERRED": 0, "UNKNOWN": 0, "CONFLICT": 0, "NOT_APPLICABLE": 0}
    engine_used_fields = {
        "identity.surface_nfc", "identity.lemma", "identity.reading_ids",
        "morphology.upos", "mathematics.*",
    }
    for form in pool:
        facts = facts_for_form(form, con, lex, field_ids)
        for f in facts:
            counts[f.get("status", "UNKNOWN")] = counts.get(f.get("status", "UNKNOWN"), 0) + 1
        rid = next((f for f in facts if f["field_id"] == "identity.reading_ids"), {})
        sheets.append({
            "form": form,
            "facts_n": len(facts),
            "readings_n": len(rid.get("value") or []) if isinstance(rid.get("value"), list) else 0,
            "facts": facts,
            "has_individual_sheet": True,
            "complete_all_173_observed": False,
        })
    if con:
        con.close()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "LMP_SHEETS_SUMMARY.jsonl").write_text(
        "\n".join(json.dumps({
            "form": s["form"], "facts_n": s["facts_n"], "readings_n": s["readings_n"],
            "has_individual_sheet": True, "complete_all_173_observed": False,
        }, ensure_ascii=False) for s in sheets) + "\n",
        encoding="utf-8",
    )
    sample = [s for s in sheets if s["form"] in {"cura", "porta", "piano", "che", "ancora", "sono"}]
    if len(sample) < 3:
        sample.extend(sheets[:3])
    (OUT / "LMP_SHEETS_SAMPLE.json").write_text(
        json.dumps(sample, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    observed_fields = sum(1 for f in (sample[0]["facts"] if sample else []) if f.get("status") == "OBSERVED")
    return {
        "candidates_n": len(pool),
        "sheets_n": len(sheets),
        "fields_registry_n": reg["fields_n"],
        "fields_by_area": reg["by_area"],
        "fact_status_counts": counts,
        "every_candidate_has_sheet": len(sheets) == len(pool),
        "observed_fields_on_sample_sheet": observed_fields,
        "engine_connected_field_families": sorted(engine_used_fields),
        "cura_readings": next((s["readings_n"] for s in sheets if s["form"] == "cura"), None),
        "NOTE": "173 campi gestiti nel modello fatti; OBSERVED solo dove fonte reale",
    }
