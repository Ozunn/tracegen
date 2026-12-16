"""Ricontrolla ogni incrocio dello snapshot, non un campione.

La scheda T-PAS non viene copiata: resta nel file locale gia autorizzato.
L'estratto morfologico contiene solo le forme usate, con la loro licenza.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studio.services import oracle_porte_context as Ctx
from studio.services import oracle_porte_revf as F
from studio.services import oracle_porte_verify as V

MORPH = F.LAB / "serbatoio" / "morfologia_revf.json"
REPORT = F.LAB / "serbatoio" / "porta_A_revf_verifica.json"
_COUNTER = (
    ("Un dubbio sincero", "Il volto", "le nostre priorità."),
    ("Un dubbio sincero", "Il ricordo", "le nostre priorità."),
    ("può gradualmente mettere in risalto", "Il volto", "a volte può affinarsi."),
    ("Un dubbio sincero", "può mettere in discussione", "a volte può affinarsi."),
    ("Un dubbio sincero", "un aspetto del carattere.", "le nostre priorità."),
)


def _forms(text: str) -> list[str]:
    return [tok["form"] for tok in Ctx._pieces(text) if tok["kind"] == "word"]


def write_morph(roles: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    forms: dict[str, Any] = {}
    for rows in roles.values():
        for row in rows:
            for form in _forms(row["text"]):
                if form in forms or form in {"un'", "l'"}:
                    continue
                forms[form] = {
                    "morphud": [dict(item) for item in V._morph(form)],
                    "flexit": [dict(item) for item in V._flex(form)],
                }
    payload = {
        "license_morphud": "CC-BY-SA 2.0 Morph-it. Estratto delle sole forme usate.",
        "license_flexit": "MIT. Estratto delle sole forme usate.",
        "tpas": "NON INCLUSO. CC BY-NC 4.0, non redistribuito.",
        "forms": forms,
    }
    MORPH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"forms": len(forms), "path": str(MORPH)}


def _diversity(roles: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    words: list[str] = []
    adverb_frames = 0
    for row in roles["TRIANGLE"]:
        words.extend(_forms(row["text"]))
        if "volte" in _forms(row["text"]):
            adverb_frames += 1
    for role in ("SQUARE", "CIRCLE"):
        for row in roles[role]:
            words.extend(_forms(row["text"]))
    return {
        "words": len(words),
        "distinct_forms": len(set(words)),
        "triangles_with_a_volte": adverb_frames,
        "triangles": len(roles["TRIANGLE"]),
        "target_300_words": False,
        "target_300_forms": False,
    }


def verify() -> dict[str, Any]:
    data = F.snapshot()
    roles = data["roles"]
    report = data["report"]
    reasons: list[str] = []
    if report.get("approved") or report.get("lock") or report.get("current") or report.get("philosophy_certified"):
        reasons.append("promozione")
    if report.get("pdf_extracted"):
        reasons.append("pdf")
    if report.get("snapshot_sha256") != F._digest(roles):
        reasons.append("hash")
    formal = {"FORMAL_PASS": 0, "FORMAL_FAIL": 0, "FORMAL_UNKNOWN": 0}
    semantic = {"SEMANTIC_PASS": 0, "SEMANTIC_FAIL": 0, "SEMANTIC_UNKNOWN": 0}
    seen: set[str] = set()
    stream = hashlib.sha256()
    admitted = 0
    if not roles["SQUARE"] or not roles["TRIANGLE"] or not roles["CIRCLE"]:
        reasons.append("vuoto")
    for square in roles["SQUARE"]:
        if Ctx.analyze(square["text"]).get("function") != square.get("function"):
            reasons.append("funzione:" + square["id"])
    for triangle in roles["TRIANGLE"]:
        if Ctx.analyze(triangle["text"]).get("function") != "predicate":
            reasons.append("predicato:" + triangle["id"])
    for circle in roles["CIRCLE"]:
        if Ctx.analyze(circle["text"]).get("function") != "nominal":
            reasons.append("oggetto:" + circle["id"])
    for role, rows in roles.items():
        numbers = [int(row["number"]) for row in rows]
        if numbers != list(range(1, len(rows) + 1)) or any(number > 100 for number in numbers):
            reasons.append("numeri:" + role)
    for square in roles["SQUARE"]:
        for triangle in roles["TRIANGLE"]:
            for circle in roles["CIRCLE"]:
                verdict = F.judge_texts(square["text"], triangle["text"], circle["text"])
                formal[verdict["formal"]] = formal.get(verdict["formal"], 0) + 1
                semantic[verdict["semantic"]] = semantic.get(verdict["semantic"], 0) + 1
                if verdict["admitted"]:
                    admitted += 1
                text = " ".join((square["text"], triangle["text"], circle["text"]))
                seen.add(text)
                stream.update(f"{square['number']}|{triangle['number']}|{circle['number']}|{verdict['formal']}|{verdict['semantic']}|{text}\n".encode("utf-8"))
    product = len(roles["SQUARE"]) * len(roles["TRIANGLE"]) * len(roles["CIRCLE"])
    if formal.get("FORMAL_FAIL") or formal.get("FORMAL_UNKNOWN") or semantic.get("SEMANTIC_FAIL"):
        reasons.append("incrocio")
    if admitted != product or len(seen) != product:
        reasons.append("ammissioni")
    blocked = []
    for parts in _COUNTER:
        verdict = F.judge_texts(*parts)
        if verdict["formal"] == "FORMAL_PASS" and verdict["admitted"]:
            reasons.append("controesempio")
        blocked.append({"text": " ".join(parts), "formal": verdict["formal"], "admitted": verdict["admitted"]})
    ricordo = Ctx.analyze("Il ricordo")
    volto = Ctx.analyze("Il volto")
    if ricordo.get("function") != "nominal" or "ricordo" not in (ricordo.get("blocked_verbs") or []):
        reasons.append("ricordo")
    if volto.get("function") != "nominal" or "volto" not in (volto.get("blocked_verbs") or []):
        reasons.append("volto")
    morph = write_morph(roles)
    judgment = stream.hexdigest()
    out = {
        "ok": not reasons,
        "reasons": reasons,
        "sizes": [len(roles[role]) for role in F.ROLES],
        "product": product,
        "distinct_texts": len(seen),
        "distinct_equals_product": len(seen) == product,
        "formal": formal,
        "semantic": semantic,
        "admitted": admitted,
        "snapshot_sha256": report.get("snapshot_sha256"),
        "judgment_sha256": judgment,
        "counterexamples": blocked,
        "morph": morph,
        "diversity": _diversity(roles),
        "missing_cards": report.get("missing_cards") or [],
        "approved": False,
        "philosophy_certified": False,
        "pdf_extracted": False,
    }
    REPORT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out
