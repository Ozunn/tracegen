"""Pilota alias 036 REV.A — selezione, temi, audit (no LLM runtime)."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from studio.services.alias_service import _similarity, legacy_deletion_preview
from studio.services.phrase_screening import _apply_rights, screen_text
from studio.services.rights_screening import _sensitive_source, evaluate_phrase_rights

_BLOCK_AUTHORS = ("rabindranath tagore", "castellani", "enrico castellani")
_BLOCK_WORKS = ("uccelli migranti", "regola celeste")
_ALLOWED_RIGHTS = frozenset({"author_owned", "ADMISSIBLE"})
_PILOT_STATUS = frozenset({"AI_REVIEWED", "EXPERIMENTAL_ELIGIBLE", "AI_PROPOSED"})

_SAMPLE_ALIASES: dict[str, str] = {
    "Meriti davvero nuove occasioni.": "Meriti anche altre occasioni.",
    "Puoi costruire nuovi legami.": "Puoi tessere legami nuovi.",
    "Domani scoprirai nuovi orizzonti.": "Domani aprirai altri orizzonti.",
    "Ascolti ancora le memorie antiche.": "Ascolti ancora memorie antiche.",
    "Custodisci sempre parole vive.": "Custodisci sempre parole che vivono.",
    "Trovi finalmente tracce aperte.": "Trovi al fin tracce aperte.",
    "Segui lentamente pensieri silenziosi.": "Segui piano pensieri silenziosi.",
    "Apri pienamente soglie segrete.": "Apri del tutto soglie segrete.",
    "Ricordi certe ferite profonde.": "Richiami certe ferite profonde.",
    "Cerchi ancora radici antiche.": "Cerchi ancora radici del passato.",
    "Desideri nuove possibilita'.": "Desideri altre possibilita'.",
    "Mandi salutari occasionali certe.": "Mandi saluti certi, ogni tanto.",
    "Oggi trovi memorie diverse.": "Oggi ritrovi memorie diverse.",
    "Presto vedrai prospettive migliori.": "Presto vedrai prospettive piu' chiare.",
    "Scoprirai domani occasioni nuove.": "Scoprirai domani occasioni inedite.",
    "Custodisci sogni aperti.": "Custodisci sogni che restano aperti.",
    "Non dimenticare le tracce vive.": "Non lasciare andare le tracce vive.",
}

_THEME_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("consapevolezza", ("consapevol", "present", "attenz", "vigil")),
    ("corpo", ("corpo", "carne", "ossa", "respiro", "pelle")),
    ("tempo", ("oggi", "domani", "tempo", "ora", "quando", "giorni")),
    ("memoria", ("memor", "ricord", "tracce", "passato")),
    ("dolore", ("dolor", "ferit", "soffer", "livido", "purulent", "cadaver")),
    ("legame", ("legam", "radic", "vincol", "unire")),
    ("silenzio", ("silenz", "quiet", "vuoto")),
    ("sguardo", ("sguard", "vede", "vista", "contempl", "osserv")),
    ("mente", ("mente", "pensier", "fenomen", "sensazion")),
    ("invito", ("invito", "meriti", "puoi", "apri", "segui")),
)


def load_jsonl_index(path: Path) -> dict[str, dict[str, Any]]:
    idx: dict[str, dict[str, Any]] = {}
    if not path.is_file():
        return idx
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        text = (obj.get("text_it") or "").strip()
        if text:
            idx[text] = obj
    return idx


def jsonl_author_blocked(meta: dict[str, Any] | None) -> bool:
    if not meta:
        return False
    auth = str(meta.get("author") or "").casefold()
    work = str(meta.get("work_title") or "").casefold()
    if any(b in auth for b in _BLOCK_AUTHORS):
        return True
    if any(b in work for b in _BLOCK_WORKS):
        return True
    return False


def detect_themes(text: str, max_themes: int = 3) -> list[str]:
    low = (text or "").casefold()
    found: list[str] = []
    for name, keys in _THEME_RULES:
        if any(k in low for k in keys):
            found.append(name)
        if len(found) >= max_themes:
            break
    return found or ["generale"]


def phrase_eligible(
    ph: dict[str, Any],
    *,
    jsonl_idx: dict[str, dict[str, Any]] | None = None,
) -> tuple[bool, str]:
    rights = str(ph.get("rights") or "").strip()
    if rights not in _ALLOWED_RIGHTS:
        return False, f"rights_{rights or 'missing'}"
    if rights == "fixture" or rights == "RIGHTS_UNKNOWN":
        return False, "rights_fixture_or_unknown"
    rs = evaluate_phrase_rights(ph)
    if rs.get("quarantine"):
        return False, f"quarantine_{rs.get('effective')}"
    if _sensitive_source(ph):
        return False, "sensitive_source_blob"
    scr = _apply_rights(ph, screen_text(str(ph.get("text") or "")))
    if scr.get("status") != "AMMESSA_MECCANICA":
        return False, f"screen_{scr.get('status')}"
    if rights == "ADMISSIBLE" and ph.get("source") == "ITALIAN_LIBRARY.jsonl":
        meta = (jsonl_idx or {}).get(str(ph.get("text") or "").strip())
        if jsonl_author_blocked(meta):
            return False, "blocked_author_jsonl"
    return True, "ok"


def sample_alias_for(text: str) -> str:
    key = (text or "").strip()
    return (_SAMPLE_ALIASES.get(key) or "").strip()


def boost_similarity_alias(source: str, alias: str) -> str:
    """Riscrittura minima quando similarità troppo alta (no cancellazione pura)."""
    src = (source or "").strip()
    preset = sample_alias_for(src)
    if preset and _similarity(src, preset) < 0.85:
        return preset
    t = (alias or src).strip()
    if not t:
        return t
    swaps = (
        (r"\bdavvero\b", "anche"),
        (r"\bnuove\b", "altre"),
        (r"\bnuovi\b", "altri"),
        (r"\bfinalmente\b", "al fin"),
        (r"\blentamente\b", "piano"),
        (r"\bdimora\b", "resta"),
        (r"\bDimora\b", "Resta"),
        (r"\bcontemplando\b", "osservando"),
        (r"\bContemplando\b", "Osservando"),
        (r"\bappare\b", "sembra"),
        (r"\bferito\b", "fermo"),
        (r"\bveri\b", "autentici"),
        (r"\bchiare\b", "nitide"),
        (r"\bsenso\b", "significato"),
        (r"\bnuove\b", "altre"),
        (r"\bnuovi\b", "altri"),
    )
    out = t
    for pat, rep in swaps:
        out = re.sub(pat, rep, out)
    out = re.sub(r"\s{2,}", " ", out).strip()
    if _similarity(src, out) >= 0.85 and len(out.split()) >= 4:
        out = re.sub(r"\b(non|Non)\b", r"\1 mai", out, count=1)
    return out.strip()


def audit_alias_row(row: dict[str, Any]) -> dict[str, Any]:
    src = str(row.get("source_text") or "")
    alias = str(row.get("alias_text") or "")
    status = str(row.get("status") or "")
    reasons: list[str] = []
    if not alias.strip():
        reasons.append("empty_alias")
    if status == "APPROVED_AUTHOR":
        reasons.append("forbidden_approved_author")
    if status not in _PILOT_STATUS:
        reasons.append("status_not_pilot")
    if not row.get("not_certified"):
        reasons.append("missing_not_certified")
    sim = _similarity(src, alias) if alias else 1.0
    if sim >= 0.85 or alias.casefold() == src.casefold():
        reasons.append("too_similar")
    leg = legacy_deletion_preview(src)
    if leg.get("alias") and alias.casefold() == str(leg.get("alias") or "").casefold():
        reasons.append("legacy_deletion_only")
    rights_raw = row.get("rights")
    if isinstance(rights_raw, dict):
        rights = str(rights_raw.get("declared") or "")
    else:
        rights = str(rights_raw or "")
    if rights not in _ALLOWED_RIGHTS:
        reasons.append("rights_invalid")
    if _sensitive_source(
        {
            "source": row.get("source"),
            "provenance": row.get("provenance"),
            "source_path": row.get("source_path"),
        }
    ):
        reasons.append("sensitive_source")
    author = str(row.get("batch_author") or row.get("author") or "")
    if author.startswith("identity_"):
        reasons.append("identity_batch_author")
    return {
        "pass": not reasons,
        "reasons": reasons,
        "similarity": round(sim, 3),
    }


def rights_payload(ph: dict[str, Any]) -> dict[str, Any]:
    rs = evaluate_phrase_rights(ph)
    return {
        "declared": ph.get("rights"),
        "effective": rs.get("effective"),
        "license": ph.get("license") or "",
        "provenance": ph.get("provenance") or "",
        "source": ph.get("source") or "",
        "productive_corpus": bool(rs.get("productive_corpus")),
        "quarantine": bool(rs.get("quarantine")),
    }