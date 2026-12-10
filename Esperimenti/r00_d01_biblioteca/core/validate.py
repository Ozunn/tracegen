"""Validazione documentale: non autentica un testo isolato per somiglianza.

VERIFIED solo se la provenienza dell'unita e gia stata confermata dal chiamante.
Nessuna soglia minima di parole.
"""
from __future__ import annotations

import re
from typing import List, Tuple

# Marcatori di artefatti OCR/paratesti della review precedente (fixture negativa storica).
# Non sono una blacklist universale dell'italiano.
OCR_ARTIFACTS = [
    "to make the world's books",
    "we also ask that you",
    "informazioni su questo libro",
    "linee guide per l'utilizzo",
    "linee guida per l'utilizzo",
    "proprietà degli editori",
    "in questa seconda edizione abbiamo aggiunto",
    "digitized by",
    "please take a look",
]


def screen_artifact(text: str) -> Tuple[str, List[str]]:
    """Screening artefatti noti. Non assegna VERIFIED."""
    if text is None or not str(text).strip():
        return "REJECTED", ["empty"]
    raw = str(text).strip()
    if re.fullmatch(r"\d{1,4}", raw):
        return "REJECTED", ["page_number"]
    low = raw.casefold()
    for m in OCR_ARTIFACTS:
        if m in low:
            return "REJECTED", ["ocr_artifact"]
    return "CANDIDATE", ["not_known_artifact"]


def decide_quality(*, artifact_status: str, provenance_ok: bool, text: str) -> Tuple[str, List[str]]:
    if artifact_status == "REJECTED":
        return "REJECTED", ["artifact"]
    if not provenance_ok:
        # testo plausibile senza identita di fonte: non e autentico
        return "QUARANTINE", ["provenance_unverified"]
    if not (text or "").strip():
        return "REJECTED", ["empty_after_provenance"]
    return "VERIFIED", ["unit_identity_ok"]
