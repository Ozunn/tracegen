"""Numeri dei tre modelli e report delle frasi nascoste. Non modifica il patrimonio."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from studio.services import closure_models as CM
from studio.services import pack_console as PK
from studio.services import phrase_blacklist as PBL
from studio.services.closed_corpus_parse import text_tokens
from studio.services.library_phrase_view import phrase_hide_parts
from studio.services.project_store import load_project

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Esperimenti" / "p001_corpus_chiuso" / "closure"
_NAME = {
    "square": "quadrato",
    "triangle": "triangolo",
    "rhombus": "rombo",
    "circle": "cerchio",
    "rectangle": "rettangolo",
}


def _path_name(sig: list[str]) -> str:
    return " → ".join(_NAME.get(s, s) for s in sig)


def _plain(full: dict[str, Any], four: dict[str, Any], page: dict[str, Any]) -> str:
    lines = [
        "Confronto sperimentale. Non cambia le regole del libro e non certifica.",
        "",
        full["rectangle_note"],
        "",
        "Modello A — simboli attuali, scelta libera.",
        "Il lettore mescola qualsiasi parola che sta sotto lo stesso simbolo.",
    ]
    for sig in full["signatures"]:
        lines.append(
            f"  {_path_name(sig['signature'])}: {sig['model_a_intruders']} frasi possibili che non sono nel corpus."
        )
    lines += [
        "",
        "Modello B — il percorso completo dei simboli e' visibile.",
        "Si mescolano solo le parole di quel percorso. Restano frasi estranee.",
    ]
    for sig in full["signatures"]:
        lines.append(
            f"  {_path_name(sig['signature'])}: {sig['model_b_intruders']} estranee su {sig['sentences']} frasi vere."
        )
    lines += [
        "",
        "Modello C — esperimento, non una regola.",
        "Ogni gruppo ha un numero visibile. Si combina solo dentro il gruppo.",
        f"Frasi raggiungibili: {full['sentences']}. Estranee: {full['model_c_intruders']}. "
        f"Mancanti: {full['model_c_missing']}. Gruppi chiusi: {full['groups_closed']}/{full['groups']}.",
        "Ruoli: " + ", ".join(f"{k} {v}" for k, v in sorted(full["roles"].items())),
        "",
        "Senza il rettangolo restano solo quadrato, triangolo, rombo e cerchio.",
        f"Frasi: {four['sentences']}. Il modello C e' chiuso: {four['ok']}. "
        f"Le {four['dropped_sentences']} frasi col rettangolo non sono state cancellate.",
        f"Forme distinte nel pack: {full['distinct_forms']}. "
        f"Il gruppo chiuso piu' ricco ha {full['max_forms_in_one_group']} forme, non 300.",
        page["note"] + f" Forme sulla pagina di prova: {page['n']}.",
    ]
    return "\n".join(lines)


def brief() -> dict[str, Any]:
    rows = CM.load_rows()
    full = CM.measure(rows)
    four = CM.without_rectangle(rows)
    page = CM.diagnostic_forms(rows)
    model_a, model_b = CM.views(rows)
    for view in model_a + model_b:
        view["path"] = _path_name(view["signature"])
    blocks = []
    for block in full["blocks"]:
        blocks.append(
            {
                "block_id": block["block_id"],
                "mark": block["mark"],
                "signature": block["signature"],
                "path": _path_name(block["signature"]),
                "n": block["n"],
                "domains": block["domains"],
                "closed": block["closed"],
            }
        )
    return {
        "ok": full["ok"] and four["ok"] and page["ok"],
        "certified": False,
        "definitive": False,
        "experiment": True,
        "plain": _plain(full, four, page),
        "full": {k: full[k] for k in full if k != "blocks"},
        "four_symbols": {k: four[k] for k in four if k != "blocks"},
        "blocks": blocks,
        "model_a": model_a,
        "model_b": model_b,
        "diagnostic": page,
        "doors_useful": ["morphology.upos"],
        "doors_not_imposed": "Le altre porte della scheda non vengono usate per nascondere parole.",
    }


def hidden_report(pack_id: str = "P001") -> dict[str, Any]:
    """Legge la libreria. Non salva e non spegne la lista nera."""
    proj = load_project()
    black = PK._black(proj)
    blocked = PBL.blocked_ids(proj)
    registry: dict[str, dict[str, Any]] = {}
    reg = proj.get("exclusion_registry")
    if isinstance(reg, list):
        for row in reg:
            if row.get("status") == "ACTIVE" and row.get("object_type") == "forma":
                registry[str(row.get("key") or "").casefold()] = row
    vocab = {str(x).casefold() for x in (proj.get("vocabulary") or {}).get("blacklist") or []}
    phrases = [
        p
        for p in proj.get("phrases") or []
        if isinstance(p, dict) and (p.get("pack_id") == pack_id or p.get("source") == pack_id)
    ]
    hidden: list[dict[str, Any]] = []
    for phrase in phrases:
        black_hide, screen_hide, phrase_hide = phrase_hide_parts(phrase, black, set(), blocked)
        if not (black_hide or screen_hide or phrase_hide):
            continue
        hits = []
        for tok in text_tokens(str(phrase.get("text") or "")):
            if tok not in black:
                continue
            src = registry.get(tok)
            if src:
                hits.append(
                    {
                        "word": tok,
                        "origin": src.get("origin") or "",
                        "reason_code": src.get("reason_code") or "",
                        "reason_text": src.get("reason_text") or "",
                    }
                )
            elif tok in vocab:
                hits.append(
                    {
                        "word": tok,
                        "origin": "vocabulary.blacklist",
                        "reason_code": "elenco_vocabolario",
                        "reason_text": "Nella lista del vocabolario, senza una scheda nel registro.",
                    }
                )
        reasons = []
        if black_hide:
            reasons.append("parola_vietata")
        if screen_hide:
            reasons.append("scheda_meccanica")
        if phrase_hide:
            reasons.append("frase_in_blacklist")
        scr = phrase.get("screen") if isinstance(phrase.get("screen"), dict) else {}
        hidden.append(
            {
                "id": phrase.get("pack_row_id") or phrase.get("id"),
                "text": phrase.get("text") or "",
                "reasons": reasons,
                "words": hits,
                "screen_reasons": scr.get("reasons") or [],
            }
        )
    by_word: dict[str, int] = Counter()
    for row in hidden:
        for hit in row["words"]:
            by_word[hit["word"]] += 1
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "frasi_nascoste.json"
    path.write_text(
        json.dumps({"n": len(hidden), "phrases": hidden}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    top = sorted(by_word.items(), key=lambda item: (-item[1], item[0]))
    lines = [
        f"Frasi di {pack_id} nascoste dai filtri accesi: {len(hidden)}.",
        "La lista nera non e' stata spenta e il patrimonio non e' stato modificato.",
        "",
    ]
    origin_of = {}
    for row in hidden:
        for hit in row["words"]:
            origin_of[hit["word"]] = f"{hit['origin']} — {hit['reason_code']}"
    for word, n in top:
        lines.append(f"{word}: {n} frasi. Origine: {origin_of.get(word, '')}")
    return {
        "ok": True,
        "n": len(hidden),
        "pack_phrases": len(phrases),
        "by_word": [{"word": w, "n": n, "origin": origin_of.get(w, "")} for w, n in top],
        "path": str(path),
        "certified": False,
        "plain": "\n".join(lines),
    }
