"""Domini ammessi delle feature K0.4 — uguaglianza non basta."""
from __future__ import annotations

NUMBER = {"Sg", "Pl"}
PERSON = {1, 2, 3}
GENDER = {"M", "F", "N"}
MOOD = {"IND", "IMP", "CONJ", "COND", "INF"}
CATEGORY = {"INDEF", "V1", "V2", "ADV", "N", "DET", "A", "NEG", "COP", "PREP", "X"}
COMBINATORY = {"NP", "N", "S\\NP", "(S\\NP)/NP", "S\\S", "S/S", "NP/N", "N\\N", "(S\\NP)/A", None}
STATUS = {"TESTED_IN_DOMAIN", "DERIVED_CANDIDATE", "UNKNOWN", "REJECTED"}
ORDER_CAP = {"SV", "VS"}
SCOPE = {"clausal", "NP", "VP"}
ADV_TYPE = {"TEMPORAL", "LOCATIVE", "MANNER"}

VALID, INVALID, UNKNOWN, NOT_APPLICABLE = "VALID", "INVALID", "UNKNOWN", "NOT_APPLICABLE"


def classify_value(kind: str, value) -> str:
    if value == "UNKNOWN":
        return UNKNOWN
    if value is None or value == "ABSENT":
        return NOT_APPLICABLE
    if kind == "NUMBER":
        s = str(value)
        if s.upper() in {"SG", "SING", "SINGULAR"}:
            value = "Sg"
        elif s.upper() in {"PL", "PLUR", "PLURAL"}:
            value = "Pl"
        return VALID if value in NUMBER else INVALID
    if kind == "PERSON":
        try:
            v = int(value)
        except (TypeError, ValueError):
            return INVALID
        return VALID if v in PERSON else INVALID
    if kind == "GENDER":
        return VALID if value in GENDER else INVALID
    if kind == "MOOD":
        return VALID if value in MOOD else INVALID
    if kind == "SCOPE":
        return VALID if value in SCOPE else INVALID
    if kind == "ORDER_CAP":
        return VALID if value in ORDER_CAP else INVALID
    if kind == "ADV_TYPE":
        return VALID if value in ADV_TYPE else INVALID
    if kind == "STATUS":
        return VALID if value in STATUS else INVALID
    return VALID


def normalize_number(value):
    if value is None:
        return None
    s = str(value)
    if s.upper() in {"SG", "SING", "SINGULAR"}:
        return "Sg"
    if s.upper() in {"PL", "PLUR", "PLURAL"}:
        return "Pl"
    return value


def normalize_person(value):
    if value is None:
        return None
    return int(value)


def agreement(subj_feats: dict, verb_feats: dict) -> tuple[str, str]:
    """Ritorna (status, reason) con status in VALID/INVALID/UNKNOWN/NOT_APPLICABLE."""
    sn_raw = subj_feats.get("num", "ABSENT")
    vn_raw = verb_feats.get("num", "ABSENT")
    sp_raw = subj_feats.get("pers", "ABSENT")
    vp_raw = verb_feats.get("pers", "ABSENT")
    for kind, a, b in (("NUMBER", sn_raw, vn_raw), ("PERSON", sp_raw, vp_raw)):
        ca, cb = classify_value(kind, a), classify_value(kind, b)
        if UNKNOWN in {ca, cb}:
            return UNKNOWN, f"{kind.lower()}_unknown"
        if NOT_APPLICABLE in {ca, cb}:
            return NOT_APPLICABLE, f"{kind.lower()}_absent"
        if INVALID in {ca, cb}:
            return INVALID, f"{kind.lower()}_out_of_domain"
    sn, vn = normalize_number(sn_raw), normalize_number(vn_raw)
    sp, vp = normalize_person(sp_raw), normalize_person(vp_raw)
    if sn != vn:
        return INVALID, "number_mismatch"
    if sp != vp:
        return INVALID, "person_mismatch"
    return VALID, "ok"
