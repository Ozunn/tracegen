"""Screening meccanico libreria (mandato 036 G2 / REV.A) — non giudizio semantico umano."""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from typing import Any

from studio.services.corpus_ocr import still_broken
from studio.services.identity_pool import annotate_aliases_identity
from studio.services.project_store import load_project, save_project
from studio.services.rights_screening import evaluate_phrase_rights, summarize_rights

_INCOMPLETE_LEAD = re.compile(
    r"(?i)^(E|Ed|Ma|Per[oò]|Poi|Cos[iì])\b"
)

_NUM_ONLY = re.compile(r"^[\d\W_]+$", re.UNICODE)
_HEADER = re.compile(
    r"(?i)^(sutta|capitolo|cap\.|indice|introduzione|prefazione|nota del|"
    r"traduzione|copyright|http|www\.|volume\b|sezione\b)"
)
_DIALOGUE_LEAD = re.compile(
    r"(?i)^(il buddha disse|egli disse|ella disse|disse:|rispose:|chiese:)"
)
_GEO_NARR = re.compile(
    r"(?i)\b(nella citta'|nella città|nel regno|sulla riva|andarono a|"
    r"giunsero a|partirono da)\b"
)
_TRUNC = re.compile(r"(?i)(\.\.\.|…|/|\d+\.\d+\.?)$")
_NP_FRAGMENT = re.compile(
    r"(?i)^(della|delle|dei|degli|del|dello|alla|alle|ai|agli|"
    r"nella|nelle|nei|negli|sul|sulla|sui|sugli)\b.*(\.\.\.|…)"
)
_BILARA_MARK = re.compile(
    r"(?i)\b(buddha|bhikkhu|sutta|nikaya|ananda|tathagata)\b"
)
_WORD = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ']+")
_IT_SUFFIX = re.compile(
    r"(?i)(mente|zione|zioni|tà|ismo|osi|osa|oso|are|ere|ire|ito|ita|ità|chi|ghi)$"
)
_IT_HINTS = (
    " che ",
    " non ",
    " per ",
    " una ",
    " uno ",
    " della ",
    " delle ",
    " dove ",
    " come ",
    " quando ",
    " questo ",
    " questa ",
    " sono ",
    " essere ",
    " dell",
    " nell",
    " è ",
    " e ",
    " la ",
    " il ",
    " lo ",
    " gli ",
    " le ",
    " di ",
    " del ",
    " dei ",
    " con ",
    " tra ",
    " fra ",
    " tu ",
    " mi ",
    " si ",
    " ti ",
)
_FUNCTION_TOKENS = frozenset(
    {
        "la",
        "le",
        "il",
        "lo",
        "gli",
        "i",
        "e",
        "a",
        "di",
        "da",
        "in",
        "su",
        "non",
        "un",
        "una",
        "uno",
        "che",
        "per",
    }
)


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def _words(raw: str) -> list[str]:
    return _WORD.findall(raw)


def _repetition_stutter(words: list[str]) -> bool:
    if len(words) < 3:
        return False
    normed = [w.casefold() for w in words]
    if len(set(normed)) == 1:
        only = normed[0]
        if only in _FUNCTION_TOKENS or len(only) <= 4:
            return True
    if len(normed) >= 3 and all(w in _FUNCTION_TOKENS for w in normed):
        return True
    return False


def _italian_likelihood(raw: str, low: str) -> bool:
    if any(ch in raw for ch in "àèéìòù"):
        return True
    padded = f" {low} "
    if any(h in padded for h in _IT_HINTS):
        return True
    words = _words(raw)
    if not words:
        return False
    if _repetition_stutter(words):
        return False
    longish = [w for w in words if len(w) >= 4]
    if len(longish) >= 2 and all(_WORD.fullmatch(w) for w in words):
        return True
    if any(_IT_SUFFIX.search(w) for w in words):
        return True
    # frasi brevi con lessico plausibile (es. «Meriti davvero nuove occasioni.»)
    if len(words) >= 3 and all(len(w) >= 3 for w in words):
        return True
    return False


