"""Nuovo G1: analisi della sequenza completa (non solo presenza S-V)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

from morph_it import analyze, load_index


@dataclass
class G1Result:
    verdict: str  # PASS|FAIL|UNKNOWN
    analyses: list
    structure: Optional[str]
    reason: Optional[str]
    grammar_version: str = "g1_seq_v2"
    coverage_gap: Optional[str] = None
    interpretations: Optional[list] = None


DET_ALL = {
    "il", "lo", "la", "i", "gli", "le", "un", "una", "ogni", "alcun", "alcuna",
}


def _pos_set(entries: List[dict]) -> set:
    return {e.get("pos") for e in entries if e.get("pos")}


def _has_finite_3s(entries: List[dict]) -> bool:
    return any(e.get("pos") == "VER" and e.get("finite_3s") for e in entries)


def _ok_verb_slot(entries: List[dict]) -> bool:
    """Accetta ind.pres 1p/3p; rifiuta forme solo 2p (es. ferite come verbo)."""
    fins = [e for e in entries if e.get("pos") == "VER" and e.get("finite_ind_pres")]
    if not fins:
        return False
    for e in fins:
        raw = e.get("raw") or ""
        if "+1+" in raw or "+3+" in raw:
            return True
    return False


def _agree_det_noun(det_w: str, det_ents: List[dict], noun_ents: List[dict]) -> bool:
    nouns = [e for e in noun_ents if e.get("pos") == "NOUN"]
    if not nouns:
        return False
    dg = dn = None
    for e in det_ents:
        if e.get("pos") == "DET":
            dg = dg or e.get("gender")
            dn = dn or e.get("number")
    if det_w in {"il", "lo", "un"}:
        dg, dn = "m", "s"
    elif det_w in {"la", "una"}:
        dg, dn = "f", "s"
    elif det_w in {"i", "gli"}:
        dg, dn = "m", "p"
    elif det_w == "le":
        dg, dn = "f", "p"
    elif det_w == "ogni":
        dn, dg = "s", None
    for n in nouns:
        ng, nn = n.get("gender"), n.get("number")
        if dn and nn and dn != nn:
            continue
        if dg and ng and dg != ng:
            continue
        return True
    return False


def g1_check(words: Sequence[str], idx: Dict[str, List[dict]]) -> G1Result:
    """Grammatica controllata ristretta su sequenza intera.

    Dominio: DET? NOUN VER (NOUN|PRO|ADV)?, ADV VER (NOUN|PRO), PRO VER VER.
    PASS/FAIL/UNKNOWN; nessuna parola ignorata.
    """
    if not words:
        return G1Result("FAIL", [], None, "empty")
    analyses = []
    unknown = []
    pos_opts: List[set] = []
    for w in words:
        ents = analyze(w, idx)
        analyses.append({"word": w, "entries": ents[:8]})
        if not ents:
            unknown.append(w)
            pos_opts.append(set())
        else:
            pos_opts.append(_pos_set(ents))
    if unknown:
        return G1Result(
            "UNKNOWN",
            analyses,
            None,
            "unanalyzed_tokens",
            coverage_gap=",".join(unknown),
        )

    seq = [w.casefold() for w in words]

    if len(seq) >= 2 and seq[0] in {"il", "lo", "la", "i", "gli", "le"} and seq[1] == "ogni":
        return G1Result("FAIL", analyses, "DET+DET", "incompatible_determiners")
    for i in range(len(seq) - 1):
        if seq[i] in DET_ALL and seq[i + 1] in DET_ALL:
            return G1Result("FAIL", analyses, "DET+DET", "incompatible_determiners")
    if seq[-1] in DET_ALL:
        return G1Result("FAIL", analyses, None, "trailing_determiner")

    proverb = (
        len(seq) == 3
        and "PRO" in pos_opts[0]
        and "VER" in pos_opts[1]
        and "VER" in pos_opts[2]
    )
    if not proverb:
        for i in range(len(analyses) - 1):
            if _has_finite_3s(analyses[i]["entries"]) and _has_finite_3s(
                analyses[i + 1]["entries"]
            ):
                return G1Result("FAIL", analyses, "VER+VER", "adjacent_finite_3s_verbs")

    if seq[0] in DET_ALL and len(seq) >= 2 and "NOUN" in pos_opts[1]:
        if not _agree_det_noun(seq[0], analyses[0]["entries"], analyses[1]["entries"]):
            return G1Result("FAIL", analyses, "DET-NOUN", "det_noun_agreement")

    patterns = [
        ["DET", "NOUN", "VER", "NOUN"],
        ["DET", "NOUN", "VER", "PRO"],
        ["DET", "NOUN", "VER", "ADV"],
        ["DET", "NOUN", "VER"],
        ["NOUN", "VER", "NOUN"],
        ["NOUN", "VER", "ADV"],
        ["ADV", "VER", "NOUN"],
        ["ADV", "VER", "PRO"],
        ["ADV", "VER", "ADV"],
        ["PRO", "VER", "NOUN"],
        ["PRO", "VER", "ADV"],
        ["PRO", "VER", "PRO"],
        ["PRO", "VER", "VER"],
    ]

    def match_pattern(pat: List[str]) -> bool:
        if len(words) != len(pat):
            return False
        for i, (opts, need) in enumerate(zip(pos_opts, pat)):
            if need not in opts:
                return False
            if need == "VER" and not _ok_verb_slot(analyses[i]["entries"]):
                return False
        if pat[0] == "DET" and pat[1] == "NOUN":
            if not _agree_det_noun(seq[0], analyses[0]["entries"], analyses[1]["entries"]):
                return False
        return True

    matched = [p for p in patterns if match_pattern(p)]
    matched = [
        p
        for p in matched
        if not (
            p == ["NOUN", "VER", "NOUN"] and _has_finite_3s(analyses[0]["entries"])
        )
    ]
    if matched:
        return G1Result(
            "PASS",
            analyses,
            "/".join(matched[0]),
            None,
            interpretations=["/".join(p) for p in matched],
        )
    if len(words) < 3:
        return G1Result("FAIL", analyses, None, "incomplete_clause")
    return G1Result("FAIL", analyses, None, "no_licensed_pattern")


def g1_to_dict(r: G1Result) -> dict:
    return {
        "verdict": r.verdict,
        "structure": r.structure,
        "reason": r.reason,
        "grammar_version": r.grammar_version,
        "coverage_gap": r.coverage_gap,
        "interpretations": r.interpretations,
        "n_analyses": len(r.analyses),
        "words": [a["word"] for a in r.analyses],
    }


def main() -> None:
    import json
    from pathlib import Path

    idx = load_index(limit_forms=None)
    cases = [
        "il ogni tempo cura",
        "il tempo cura insegna",
        "il tempo cura ferite",
        "talvolta perdiamo tutto",
        "le tempo cura ferite",
        "il silenzio insegna verita",
    ]
    out = [g1_to_dict(g1_check(c.split(), idx)) for c in cases]
    path = Path(__file__).resolve().parent / "results" / "g1_smoke.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
