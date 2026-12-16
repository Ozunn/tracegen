"""Stati proprieta': KNOWN / UNKNOWN / NOT_APPLICABLE / VALIDATED."""
from __future__ import annotations

KNOWN = "KNOWN"
UNKNOWN = "UNKNOWN"
NOT_APPLICABLE = "NOT_APPLICABLE"
VALIDATED = "VALIDATED"

ALLOWED = {KNOWN, UNKNOWN, NOT_APPLICABLE, VALIDATED}


def status_of(value) -> str:
    if value is None:
        return UNKNOWN
    if isinstance(value, str) and value in ALLOWED:
        return value
    if isinstance(value, str) and value.upper() == UNKNOWN:
        return UNKNOWN
    if isinstance(value, (list, dict)) and not value:
        return UNKNOWN
    return KNOWN


def prop(value, *, na: bool = False, validated: bool = False) -> dict:
    """Incapsula valore + stato senza inventare."""
    if na:
        return {"value": None, "status": NOT_APPLICABLE}
    if validated and value is not None and value != UNKNOWN:
        return {"value": value, "status": VALIDATED}
    st = status_of(value)
    return {"value": None if st == UNKNOWN else value, "status": st}


def is_validated(cell: dict) -> bool:
    return isinstance(cell, dict) and cell.get("status") == VALIDATED


def card_validation(required_keys: list[str], card: dict) -> dict:
    missing = []
    unknown = []
    for k in required_keys:
        cell = card.get(k)
        if not isinstance(cell, dict):
            missing.append(k)
            continue
        if cell.get("status") == UNKNOWN:
            unknown.append(k)
        elif cell.get("status") not in ALLOWED:
            missing.append(k)
    complete = not missing and not unknown
    return {
        "required": required_keys,
        "missing": missing,
        "unknown": unknown,
        "complete_for_validation": complete,
        "validated_word": False if not complete else card.get("validated_word", False),
        "NOTE": "parola incompleta non puo' essere dichiarata VALIDATED",
    }
