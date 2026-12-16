"""G1 U01 — grammatica finita chiusa (deterministica, senza whitelist frasi)."""
from __future__ import annotations

from dataclasses import dataclass

NOUNS = {
    "tempo": "M",
    "silenzio": "M",
    "dubbio": "M",
    "pensiero": "M",
    "cielo": "M",
    "mondo": "M",
    "sguardo": "M",
    "memoria": "F",
    "mente": "F",
    "quiete": "F",
    "paura": "F",
    "terra": "F",
    "strada": "F",
    "distanza": "F",
    "ferita": "F",
}
V1 = {"cambia", "nasce", "dura", "ascolta"}
V2 = {"cura", "lascia", "trova", "nasconde", "diventa", "ascolta", "cambia"}
ADJ = {
    "fragile": "MF",
    "grande": "MF",
    "nuovo": "M",
    "nuova": "F",
}
DET = {"il": "M", "lo": "M", "la": "F", "ogni": "X"}
PREP_ART = {"nel": "M"}
PREP = {"senza"}
NEG = {"non"}
COP = {"è"}


def needs_lo(noun: str) -> bool:
    if noun.startswith(("z", "gn", "ps", "pn", "x")):
        return True
    if noun.startswith("s") and len(noun) > 1 and noun[1] not in "aeiouàèéìòù":
        return True
    return False


def det_ok(det: str, noun: str) -> bool:
    g = NOUNS.get(noun)
    if g is None:
        return False
    if det == "ogni":
        return True
    if det == "la":
        return g == "F"
    if g != "M":
        return False
    if det == "lo":
        return needs_lo(noun)
    if det == "il":
        return not needs_lo(noun)
    return False


def adj_ok(noun: str, adj: str) -> bool:
    g = NOUNS.get(noun)
    ag = ADJ.get(adj)
    if g is None or ag is None:
        return False
    if ag == "MF":
        return True
    return ag == g


@dataclass
class Parse:
    ok: bool
    kind: str
    semantics: tuple
    reason: str = ""


def parse_tokens(toks: list[str]) -> Parse:
    t = [x.casefold() for x in toks]
    n = len(t)
    if n < 3:
        return Parse(False, "TOO_SHORT", (), "min_len_3")

    if n == 4 and t[0] in NEG and t[1] in DET and t[2] in NOUNS and t[3] in V1:
        if not det_ok(t[1], t[2]):
            return Parse(False, "DET", (), "article")
        return Parse(True, "NEG_V1", ("NOT", t[3].upper(), t[2].upper()))

    if n == 6 and t[0] in NEG and t[1] in DET and t[2] in NOUNS and t[3] in V2 and t[4] in DET and t[5] in NOUNS:
        if not det_ok(t[1], t[2]) or not det_ok(t[4], t[5]):
            return Parse(False, "DET", (), "article")
        return Parse(True, "NEG_V2", ("NOT", t[3].upper(), t[2].upper(), t[5].upper()))

    if n == 3 and t[0] in DET and t[1] in NOUNS and t[2] in V1:
        if not det_ok(t[0], t[1]):
            return Parse(False, "DET", (), "article")
        return Parse(True, "V1", (t[2].upper(), t[1].upper()))

    if n == 5 and t[0] in DET and t[1] in NOUNS and t[2] in V2 and t[3] in DET and t[4] in NOUNS:
        if not det_ok(t[0], t[1]) or not det_ok(t[3], t[4]):
            return Parse(False, "DET", (), "article")
        return Parse(True, "V2", (t[2].upper(), t[1].upper(), t[4].upper()))

    if n == 4 and t[0] in DET and t[1] in NOUNS and t[2] in COP and t[3] in ADJ:
        if not det_ok(t[0], t[1]):
            return Parse(False, "DET", (), "article")
        if not adj_ok(t[1], t[3]):
            return Parse(False, "AGR", (), "copula_adj_gender")
        return Parse(True, "COP", ("BE", t[1].upper(), t[3].upper()))

    if n == 5 and t[0] in DET and t[1] in NOUNS and t[2] in V1 and t[3] in PREP_ART and t[4] in NOUNS:
        if not det_ok(t[0], t[1]):
            return Parse(False, "DET", (), "article")
        if PREP_ART[t[3]] != NOUNS[t[4]]:
            return Parse(False, "PREP", (), "prep_art_gender")
        return Parse(True, "V1_PP", (t[2].upper(), t[1].upper(), "IN", t[4].upper()))

    if n == 5 and t[0] in DET and t[1] in NOUNS and t[2] in V2 and t[3] in PREP and t[4] in NOUNS:
        if not det_ok(t[0], t[1]):
            return Parse(False, "DET", (), "article")
        return Parse(True, "V2_PP", (t[2].upper(), t[1].upper(), "WITHOUT", t[4].upper()))

    known = set(DET) | set(NOUNS) | V1 | V2 | set(ADJ) | set(COP) | set(PREP_ART) | PREP | NEG
    if any(x not in known for x in t):
        return Parse(False, "OOD", (), "unknown_token")
    return Parse(False, "NO_PARSE", (), "pattern")


