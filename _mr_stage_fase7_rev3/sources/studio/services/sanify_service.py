"""Sanificazione pre-Libreria (Fase 7): propone, non inventa; conserva RAW."""
from __future__ import annotations

import hashlib
import re
import sqlite3
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

from studio.services.corpus_ocr import clean_ocr

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_MORPH_DEFAULT = _LAB / "p3c" / "data" / "morphit_048.sqlite"


def _morph_path() -> Path:
    import os

    env = (os.environ.get("TRACEGEN_SANIFY_MORPH") or "").strip()
    if env:
        return Path(env)
    return _MORPH_DEFAULT


_MORPH = _morph_path()

_META = re.compile(
    r"\s*\[(?:p\.\s*\d+[^\]]*|nota del curatore[^\]]*|ndr[^\]]*|"
    r"capitolo[^\]]*|pagina[^\]]*)\]\s*",
    re.I,
)
_TRUNC_MARK = re.compile(r"\s*[…\.]*\s*\[testo interrotto\]\s*$", re.I)
_ELLIPSIS_END = re.compile(r"[….]{2,}\s*$")
_HYPHEN_EOL = re.compile(r"([A-Za-zÀ-ÖØ-öø-ÿ]{2,})-\s+([a-zà-öø-ÿ]{2,})")
_ONE_DIGIT_IN_WORD = re.compile(
    r"\b([A-Za-zÀ-ÖØ-öø-ÿ]{2,})\d([A-Za-zÀ-ÖØ-öø-ÿ]{2,})\b"
)
_PURE_DIGITS = re.compile(r"^\d+$")
_YEARISH = re.compile(r"^(?:1[0-9]{3}|20[0-9]{2}|21[0-9]{2})$")
_LETTER_FILL = "abcdefghijklmnopqrstuvwxyzàèéìòù"
# chiusi: non unire come primo pezzo verso il seguente
_CLOSED = frozenset(
    "il lo la i gli le un uno una del dello della dei degli delle "
    "di a da in con su per tra fra e o ma se che chi cui non mi ti "
    "ci vi si ne al allo alla ai agli alle".split()
)


def _nfc(s: str) -> str:
    t = unicodedata.normalize("NFC", s or "")
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u00ad", "")
    return t


def _space_norm(s: str) -> str:
    return re.sub(r"[ \t\u00a0\u202f]+", " ", _nfc(s).replace("\r\n", "\n")).strip()


# Punteggiatura che porta significato: non va persa in sanify.
_MEANING_PUNCT = frozenset(".,;:!?…«»\"'()—–-¿¡")


def _punct_marks(s: str) -> list[str]:
    return [c for c in (s or "") if c in _MEANING_PUNCT]


def _punct_preserved(raw: str, proposed: str) -> bool:
    """True se i segni di significato di raw restano (conteggio per tipo)."""
    from collections import Counter

    a = Counter(_punct_marks(raw))
    b = Counter(_punct_marks(proposed))
    for mark, n in a.items():
        if b.get(mark, 0) < n:
            return False
    return True


@lru_cache(maxsize=1)
def morph_forms() -> frozenset[str]:
    path = _morph_path()
    if not path.is_file():
        return frozenset()
    con = sqlite3.connect(str(path))
    try:
        rows = con.execute("SELECT form FROM morph").fetchall()
    finally:
        con.close()
    return frozenset(str(r[0]).lower() for r in rows if r and r[0])


def _ftfy(raw: str) -> tuple[str, bool]:
    try:
        import ftfy

        fixed = ftfy.fix_text(raw or "")
        return fixed, fixed != (raw or "")
    except Exception:  # noqa: BLE001
        return raw or "", False


def _strip_edge_punct(tok: str) -> tuple[str, str, str]:
    m = re.match(r"^(\W*)(.*?)(\W*)$", tok, re.UNICODE)
    if not m:
        return "", tok, ""
    return m.group(1), m.group(2), m.group(3)


