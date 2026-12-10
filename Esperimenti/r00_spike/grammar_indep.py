"""Accettore G1/G2 indipendente: regole tipate, non generatori."""
from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple


def index_lexicon(pages: Sequence[dict]) -> Dict[str, dict]:
    lex = {}
    for page in pages:
        for w in page["words"]:
            lex[w["surface"]] = dict(w)
    return lex


def check_pattern(pos_seq: Sequence[str], patterns: Sequence[Sequence[str]]) -> bool:
    return any(tuple(pos_seq) == tuple(p) for p in patterns)


def agreement_nvn(tokens: Sequence[dict]) -> bool:
    if len(tokens) != 3:
        return False
    n0, v, n1 = tokens
    if n0.get("pos") != "N" or v.get("pos") != "V" or n1.get("pos") != "N":
        return False
    return n0.get("num") == v.get("num")


def agreement_det_n_v_adv(tokens: Sequence[dict]) -> bool:
    if len(tokens) != 4:
        return False
    det, n, v, adv = tokens
    if [t.get("pos") for t in tokens] != ["DET", "N", "V", "ADV"]:
        return False
    if det.get("num") != n.get("num"):
        return False
    if det.get("gen") and n.get("gen") and det.get("gen") != n.get("gen"):
        return False
    return n.get("num") == v.get("num")


def semantic_nvn(tokens: Sequence[dict], allowed: Sequence[Sequence[str]]) -> bool:
    if len(tokens) != 3:
        return False
    triple = [tokens[0].get("sem"), tokens[1].get("frame"), tokens[2].get("sem")]
    return triple in [list(a) for a in allowed]


def semantic_detnvadv(tokens: Sequence[dict], allowed: Sequence[Sequence[str]]) -> bool:
    if len(tokens) != 4:
        return False
    pair = [tokens[1].get("sem"), tokens[2].get("frame")]
    return pair in [list(a) for a in allowed]


def accept_g1(
    words: Sequence[str],
    lex: Dict[str, dict],
    patterns: Sequence[Sequence[str]],
    agreement: str,
) -> Tuple[bool, str]:
    if any(w not in lex for w in words):
        return False, "unknown_token"
    tokens = [lex[w] for w in words]
    pos = [t["pos"] for t in tokens]
    if not check_pattern(pos, patterns):
        return False, "pattern"
    if agreement == "subject_verb_number" and not agreement_nvn(tokens):
        return False, "agreement"
    if agreement == "det_noun_gender_number_and_noun_verb_number":
        if not agreement_det_n_v_adv(tokens):
            return False, "agreement"
    return True, "ok"


def accept_g2(
    words: Sequence[str],
    lex: Dict[str, dict],
    semantic_ok: Sequence[Sequence[str]],
    mode: str,
) -> Tuple[bool, str]:
    tokens = [lex[w] for w in words]
    if mode == "nvn":
        ok = semantic_nvn(tokens, semantic_ok)
        return (ok, "ok" if ok else "semantic")
    if mode == "detnvadv":
        ok = semantic_detnvadv(tokens, semantic_ok)
        return (ok, "ok" if ok else "semantic")
    return False, "mode"


def local_pairwise_pos(pos_seq: Sequence[str], pairs: Sequence[Sequence[str]]) -> bool:
    allowed = {tuple(p) for p in pairs}
    return all(tuple(pos_seq[i : i + 2]) in allowed for i in range(len(pos_seq) - 1))


def number_chain_ok(tokens: Sequence[dict]) -> bool:
    nums = [t.get("num") for t in tokens if t.get("num")]
    if not nums:
        return True
    return all(x == nums[0] for x in nums)


def classify_path(
    words: Sequence[str],
    lex: Dict[str, dict],
    patterns: Sequence[Sequence[str]],
    agreement: str,
    semantic_ok: Optional[Sequence[Sequence[str]]] = None,
    semantic_mode: Optional[str] = None,
) -> Dict[str, str]:
    out = {"G0": "PASS" if len(words) >= 2 else "FAIL", "G1": "NOT_TESTED", "G2": "NOT_TESTED"}
    if out["G0"] == "FAIL":
        return out
    ok1, why1 = accept_g1(words, lex, patterns, agreement)
    out["G1"] = "PASS" if ok1 else f"FAIL:{why1}"
    if semantic_ok is not None and semantic_mode is not None and ok1:
        ok2, why2 = accept_g2(words, lex, semantic_ok, semantic_mode)
        out["G2"] = "PASS" if ok2 else f"FAIL:{why2}"
    elif semantic_ok is None:
        out["G2"] = "UNKNOWN"
    return out


def enumerate_valid(
    pages: Sequence[dict],
    banks: Sequence[Sequence[str]],
    paths,
    patterns,
    agreement: str,
    semantic_ok=None,
    semantic_mode=None,
) -> Dict[str, object]:
    lex = index_lexicon(pages)
    total = g1 = g2 = local_only = 0
    witnesses: List[dict] = []
    for ids, words, start, d in paths:
        total += 1
        pos = [lex[w]["pos"] for w in words]
        # local pairwise if adjacent POS in patterns as bigrams from first pattern
        if len(patterns) == 1:
            pat = patterns[0]
            pairs = [list(pat[i : i + 2]) for i in range(len(pat) - 1)]
            local = local_pairwise_pos(pos, pairs)
        else:
            local = True
        verdict = classify_path(words, lex, patterns, agreement, semantic_ok, semantic_mode)
        if verdict["G1"].startswith("PASS"):
            g1 += 1
        if verdict.get("G2") == "PASS":
            g2 += 1
        if local and not verdict["G1"].startswith("PASS"):
            local_only += 1
            if len(witnesses) < 8:
                witnesses.append(
                    {
                        "words": list(words),
                        "ids": list(ids),
                        "start": start,
                        "dir": d,
                        "verdict": verdict,
                    }
                )
    return {
        "paths_total": total,
        "g1_pass": g1,
        "g2_pass": g2,
        "local_ok_global_fail": local_only,
        "witnesses": witnesses,
    }
