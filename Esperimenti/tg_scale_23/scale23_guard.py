"""Guardia della copia di revisione. Non modifica il giudice del libro vivo."""
from __future__ import annotations

import re

from scale22_common import canon, good

_INTERNAL = re.compile(r"[.;!?](?=.)")
_ENCLITIC = re.compile(r"\w{5,}(?:la|lo|li|le|ne|ci|gli)$", re.IGNORECASE)
_CLITIC = {"gli", "ne"}
_TECH = {"utenti", "collaudo", "requisiti", "software", "algoritmo", "metodologia", "stakeholder", "benchmark"}


def label(hit: dict, proposal: str, sense: str, kind: str) -> str:
    """Tre esiti distinti. Nessuno di questi cambia le reggenze del giudice."""
    if not good(hit, sense, kind):
        return "FORMAL_FAIL"
    if proposal == "QUARANTENA_PROPOSTA":
        return "QUARANTINE_PROPOSED"
    return "EDITORIAL_REVIEW"


def hints(text: str, role: str) -> list[str]:
    """Indizi, non errori provati. La punteggiatura interna e' stampata: il renderer scrive il testo cosi' com'e'."""
    found = []
    raw = str(text).strip()
    if _INTERNAL.search(raw.rstrip(".;!?")):
        found.append("punteggiatura_interna")
    if any(_ENCLITIC.search(tok) or tok.casefold() in _CLITIC for tok in raw.replace("'", " ").split()):
        found.append("clitico_o_referente")
    if role in {"adjunct", "object"} and raw[:1].isupper() and not raw.endswith((".", "!", "?")):
        found.append("chiusura_tronco")
    tokens = {tok.casefold().strip(".,;:!?") for tok in raw.split()}
    if tokens & _TECH:
        found.append("registro_tecnico")
    return found


def surface(text: str) -> str:
    return canon(text)