def _join_splits(text: str, forms: frozenset[str]) -> tuple[str, list[dict[str, str]]]:
    """Join a token-list (non regex consume) per non bloccare 'Le do nne'."""
    edits: list[dict[str, str]] = []

    def try_join_core(a: str, b: str) -> str | None:
        if not a or not b:
            return None
        if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ]+$", a):
            return None
        if not re.match(r"^[a-zà-öø-ÿ]+$", b):
            # consenti B con maiuscola solo se intera minuscola attesa OCR
            if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ]+$", b):
                return None
        joined = a + b
        jl = joined.lower()
        if jl not in forms:
            return None
        al, bl = a.lower(), b.lower()
        if al in _CLOSED:
            return None
        if al in forms and bl in forms:
            return None
        if al not in forms or bl not in forms:
            return joined
        return None

    # hyphen-eol prima
    def repl_hyphen(m: re.Match) -> str:
        a, b = m.group(1), m.group(2)
        got = try_join_core(a, b)
        if got is None:
            return m.group(0)
        edits.append({"kind": "hyphen_join", "from": m.group(0), "to": got})
        return got

    out = _HYPHEN_EOL.sub(repl_hyphen, text)
    toks = out.split(" ")
    for _ in range(8):
        nxt: list[str] = []
        i = 0
        changed = False
        while i < len(toks):
            if i + 1 < len(toks):
                p0, c0, s0 = _strip_edge_punct(toks[i])
                p1, c1, s1 = _strip_edge_punct(toks[i + 1])
                got = try_join_core(c0, c1.lower() if c1[:1].isupper() and c0.islower() else c1)
                # seconda forma: prova c1 cosi' com'e'
                if got is None:
                    got = try_join_core(c0, c1)
                if got is not None:
                    edits.append(
                        {
                            "kind": "split_join",
                            "from": f"{toks[i]} {toks[i + 1]}",
                            "to": p0 + got + s1,
                        }
                    )
                    nxt.append(p0 + got + s1)
                    i += 2
                    changed = True
                    continue
            nxt.append(toks[i])
            i += 1
        toks = nxt
        if not changed:
            break
    return " ".join(toks), edits


def _digit_word_repair(text: str, forms: frozenset[str]) -> tuple[str, list[dict[str, Any]]]:
    """Una sola cifra *tra lettere* (pe7sona). Mai toccare 2026 / token solo-cifre."""
    edits: list[dict[str, Any]] = []

    def repl(m: re.Match) -> str:
        left, right = m.group(1), m.group(2)
        raw = m.group(0)
        # rifiuta se l'intero token e' quasi numerico
        if sum(ch.isdigit() for ch in raw) != 1:
            return raw
        uniq: list[str] = []
        seen: set[str] = set()
        for ch in _LETTER_FILL:
            cand = left + ch + right
            k = cand.lower()
            if k in forms and k not in seen:
                seen.add(k)
                uniq.append(cand)
        if len(uniq) == 1:
            edits.append(
                {
                    "kind": "digit_in_word",
                    "from": raw,
                    "to": uniq[0],
                    "confidence": "propose",
                }
            )
            return uniq[0]
        if len(uniq) > 1:
            edits.append(
                {
                    "kind": "digit_ambiguous",
                    "from": raw,
                    "alternatives": uniq[:8],
                    "confidence": "unknown",
                }
            )
        return raw

    return _ONE_DIGIT_IN_WORD.sub(repl, text), edits


def _protect_numeric_tokens(text: str) -> str:
    """No-op documentato: i token pure-digit / year non passano da mappe OCR lettere."""
    return text


