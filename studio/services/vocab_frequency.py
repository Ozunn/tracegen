"""Frequenza come preferenza (soft): non esclude forme rare."""
from __future__ import annotations

from typing import Any

_WORDFREQ = None
_WF_ERR = ""


def _lazy_wordfreq() -> Any:
    global _WORDFREQ, _WF_ERR
    if _WORDFREQ is not None or _WF_ERR:
        return _WORDFREQ
    try:
        import wordfreq  # type: ignore

        _WORDFREQ = wordfreq
    except Exception as exc:  # noqa: BLE001 — soft optional
        _WF_ERR = str(exc)[:160]
        _WORDFREQ = False
    return _WORDFREQ


def frequency_preference(form: str) -> dict[str, Any]:
    """
    Restituisce zipf IT se wordfreq e' disponibile.
    UNKNOWN non autorizza esclusione; uso = ranking / UI.
    """
    f = (form or "").strip()
    base = {
        "form": f,
        "role": "soft_preference",
        "hard_exclude": False,
        "source": "wordfreq",
        "lang": "it",
    }
    if not f:
        return {**base, "status": "NOT_APPLICABLE", "zipf": None, "note": "forma_vuota"}
    wf = _lazy_wordfreq()
    if wf is False or wf is None:
        return {
            **base,
            "status": "UNKNOWN",
            "zipf": None,
            "note": "wordfreq_non_disponibile",
            "error": _WF_ERR or "",
        }
    try:
        z = float(wf.zipf_frequency(f.casefold(), "it"))
    except Exception as exc:  # noqa: BLE001
        return {
            **base,
            "status": "UNKNOWN",
            "zipf": None,
            "note": "zipf_error",
            "error": str(exc)[:120],
        }
    return {
        **base,
        "status": "OBSERVED",
        "zipf": round(z, 3),
        "note": "preferenza_mix_non_esclusione",
    }


def engine_status() -> dict[str, Any]:
    wf = _lazy_wordfreq()
    return {
        "ok": True,
        "wordfreq_available": bool(wf) and wf is not False,
        "error": _WF_ERR or "",
        "policy": "soft_preference_only",
    }
