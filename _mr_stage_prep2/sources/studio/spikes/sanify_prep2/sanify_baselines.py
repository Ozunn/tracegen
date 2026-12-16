"""Baseline B0–B3 per spike sanificazione PREP.2 (isolato)."""
from __future__ import annotations

import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
VENDOR = Path(__file__).resolve().parent / "vendor"
sys.path.insert(0, str(VENDOR))

from studio.services.corpus_ocr import clean_ocr  # noqa: E402

_DIGIT_MAP = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "8": "b"})
_META = re.compile(
    r"\s*\[(?:p\.\s*\d+[^\]]*|nota del curatore[^\]]*|ndr[^\]]*|"
    r"capitolo[^\]]*|pagina[^\]]*)\]\s*",
    re.I,
)
_TRUNC = re.compile(r"\s*[…\.]*\s*\[testo interrotto\]\s*$", re.I)
_SPLIT_GAP = re.compile(r"\b([A-Za-zÀ-ÖØ-öø-ÿ]{2,})\s+([a-zà-öø-ÿ]{2,})\b")
_ONE_DIGIT_TOKEN = re.compile(r"\b([A-Za-zÀ-ÖØ-öø-ÿ]*)\d([A-Za-zÀ-ÖØ-öø-ÿ]*)\b")
_LETTER_FILL = "abcdefghijklmnopqrstuvwxyzàèéìòù"


def norm(s: str) -> str:
    t = unicodedata.normalize("NFC", s or "")
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"\s+", " ", t).strip()


def cer(ref: str, hyp: str) -> float:
    r, h = list(ref), list(hyp)
    if not r and not h:
        return 0.0
    if not r:
        return 1.0
    n, m = len(r), len(h)
    dp = list(range(m + 1))
    for i in range(1, n + 1):
        prev, dp[0] = dp[0], i
        for j in range(1, m + 1):
            cur = dp[j]
            cost = 0 if r[i - 1] == h[j - 1] else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = cur
    return dp[m] / max(1, n)


def wer(ref: str, hyp: str) -> float:
    r, h = norm(ref).split(), norm(hyp).split()
    if not r and not h:
        return 0.0
    if not r:
        return 1.0
    n, m = len(r), len(h)
    dp = list(range(m + 1))
    for i in range(1, n + 1):
        prev, dp[0] = dp[0], i
        for j in range(1, m + 1):
            cur = dp[j]
            cost = 0 if r[i - 1] == h[j - 1] else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = cur
    return dp[m] / max(1, n)


def try_import(name: str):
    try:
        return __import__(name), True, None
    except Exception as exc:  # noqa: BLE001
        return None, False, str(exc)


def ftfy_fix(raw: str) -> str:
    import ftfy

    return ftfy.fix_text(raw or "")


def join_split_words(text: str, forms: set[str]) -> tuple[str, int]:
    if not forms:
        return text, 0

    def repl(m: re.Match) -> str:
        a, b = m.group(1), m.group(2)
        joined = (a + b).lower()
        if joined not in forms:
            return m.group(0)
        if a.lower() in forms and b.lower() in forms:
            return m.group(0)
        return a + b

    out, n = text, 0
    for _ in range(8):
        nxt = _SPLIT_GAP.sub(repl, out)
        if nxt == out:
            break
        n += 1
        out = nxt
    return out, n


def repair_single_digit_tokens(text: str, forms: set[str]) -> tuple[str, int, int]:
    if not forms:
        return text, 0, 0
    edits = 0
    ambiguous = 0

    def repl(m: re.Match) -> str:
        nonlocal edits, ambiguous
        left, right = m.group(1), m.group(2)
        uniq, seen = [], set()
        for ch in _LETTER_FILL:
            cand = left + ch + right
            k = cand.lower()
            if k in forms and k not in seen:
                seen.add(k)
                uniq.append(cand)
        if len(uniq) == 1:
            edits += 1
            return uniq[0]
        if len(uniq) > 1:
            ambiguous += 1
        return m.group(0)

    return _ONE_DIGIT_TOKEN.sub(repl, text), edits, ambiguous


def morph_buckets(forms: set[str]) -> dict[tuple[str, int], list[str]]:
    buckets: dict[tuple[str, int], list[str]] = defaultdict(list)
    for f in forms:
        if f and len(f) >= 4:
            buckets[(f[0], len(f))].append(f)
    return buckets