def propose_sanify(raw: str, *, unit_id: str = "") -> dict[str, Any]:
    """Analizza un'unita': conserva raw, propone azione e testo candidato."""
    original = raw or ""
    forms = morph_forms()
    reasons: list[str] = []
    edits: list[dict[str, Any]] = []

    if not original.strip():
        return {
            "ok": True,
            "unit_id": unit_id,
            "raw": original,
            "raw_sha256": hashlib.sha256(original.encode("utf-8")).hexdigest(),
            "proposed_text": original,
            "action": "REJECT",
            "confidence": "high",
            "reasons": ["empty"],
            "edits": [],
            "auto_safe_text": original,
        }

    t0, ftfy_changed = _ftfy(original)
    if ftfy_changed:
        edits.append({"kind": "ftfy_encoding", "confidence": "auto_safe"})
        reasons.append("encoding_fix")

    # NEEDS_CONTEXT: tronco esplicito o ellissi finale senza chiusura
    needs = bool(_TRUNC_MARK.search(original))
    if needs:
        reasons.append("truncated_mark")
    frag = bool(_ELLIPSIS_END.search(original.strip())) and len(original.strip()) < 80
    if frag and not needs:
        needs = True
        reasons.append("ellipsis_fragment")

    t1 = _META.sub(" ", t0)
    meta_stripped = t1 != t0
    if meta_stripped:
        edits.append({"kind": "strip_editorial_meta", "confidence": "propose"})
        reasons.append("editorial_meta")

    t1 = _TRUNC_MARK.sub("", t1)
    t1 = _protect_numeric_tokens(t1)
    t2, digit_edits = _digit_word_repair(t1, forms)
    edits.extend(digit_edits)
    if any(e.get("kind") == "digit_ambiguous" for e in digit_edits):
        reasons.append("digit_ambiguous")
    elif digit_edits:
        reasons.append("digit_in_word")

    t3, join_edits = _join_splits(t2, forms)
    edits.extend(join_edits)
    if join_edits:
        reasons.append("split_join")

    ocr = clean_ocr(t3)
    proposed = _space_norm(ocr["text"])
    if ocr.get("changed"):
        edits.append({"kind": "corpus_ocr_rules", "confidence": "propose"})
        reasons.append("ocr_rules")
    if ocr.get("ocr_suspect"):
        reasons.append("ocr_suspect_residual")

    # Protezione punteggiatura/significato: se si perde, non accettare la proposta.
    if not _punct_preserved(original, proposed):
        edits.append({"kind": "punct_guard_reject", "confidence": "high"})
        reasons.append("punctuation_meaning_guard")
        proposed = _space_norm(original)

    # AUTO_SAFE: solo encoding NFC/ftfy senza altri edit strutturali
    structural = [
        e
        for e in edits
        if e.get("kind")
        not in ("ftfy_encoding", "punct_guard_reject")
    ]
    auto_text = _space_norm(_ftfy(original)[0])
    auto_text = unicodedata.normalize("NFC", auto_text)
    if not _punct_preserved(original, auto_text):
        auto_text = _space_norm(original)

    if needs:
        action = "NEEDS_CONTEXT"
        confidence = "high"
        proposed = _space_norm(original)  # non "pulire" il tronco come se fosse completo
    elif "punctuation_meaning_guard" in reasons and not structural:
        action = "KEEP"
        confidence = "high"
        proposed = _space_norm(original)
    elif not structural and proposed == _space_norm(original):
        action = "KEEP"
        confidence = "high"
        proposed = _space_norm(original)
    elif not structural and ftfy_changed:
        action = "AUTO_SAFE"
        confidence = "high"
        proposed = auto_text
    elif any(e.get("kind") == "digit_ambiguous" for e in edits):
        action = "UNKNOWN"
        confidence = "low"
    elif structural:
        action = "PROPOSE_REPAIR"
        confidence = "medium"
    else:
        action = "KEEP"
        confidence = "high"

    return {
        "ok": True,
        "unit_id": unit_id,
        "raw": original,
        "raw_sha256": hashlib.sha256(original.encode("utf-8")).hexdigest(),
        "proposed_text": proposed,
        "auto_safe_text": auto_text,
        "action": action,
        "confidence": confidence,
        "reasons": reasons,
        "edits": edits,
        "mechanical_layer": "ocr_screen_encoding",
        "pertinence_hints": [
            x
            for x in reasons
            if x in ("truncated_mark", "ellipsis_fragment", "editorial_meta")
        ],
        "pipeline": "sanify_service_v1",
    }


def propose_batch(texts: list[str]) -> dict[str, Any]:
    rows = [propose_sanify(t, unit_id=f"u{i}") for i, t in enumerate(texts)]
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["action"]] = counts.get(r["action"], 0) + 1
    return {"ok": True, "n": len(rows), "by_action": counts, "rows": rows}
