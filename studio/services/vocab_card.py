"""Scheda forma Morph-it (ruolo, tipi, LMP lite, stato editoriale)."""
from __future__ import annotations

from typing import Any

from studio.services import vocab_blacklist as VB


def role_from_tag(tag: str) -> str:
    t = tag or ""
    if "VER:" in t:
        return "VERB"
    if t.startswith("ADV") or " ADV" in f" {t}":
        return "ADV"
    if "ADJ:" in t:
        return "ADJ"
    if "NOUN" in t:
        return "NOUN"
    if "PRO:" in t or "DET:" in t or "PRE" in t or "CON" in t:
        return "FUNC"
    return "UNKNOWN"


def card_from_rows(
    form: str,
    morph_rows: list[tuple[Any, ...]],
    *,
    bl: set[str],
) -> dict[str, Any]:
    from studio.services import editorial_classify as EC
    from studio.services import lmp_profile_card as LPC
    from studio.services import vocab_frequency as VF

    key = str(form).lower()
    tags = [str(t or "") for _, _, t in morph_rows]
    lemmas = []
    for _, lem, _ in morph_rows:
        if lem and lem not in lemmas:
            lemmas.append(lem)
    hint = VB.italian_hint(str(form), tags or [""])
    role = role_from_tag(tags[0] if tags else "")
    ed = EC.classify_form_editorial(str(form), tags)
    freq = VF.frequency_preference(str(form))
    status = str(ed.get("status") or "DA_VALUTARE")
    if key in bl and status != "ESCLUSA":
        status = "ESCLUSA"
    zipf = freq.get("zipf")
    # Lista: solo Morph osservato (veloce). Scheda completa = tab Schede LMP / profileLmpForm.
    observed, _readings, _losses = LPC._morph_observed(tags)
    return {
        "form": form,
        "form_key": key,
        "role": role,
        "lemmas": lemmas,
        "tags": tags[:6],
        "readings": [{"lemma": lem, "tag": tag} for _, lem, tag in morph_rows[:8]],
        "count": max(1, len(morph_rows)),
        "blacklisted": key in bl,
        "whitelisted": False,
        "kinds": hint["kinds"],
        "likely_italian": hint["likely_italian"],
        "ambiguous": len(morph_rows) > 1,
        "unknown_morph": len(morph_rows) == 0,
        "editorial_status": status,
        "editorial_reason": ed.get("reason_code") or "",
        "freq_zipf": zipf,
        "freq_status": freq.get("status") or "UNKNOWN",
        "lmp_observed_n": len(observed),
        "lmp_unknown_n": None,
        "lmp_doors": [
            {"field_id": k, "status": "OBSERVED", "value": v, "meaning_it": ""}
            for k, v in sorted(observed.items())
        ],
        "lmp_note": "Anteprima Morph; porte complete in Schede LMP",
        "freq_note": "preferenza; non esclude le rare",
        "examples": [],
        "phrase_ids": [],
    }