def verify_text(text: str) -> dict:
    raw = text.strip().rstrip(".")
    if not raw:
        return {"status": "REJECTED_IN_DOMAIN", "reason": "empty"}
    for ch in raw:
        if ch.isalnum() or ch in " '’àèéìòù":
            continue
        return {"status": "REJECTED_IN_DOMAIN", "reason": "input_not_fully_consumable"}
    toks = raw.replace("’", "'").split()
    p = parse_tokens(toks)
    if p.ok:
        return {
            "status": "VERIFIED_IN_DOMAIN",
            "kind": p.kind,
            "semantics": list(p.semantics),
            "tokens": toks,
        }
    if p.kind == "OOD":
        return {"status": "OUT_OF_DOMAIN", "reason": p.reason, "tokens": toks}
    return {"status": "REJECTED_IN_DOMAIN", "reason": p.reason or p.kind, "tokens": toks}


def enumerate_language() -> list[str]:
    out: list[str] = []
    for det in DET:
        for n in NOUNS:
            if not det_ok(det, n):
                continue
            for v in sorted(V1):
                out.append(f"{det} {n} {v}")
            for v in sorted(V2):
                for det2 in DET:
                    for n2 in NOUNS:
                        if det_ok(det2, n2):
                            out.append(f"{det} {n} {v} {det2} {n2}")
            for adj in ADJ:
                if adj_ok(n, adj):
                    out.append(f"{det} {n} è {adj}")
            for pa, pg in PREP_ART.items():
                for n2, g2 in NOUNS.items():
                    if pg == g2:
                        for v in sorted(V1):
                            out.append(f"{det} {n} {v} {pa} {n2}")
            for prep in PREP:
                for n2 in NOUNS:
                    for v in sorted(V2):
                        out.append(f"{det} {n} {v} {prep} {n2}")
    for det in DET:
        for n in NOUNS:
            if not det_ok(det, n):
                continue
            for v in sorted(V1):
                out.append(f"non {det} {n} {v}")
            for v in sorted(V2):
                for det2 in DET:
                    for n2 in NOUNS:
                        if det_ok(det2, n2):
                            out.append(f"non {det} {n} {v} {det2} {n2}")
    seen: set[str] = set()
    uniq: list[str] = []
    for s in out:
        if s not in seen:
            seen.add(s)
            uniq.append(s)
    return uniq


if __name__ == "__main__":
    print("n_L", len(enumerate_language()))
    for t in [
        "il cielo dura",
        "la memoria è nuova",
        "il tempo è nuova",
        "lo sguardo lascia il mondo",
        "la mente ascolta nel silenzio",
    ]:
        print(t, verify_text(t)["status"], verify_text(t).get("reason"))
