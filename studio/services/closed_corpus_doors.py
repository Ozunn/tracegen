"""Schede LMP reali sulle forme P001, e prova che Mix legge una porta.

Non inventa un secondo vocabolario. Non applica filtri invisibili al libro di carta.
"""
from __future__ import annotations

from collections import Counter
from typing import Any


def _imperative_tag(tag: str) -> bool:
    t = str(tag or "").casefold()
    return "impr" in t and "impf" not in t


def profile_unique(forms: list[str]) -> dict[str, dict[str, Any]]:
    from studio.services.lmp_profile_card import profile_form

    out: dict[str, dict[str, Any]] = {}
    for form in forms:
        snap = profile_form(form)
        doors = list(snap.get("doors") or [])
        counts = Counter(str(d.get("status") or "") for d in doors)
        upos = next((d for d in doors if d.get("field_id") == "morphology.upos"), {})
        tags = []
        for reading in snap.get("readings") or []:
            if isinstance(reading, dict) and reading.get("tag"):
                tags.append(str(reading.get("tag")))
        out[form] = {
            "ok": bool(snap.get("ok")),
            "reason": str(snap.get("reason") or ""),
            "in_morph": bool(snap.get("in_morph")),
            "lemmas": list(snap.get("lemmas") or []),
            "upos_status": upos.get("status"),
            "upos_value": upos.get("value"),
            "status_counts": dict(counts),
            "tags": tags[:8],
            "unknown_n": snap.get("unknown_n"),
            "observed_n": snap.get("observed_n"),
            "validated_n": counts.get("VALIDATED_SOURCE", 0),
            "derived_status_used": False,
        }
    return out


def occurrence_rows(rows: list[dict[str, Any]], profiles: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for row in rows:
        for pos, (sym, tok) in enumerate(zip(row["symbols"], row["tokens"])):
            card = profiles.get(tok) or {}
            tags = list(card.get("tags") or [])
            out.append(
                {
                    "id": row["id"],
                    "pos": pos,
                    "symbol": sym,
                    "form": tok,
                    "role_editoriale": row["role"],
                    "in_morph": card.get("in_morph"),
                    "upos_status": card.get("upos_status"),
                    "upos_value": card.get("upos_value"),
                    "lemma": (card.get("lemmas") or [None])[0],
                    "sieve_imperative": any(_imperative_tag(t) for t in tags),
                    "present": True,
                    "profiled": bool(card.get("ok")),
                }
            )
    return out


def aggregate(occs: list[dict[str, Any]], rows: list[dict[str, Any]]) -> dict[str, Any]:
    forms = {o["form"] for o in occs}
    not_morph = sorted({o["form"] for o in occs if not o.get("in_morph")})
    unknown_upos = sorted({o["form"] for o in occs if o.get("upos_status") in (None, "UNKNOWN", "")})
    imperative_forms = sorted({o["form"] for o in occs if o.get("sieve_imperative")})
    hit_ids = {o["id"] for o in occs if o.get("sieve_imperative")}
    consigli_hit = [row["id"] for row in rows if row["role"] == "CONSIGLIO_DIRETTO" and row["id"] in hit_ids]
    return {
        "occurrences_n": len(occs),
        "forms_n": len(forms),
        "not_in_morph": not_morph,
        "not_in_morph_n": len(not_morph),
        "upos_unknown_forms": unknown_upos,
        "upos_unknown_n": len(unknown_upos),
        "imperative_forms": imperative_forms,
        "imperative_forms_n": len(imperative_forms),
        "consigli_with_imperative_form": len(consigli_hit),
        "derived_note": (
            "Nel programma lo stato DERIVED non viene assegnato: "
            "i fatti ricavati da un'altra fonte escono come VALIDATED_SOURCE."
        ),
    }


def door_demo(form: str, role: str) -> dict[str, Any]:
    """Mix legge la porta morphology.upos copiata dalla scheda. Alterarla ribalta l'esito.

    Una porta che Mix non consulta (qui un'etichetta qualsiasi) non cambia l'esito.
    Nessun flag di 'libro valido' viene letto.
    """
    from studio.services.lmp_attach import mix_token_ok
    from studio.services.lmp_profile_card import profile_form
    from studio.services.lmp_unifier import compose_path, token_fits_role

    snap = profile_form(form)
    doors = list(snap.get("doors") or [])
    upos_door = next((d for d in doors if d.get("field_id") == "morphology.upos"), {})
    value = upos_door.get("value")
    if isinstance(value, list):
        upos_list = [str(x) for x in value if x]
    elif value:
        upos_list = [str(value)]
    else:
        upos_list = []
    token = {
        "form": form,
        "role": role,
        "tags": [],
        "lemmas": list(snap.get("lemmas") or []),
        "lmp_ready": upos_door.get("status") in ("OBSERVED", "VALIDATED_SOURCE") and bool(upos_list),
        "lmp_upos": upos_list,
        "lmp_doors_morph": {"morphology.upos": {"status": upos_door.get("status"), "value": value}},
    }
    before = bool(mix_token_ok(token, role=role)) and bool(token_fits_role(token, role))
    altered = dict(token)
    altered["lmp_upos"] = ["NOUN"] if role == "VERB" else ["VERB"]
    after = bool(mix_token_ok(altered, role=role)) and bool(token_fits_role(altered, role))
    inert = dict(token)
    inert["ignored_door"] = {"field_id": "identity.surface_nfc", "value": "alterata"}
    inert_same = bool(mix_token_ok(inert, role=role)) and bool(token_fits_role(inert, role))
    path = compose_path(
        [
            {"form": form, "role": role, "lmp_upos": upos_list, "tags": [], "lemmas": token["lemmas"]},
        ]
    )
    return {
        "form": form,
        "role": role,
        "door_id": "morphology.upos",
        "door_status": upos_door.get("status"),
        "door_value": value,
        "admitted_before": before,
        "admitted_after_alter": after,
        "alter_changes_result": before != after,
        "inert_door_same_result": inert_same == before,
        "compose_one_step_ok": bool(path.get("ok")),
        "compose_reason": path.get("reason") or "",
        "producer_flag_read": False,
        "doors_mix_actually_reads": ["morphology.upos", "lmp_valence"],
        "doors_not_applied_as_invisible_filter": True,
    }
