"""Scheda profilo LMP: Morph OBSERVED + porte core UNKNOWN oneste (fase 3)."""
from __future__ import annotations

from typing import Any

from studio.services.morph_map import parse_morphit_tag

_OBSERVABLE_KEYS = (
    "morphology.upos",
    "morphology.xpos",
    "morphology.gender",
    "morphology.number",
    "morphology.person",
    "morphology.verb_form",
    "morphology.mood",
    "morphology.tense",
    "morphology.reflexive",
    "syntax.clitic_compatibility",
)

# Porte in scheda GUI (LexO/VocBench-like): anagrafe + porte Mix/deferred
_SHEET_CLASSES = frozenset(
    {
        "ANAGRAFE",
        "DOOR_HARD_OBSERVABLE",
        "DOOR_HARD_APPLICABLE",
        "DOOR_HARD_PARTIAL",
        "DOOR_HARD_WHEN_VALIDATED",
        "DOOR_DEFERRED",
    }
)


def _freeze_val(val: Any) -> Any:
    """Liste (es. clitici) non sono hashabili: tuple per set, lista in uscita."""
    if isinstance(val, list):
        return tuple(_freeze_val(x) for x in val)
    return val


def _thaw_val(val: Any) -> Any:
    if isinstance(val, tuple):
        return [_thaw_val(x) for x in val]
    return val


def _morph_observed(tags: list[str]) -> tuple[dict[str, Any], list[dict[str, Any]], list[str]]:
    readings: list[dict[str, Any]] = []
    merged: dict[str, set[Any]] = {k: set() for k in _OBSERVABLE_KEYS}
    losses: list[str] = []
    for tag in tags or []:
        mapped = parse_morphit_tag(str(tag or ""))
        readings.append(
            {
                "tag": tag,
                "traits": {k: mapped[k] for k in _OBSERVABLE_KEYS if k in mapped},
            }
        )
        for k in _OBSERVABLE_KEYS:
            if k in mapped and mapped[k] not in (None, ""):
                merged[k].add(_freeze_val(mapped[k]))
        losses.extend(mapped.get("mapping_loss") or [])
    values: dict[str, Any] = {}
    for k in _OBSERVABLE_KEYS:
        vals = sorted(merged[k], key=lambda x: str(x))
        if len(vals) == 1:
            values[k] = _thaw_val(vals[0])
        elif len(vals) > 1:
            values[k] = [_thaw_val(v) for v in vals]
    return values, readings, losses