def b0_corpus_ocr(raw: str) -> dict:
    r = clean_ocr(raw)
    return {
        "text": r["text"],
        "action": "PROPOSE_REPAIR" if r["ocr_suspect"] or r["changed"] else "KEEP",
        "pipeline": "B0_corpus_ocr",
        "changed": bool(r["changed"]),
        "suspect": bool(r["ocr_suspect"]),
    }


def b1_ftfy(raw: str) -> dict:
    fixed = ftfy_fix(raw)
    base = b0_corpus_ocr(fixed)
    base["pipeline"] = "B1_ftfy_plus_corpus_ocr"
    base["changed"] = base["changed"] or (norm(fixed) != norm(raw))
    return base


def b2_rules(raw: str, forms: set[str]) -> dict:
    t2 = _META.sub(" ", ftfy_fix(raw))
    t2 = _TRUNC.sub("", t2)
    digit_fixed, d_edits, d_amb = repair_single_digit_tokens(t2, forms)
    digit_fixed = re.sub(
        r"(?<=\w)\d(?=\w)",
        lambda m: m.group(0).translate(_DIGIT_MAP),
        digit_fixed,
    )
    joined, jn = join_split_words(digit_fixed, forms)
    base = clean_ocr(joined)
    text = norm(base["text"])
    abstain = bool(_TRUNC.search(raw or "")) or "[testo interrotto]" in (raw or "").lower()
    action = "KEEP"
    if abstain:
        action = "NEEDS_CONTEXT"
    elif base["ocr_suspect"] or jn or d_edits or d_amb or text != norm(raw):
        action = "PROPOSE_REPAIR"
    return {
        "text": text if action != "NEEDS_CONTEXT" else norm(raw),
        "action": action,
        "pipeline": "B2_rules_morph_join",
        "changed": text != norm(raw) and action != "NEEDS_CONTEXT",
        "suspect": bool(base["ocr_suspect"]),
        "joins": jn,
        "digit_edits": d_edits,
        "digit_ambiguous": d_amb,
    }


def b3_rapidfuzz_morph(
    raw: str, forms: set[str], buckets: dict[tuple[str, int], list[str]] | None = None
) -> dict:
    base = b2_rules(raw, forms)
    mod, ok, err = try_import("rapidfuzz")
    if not ok or not forms:
        base["pipeline"] = "B3_skipped_rapidfuzz"
        base["note"] = err or "no_forms"
        return base
    from rapidfuzz import fuzz, process

    buckets = buckets or morph_buckets(forms)
    out, edits = [], 0
    for tok in base["text"].split():
        low = re.sub(r"[^\wÀ-ÖØ-öø-ÿ']", "", tok.lower())
        if not low or low in forms or not re.search(r"[A-Za-zÀ-ÖØ-öø-ÿ]", tok):
            out.append(tok)
            continue
        if len(low) < 4 or len(low) > 24:
            out.append(tok)
            continue
        cands: list[str] = []
        for ln in (len(low) - 1, len(low), len(low) + 1):
            if ln >= 4:
                cands.extend(buckets.get((low[0], ln), []))
        if not cands:
            out.append(tok)
            continue
        if len(cands) > 4000:
            cands = cands[:4000]
        hit = process.extractOne(low, cands, scorer=fuzz.ratio, score_cutoff=94)
        if hit and hit[1] >= 94 and hit[0] != low:
            edits += 1
            cand = hit[0]
            if tok[:1].isupper():
                cand = cand[:1].upper() + cand[1:]
            out.append(cand)
        else:
            out.append(tok)
    text = norm(" ".join(out))
    action = base["action"]
    if edits and action != "NEEDS_CONTEXT":
        action = "PROPOSE_REPAIR"
    return {
        "text": text if action != "NEEDS_CONTEXT" else base["text"],
        "action": action,
        "pipeline": "B3_rapidfuzz_morph",
        "changed": text != norm(raw) and action != "NEEDS_CONTEXT",
        "suspect": base.get("suspect", False),
        "edits": edits,
    }


def b4_pysbd_units(raw: str) -> dict:
    _mod, ok, err = try_import("pysbd")
    if not ok:
        return {"ok": False, "error": err, "n_units": 0}
    import pysbd

    units = pysbd.Segmenter(language="it", clean=False).segment(raw or "")
    return {"ok": True, "n_units": len(units), "units": units[:8]}
