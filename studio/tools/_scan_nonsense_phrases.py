"""Scan one-shot: candidati frasi senza senso (diagnostica)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services.corpus_ocr import still_broken  # noqa: E402
from studio.services.project_store import load_project  # noqa: E402

_HARD = frozenset(
    {
        "short_non_autonomous",
        "tiny_tokens",
        "spaced_letters",
        "too_few_letters",
        "empty",
        "truncated_meta",
        "unclosed_bracket",
    }
)


def score(text: str) -> list[str]:
    t = (text or "").strip()
    reasons: list[str] = []
    if not t:
        return ["empty"]
    if len(t) < 12 and t.endswith((".", "…", "...")):
        reasons.append("short_non_autonomous")
    toks = re.findall(r"[\w'’àèéìòù]+", t, flags=re.I)
    if toks and len(toks) <= 3 and (sum(len(x) for x in toks) / len(toks)) <= 2.5:
        reasons.append("tiny_tokens")
    if re.fullmatch(r"(?:\S\s+){1,8}\S\.?$", t):
        reasons.append("spaced_letters")
    letters = sum(1 for c in t if c.isalpha())
    if letters and letters < 6 and len(t) <= 20:
        reasons.append("too_few_letters")
    if "testo interrotto" in t.casefold():
        reasons.append("truncated_meta")
    # Solo parentesi quadre NON chiuse (non [a] / [re] editoriali chiusi).
    if "[" in t and "]" not in t:
        reasons.append("unclosed_bracket")
    if still_broken(t) and len(t) < 48:
        reasons.append("ocr_short")
    return reasons


def is_purge(reasons: list[str]) -> bool:
    return bool(set(reasons) & _HARD)


def main() -> int:
    phrases = load_project().get("phrases") or []
    hits = []
    for p in phrases:
        if not isinstance(p, dict):
            continue
        text = str(p.get("text") or "")
        rs = score(text)
        if rs:
            hits.append((p.get("id"), text, rs, is_purge(rs)))
    print("n_phrases", len(phrases))
    print("flagged", len(hits))
    print("purge", sum(1 for *_, p in hits if p))
    for pid, text, rs, purge in hits:
        tag = "PURGE" if purge else "KEEP_FIX"
        print(f"{tag}\t{pid}\t{rs}\t{text[:100]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