def profile_from_tags(
    form: str,
    tags: list[str],
    lemmas: list[str] | None = None,
) -> dict[str, Any]:
    """Scheda completa porte core: Morph dove c'e'; resto UNKNOWN (no LLM)."""
    from studio.services import lmp_doors as LMPD

    lemmas = list(lemmas or [])
    observed, readings, losses = _morph_observed(tags)
    if form:
        observed["identity.surface_nfc"] = form
    if len(lemmas) == 1:
        observed["identity.lemma"] = lemmas[0]
    elif lemmas:
        observed["identity.lemma"] = lemmas

    core = LMPD._load_core()
    doors_out: list[dict[str, Any]] = []
    for d in core.get("doors") or []:
        klass = str(d.get("door_class") or "")
        if klass not in _SHEET_CLASSES:
            continue
        fid = str(d.get("field_id") or "")
        if not fid:
            continue
        if fid in observed and observed[fid] not in (None, ""):
            doors_out.append(
                {
                    "field_id": fid,
                    "meaning_it": d.get("meaning_it") or "",
                    "door_class": klass,
                    "status": "OBSERVED",
                    "value": observed[fid],
                    "note": "morph_map" if fid.startswith("morphology.") else "literal",
                }
            )
        else:
            note = "non_estratto_dal_tag"
            if klass == "DOOR_HARD_WHEN_VALIDATED":
                note = "serve_fonte_VALIDATED"
            elif klass == "DOOR_DEFERRED":
                note = "differita_day1"
            doors_out.append(
                {
                    "field_id": fid,
                    "meaning_it": d.get("meaning_it") or "",
                    "door_class": klass,
                    "status": "UNKNOWN",
                    "value": None,
                    "note": note,
                }
            )

    # Se core assente: fallback solo Morph (compat test lite)
    if not doors_out:
        for k in _OBSERVABLE_KEYS:
            if k in observed:
                doors_out.append(
                    {
                        "field_id": k,
                        "meaning_it": "",
                        "door_class": "DOOR_HARD_OBSERVABLE",
                        "status": "OBSERVED",
                        "value": observed[k],
                        "note": "morph_map",
                    }
                )
            else:
                doors_out.append(
                    {
                        "field_id": k,
                        "meaning_it": "",
                        "door_class": "DOOR_HARD_OBSERVABLE",
                        "status": "UNKNOWN",
                        "value": None,
                        "note": "non_estratto_dal_tag",
                    }
                )
        doors_out.insert(
            0,
            {
                "field_id": "identity.surface_nfc",
                "meaning_it": "Forma stampabile",
                "door_class": "ANAGRAFE",
                "status": "OBSERVED",
                "value": form,
                "note": "literal",
            },
        )
        doors_out.insert(
            1,
            {
                "field_id": "identity.lemma",
                "meaning_it": "Lemma",
                "door_class": "ANAGRAFE",
                "status": "OBSERVED" if lemmas else "UNKNOWN",
                "value": lemmas[0] if len(lemmas) == 1 else (lemmas or None),
                "note": "morphit",
            },
        )

    from studio.services import lmp_sheet_polish as POL

    POL.polish_doors(
        doors_out,
        form=form,
        lemmas=lemmas,
        readings=readings,
        tags=list(tags or []),
        upos=observed.get("morphology.upos"),
    )
    counts = POL.recount(doors_out)
    snap = {
        "form": form,
        "lemmas": lemmas,
        "doors": doors_out,
        "readings_n": len(tags or []),
        "readings": readings,
        "mapping_loss": sorted(set(losses)),
        "note": (
            "Scheda LMP: Morph OBSERVED; N/A se non applicabile; "
            "DEFERRED se differita; fonti G2 = VALIDATED_SOURCE. "
            "Niente inventato. Mandato autore 2026-12-12."
        ),
        **counts,
    }
    try:
        from studio.services import lmp_enrich as ENR

        snap = ENR.enrich_snapshot(snap)
    except Exception as exc:  # noqa: BLE001 — scheda resta usabile
        snap["enrichment"] = {"ok": False, "reason": f"enrich_error:{exc}"}
    return snap


def doors_plain_text(snapshot: dict[str, Any]) -> str:
    lines = [snapshot.get("note") or ""]
    for d in snapshot.get("doors") or []:
        mean = d.get("meaning_it") or ""
        head = d.get("field_id") or ""
        if mean:
            head = f"{head} — {mean}"
        lines.append(f"{head}: {d.get('status')} = {d.get('value')}")
    return "\n".join(lines)


def profile_form(form: str) -> dict[str, Any]:
    """Scheda da forma Morph-it (anche usata da Alias sulla stessa grafia)."""
    from studio.services import vocab_service as VS

    form_s = str(form or "").strip()
    if not form_s:
        return {"ok": False, "reason": "empty_form"}
    con = VS._connect()
    if con is None:
        return {"ok": False, "reason": "morphit_missing"}
    try:
        rows = list(
            con.execute(
                "SELECT form, lemma, tag FROM morph WHERE lower(form)=? LIMIT 24",
                (form_s.casefold(),),
            )
        )
    finally:
        con.close()
    tags = [str(t or "") for _, _, t in rows]
    lemmas: list[str] = []
    for _, lem, _ in rows:
        if lem and str(lem) not in lemmas:
            lemmas.append(str(lem))
    disp = str(rows[0][0]) if rows else form_s
    snap = profile_from_tags(disp, tags, lemmas)
    snap["ok"] = True
    snap["morph_rows_n"] = len(rows)
    snap["in_morph"] = bool(rows)
    return snap