def screen_text(text: str) -> dict[str, Any]:
    """Classificazione meccanica di un singolo pensiero/frase."""
    raw = _nfc((text or "").strip())
    reasons: list[str] = []
    if not raw:
        return {
            "status": "QUARANTENA",
            "reasons": ["empty"],
            "ok_mechanical": False,
        }
    if len(raw) < 8:
        reasons.append("too_short")
    if _NUM_ONLY.match(raw):
        reasons.append("non_lexical")
    if _HEADER.match(raw):
        reasons.append("header_or_meta")
    if _DIALOGUE_LEAD.match(raw):
        reasons.append("dialogue_lead_in")
    if _GEO_NARR.search(raw) and len(raw.split()) > 18:
        reasons.append("geo_narrative_suspect")
    if _TRUNC.search(raw) or raw.endswith(":"):
        reasons.append("truncated_or_dependent")
    if _NP_FRAGMENT.search(raw):
        reasons.append("np_fragment")
    if _BILARA_MARK.search(raw) and len(raw.split()) <= 14:
        reasons.append("bilara_fragment_suspect")
    if still_broken(raw):
        reasons.append("ocr_artifact")
    # pezzo dipendente tipico di unita' spezzata (senza chiusura a monte)
    if _INCOMPLETE_LEAD.match(raw) and len(raw.split()) <= 8:
        reasons.append("incomplete_continuation")
    words = _words(raw)
    if _repetition_stutter(words):
        reasons.append("repetition_stutter")
    low = raw.casefold()
    if not _italian_likelihood(raw, low):
        reasons.append("language_uncertain")
    if reasons:
        return {
            "status": "QUARANTENA",
            "reasons": reasons,
            "ok_mechanical": False,
            "text_nfc": raw,
        }
    return {
        "status": "AMMESSA_MECCANICA",
        "reasons": [],
        "ok_mechanical": True,
        "text_nfc": raw,
        "note": "controllo meccanico; non e' approvazione editoriale",
    }


def _apply_rights(ph: dict[str, Any], r: dict[str, Any]) -> dict[str, Any]:
    rights_r = evaluate_phrase_rights(ph)
    ph["rights_screen"] = rights_r
    if rights_r.get("quarantine") and r.get("status") == "AMMESSA_MECCANICA":
        reasons = list(r.get("reasons") or [])
        reasons.append("rights_unverified")
        return {
            **r,
            "status": "QUARANTENA",
            "reasons": reasons,
            "ok_mechanical": False,
            "rights_effective": rights_r.get("effective"),
        }
    return r


def screen_all_phrases(*, persist: bool = True) -> dict[str, Any]:
    proj = load_project()
    phrases = list(proj.get("phrases") or [])
    counts: Counter[str] = Counter()
    rights_counts: Counter[str] = Counter()
    samples: dict[str, list[dict[str, Any]]] = {
        "QUARANTENA": [],
        "AMMESSA_MECCANICA": [],
    }
    identity_tagged = annotate_aliases_identity(proj)
    for ph in phrases:
        r = screen_text(str(ph.get("text") or ""))
        r = _apply_rights(ph, r)
        rs = ph.get("rights_screen") or {}
        rights_counts[str(rs.get("effective") or "UNKNOWN")] += 1
        st = r["status"]
        counts[st] += 1
        ph["screen"] = {
            "status": st,
            "reasons": r.get("reasons") or [],
            "ok_mechanical": bool(r.get("ok_mechanical")),
            "policy": "phrase_screening_reva_v2",
            "rights_effective": (ph.get("rights_screen") or {}).get("effective"),
        }
        if len(samples[st]) < 12:
            samples[st].append(
                {
                    "id": ph.get("id"),
                    "text": (ph.get("text") or "")[:160],
                    "reasons": r.get("reasons") or [],
                    "source": ph.get("source") or ph.get("provenance"),
                    "rights_effective": (ph.get("rights_screen") or {}).get("effective"),
                }
            )
    proj["phrases"] = phrases
    pipe = dict(proj.get("pipeline") or {})
    pipe["P1"] = "ready" if phrases else "empty"
    proj["pipeline"] = pipe
    if persist:
        save_project(proj)
    return {
        "ok": True,
        "n": len(phrases),
        "counts": dict(counts),
        "rights_counts": dict(rights_counts),
        "identity_aliases_tagged": identity_tagged,
        "samples": samples,
        "persisted": persist,
        "not_editorial_pass": True,
        "policy": "phrase_screening_reva_v2",
    }


def library_rights_report() -> dict[str, Any]:
    """Diagnostica esplorabile da bridge/GUI senza rieseguire tutto il corpus."""
    proj = load_project()
    phrases = list(proj.get("phrases") or [])
    rc = summarize_rights(phrases)
    q_rights = sum(
        1
        for ph in phrases
        if (ph.get("rights_screen") or {}).get("quarantine")
        or "rights_unverified" in ((ph.get("screen") or {}).get("reasons") or [])
    )
    mech = Counter((ph.get("screen") or {}).get("status") for ph in phrases)
    return {
        "ok": True,
        "rights_counts": rc,
        "mechanical_counts": dict(mech),
        "quarantine_rights_n": q_rights,
        "n_phrases": len(phrases),
        "policy": "phrase_screening_reva_v2",
    }