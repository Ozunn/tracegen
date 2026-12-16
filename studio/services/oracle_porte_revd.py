"""Porte candidate. B-E restano REV.D. La porta A legge lo snapshot REV.F."""
from __future__ import annotations

import json
import random
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

from studio.services import oracle_porte_tpas as Cards
from studio.services import oracle_porte_verify as V

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "Esperimenti" / "oracolo_porte" / "staging_revd"
ZIP_NAME = "Tracegen_Porte_REV_D_Candidati_GPT.zip"
ROLES = ("SQUARE", "TRIANGLE", "CIRCLE")
_PREP = {"su", "a", "di", "da", "in", "con", "per", "tra", "fra"}
_OPEN = {"quanto", "quanta", "quanti", "quante", "che", "come", "quando", "perche", "perché"}
_MODAL = {"potere", "dovere", "volere"}


def _sources() -> list[Path]:
    return [
        ROOT / "Must review" / ZIP_NAME,
        STAGE / ZIP_NAME,
    ]


def import_zip() -> dict[str, Any]:
    source = next((path for path in _sources() if path.is_file()), None)
    if source is None:
        return {"ok": False, "plain": "Manca lo ZIP dei candidati."}
    STAGE.mkdir(parents=True, exist_ok=True)
    target = STAGE / ZIP_NAME
    _CACHE.clear()
    if source.resolve() != target.resolve():
        target.write_bytes(source.read_bytes())
    with zipfile.ZipFile(target) as archive:
        for name in archive.namelist():
            (STAGE / Path(name).name).write_bytes(archive.read(name))
    rows = load()["rows"]
    return {
        "ok": len(rows) == 180,
        "fragments": len(rows),
        "plain": f"Ho messo da parte {len(rows)} pezzi candidati. Non sono il libro.",
    }


_CACHE: dict[str, Any] = {}


def load() -> dict[str, Any]:
    if _CACHE.get("book"):
        return _CACHE["book"]
    path = STAGE / "frammenti_candidati.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    book = {"rows": rows, "approved": False, "baseline": "REV.C"}
    _CACHE["book"] = book
    return book


def _group(letter: str, role: str) -> list[dict[str, Any]]:
    found = [row for row in load()["rows"] if row["letter"] == letter and row["role"] == role]
    return sorted(found, key=lambda row: int(row["number"]))


def _infinitive_verb(text: str) -> dict[str, str] | None:
    for token in V._tokens(text):
        for row in V._morph(token):
            if row["upos"] == "VERB" and V._feat(row["feats"], "VerbForm") == "Inf":
                return {"token": token, "lemma": row["lemma"]}
    return None


def _reasons_from(state: str, reasons: list[str], unknown: list[str]) -> None:
    if state == "UNKNOWN":
        unknown.append("scheda")
    elif state == "PREP":
        reasons.append("reggenza")
    elif state == "CLAUSE":
        reasons.append("incompleto")
    elif state == "NONE":
        reasons.append("reggenza")


def _after(text: str, token: str) -> str:
    tokens = V._tokens(text)
    index = None
    if token in tokens:
        index = tokens.index(token)
    else:
        for place, item in enumerate(tokens):
            if item.startswith(token) and len(item) > len(token):
                index = place
                break
    if index is None:
        return ""
    rest = [item for item in tokens[index + 1:] if item not in V._SKIP]
    return " ".join(rest)


def _incorporated(lemma: str, prep: str, complement: str, reasons: list[str], unknown: list[str]) -> str:
    card = Cards.verb_card(lemma)
    if not card["found"]:
        unknown.append("scheda")
        return "SEMANTIC_UNKNOWN"
    if not V._tokens(complement):
        reasons.append("oggetto")
        return "SEMANTIC_UNKNOWN"
    has_prep = False
    has_clause = False
    for pattern in card["patterns"]:
        for slot in pattern["slots"]:
            if prep in slot["preps"]:
                has_prep = True
            if slot["slot"] == "clausals":
                has_clause = True
    if has_prep or (has_clause and V._infinitive(complement)):
        return "SEMANTIC_UNKNOWN"
    unknown.append("scheda")
    return "SEMANTIC_UNKNOWN"


def _govern(lemma: str, surface: str, complement: str, reasons: list[str], unknown: list[str]) -> str:
    governed = V._government(lemma, complement, surface)
    if not V._tokens(complement) and governed["state"] != "PASS":
        reasons.append("incompleto" if governed["state"] == "CLAUSE" else "oggetto")
    else:
        _reasons_from(governed["state"], reasons, unknown)
    return V._semantic(complement, list(governed["types"]))


def judge_door(square: str, triangle: str, circle: str, letter: str) -> dict[str, Any]:
    reasons: list[str] = []
    unknown: list[str] = []
    semantic = "SEMANTIC_UNKNOWN"
    if any(V._BREAK.search(part) for part in (square, triangle, circle)):
        reasons.append("frase")
    last = V._tokens(triangle)[-1] if V._tokens(triangle) else ""
    incorporated = last in _PREP
    if letter == "A":
        subject = V._phrase_number(square)
        verb = V._verb(triangle, "Fin")
        if subject != "sg":
            reasons.append("numero")
        if V._phrase_number(circle) != "pl":
            reasons.append("numero")
        if not str(circle).rstrip().endswith("."):
            reasons.append("chiusura")
        if verb is None:
            reasons.append("indicativo" if V._imperative_only(triangle) else "verbo")
        elif verb["number"] != "sg":
            reasons.append("accordo")
        elif incorporated:
            governor = _infinitive_verb(triangle) or verb
            semantic = _incorporated(governor["lemma"], last, circle, reasons, unknown)
        else:
            governor = _infinitive_verb(triangle) or verb
            semantic = _govern(governor["lemma"], governor["token"], circle, reasons, unknown)
    elif letter == "B":
        if not str(square).rstrip().endswith(","):
            reasons.append("circostanza")
        if V._phrase_number(triangle) != "sg":
            reasons.append("numero")
        verb = V._verb(circle, "Fin")
        if verb is None:
            reasons.append("indicativo" if V._imperative_only(circle) else "verbo")
        elif verb["number"] != "sg":
            reasons.append("accordo")
        else:
            later = _infinitive_verb(circle)
            if verb["lemma"] in _MODAL and later is None:
                reasons.append("incompleto")
            else:
                governor = later or verb
                semantic = _govern(governor["lemma"], governor["token"], _after(circle, governor["token"]), reasons, unknown)
    elif letter == "C":
        opened = V._tokens(square)[:1]
        if not opened or opened[0] not in _OPEN:
            reasons.append("domanda")
        later = _infinitive_verb(triangle)
        if later is None:
            reasons.append("infinito")
        else:
            semantic = _govern(later["lemma"], later["token"], _after(triangle, later["token"]), reasons, unknown)
        if not str(circle).rstrip().endswith("?"):
            reasons.append("chiusura")
    elif letter == "D":
        if _infinitive_verb(square) is None:
            reasons.append("infinito")
        if "non" not in V._tokens(triangle):
            reasons.append("negazione")
        verb = V._verb(triangle, "Fin")
        if verb is None:
            reasons.append("indicativo" if V._imperative_only(triangle) else "verbo")
        elif verb["number"] != "sg":
            reasons.append("accordo")
        elif incorporated:
            semantic = _incorporated(verb["lemma"], last, circle, reasons, unknown)
        else:
            semantic = _govern(verb["lemma"], verb["token"], circle, reasons, unknown)
    elif letter == "E":
        if not str(square).rstrip().endswith(","):
            reasons.append("circostanza")
        verb = V._verb(triangle, "Imp")
        if verb is None or verb["mood"] != "Imp":
            reasons.append("imperativo")
        elif not _after(triangle, verb["token"]):
            reasons.append("oggetto")
        else:
            semantic = _govern(verb["lemma"], verb["token"], _after(triangle, verb["token"]), reasons, unknown)
        if not str(circle).rstrip().endswith("."):
            reasons.append("chiusura")
        if not V._tokens(circle):
            reasons.append("oggetto")
    else:
        reasons.append("struttura")
    if V._head_lemma(circle) in V._UNITS or V._head_lemma(triangle) in V._UNITS:
        unknown.append("unita_di_misura")
        if semantic == "SEMANTIC_PASS":
            semantic = "SEMANTIC_UNKNOWN"
    if reasons:
        formal = "FORMAL_FAIL"
    elif unknown:
        formal = "FORMAL_UNKNOWN"
    else:
        formal = "FORMAL_PASS"
    return {
        "formal": formal,
        "formal_reasons": reasons,
        "unknown_reasons": unknown,
        "semantic": semantic,
        "editorial": ["EDITORIAL_REVIEW"],
        "printable": False,
        "approved": False,
    }


def survey() -> dict[str, Any]:
    formal: Counter[str] = Counter()
    semantic: Counter[str] = Counter()
    by_door: dict[str, Counter[str]] = {}
    worst = []
    readings = 0
    for letter in "ABCDE":
        banks = [_group(letter, role) for role in ROLES]
        by_door[letter] = Counter()
        for square in banks[0]:
            for triangle in banks[1]:
                for circle in banks[2]:
                    verdict = judge_door(square["text"], triangle["text"], circle["text"], letter)
                    readings += 1
                    formal[verdict["formal"]] += 1
                    semantic[verdict["semantic"]] += 1
                    by_door[letter][verdict["formal"]] += 1
                    if verdict["formal"] == "FORMAL_FAIL" and len(worst) < 12:
                        worst.append({
                            "letter": letter,
                            "text": " ".join([square["text"], triangle["text"], circle["text"]]),
                            "reasons": verdict["formal_reasons"],
                        })
    return {
        "readings": readings,
        "formal": dict(formal),
        "semantic": dict(semantic),
        "by_door": {key: dict(value) for key, value in by_door.items()},
        "worst": worst,
        "approved": False,
        "printable": False,
    }


def fragment_report() -> dict[str, Any]:
    """Ogni terzetto che fallisce perde almeno un pezzo. Poi si ricontrolla tutto."""
    if _CACHE.get("report"):
        return _CACHE["report"]
    from studio.services.oracle_porte_select import cover_failures

    removed: list[dict[str, Any]] = []
    unverified: list[dict[str, Any]] = []
    unknown_n = 0
    passed_n = 0
    fail_n = 0
    advice_pass = 0
    kept_ids: set[str] = set()
    universal = True
    for letter in "ABCDE":
        banks = [_group(letter, role) for role in ROLES]
        done = cover_failures(banks, judge_door, letter)
        removed.extend(done["removed"])
        unverified.extend(done["unverified"])
        unknown_n += int(done["unknown"])
        passed_n += int(done["passed"])
        fail_n += int(done["fail"])
        if letter == "E":
            advice_pass = int(done["passed"])
        universal = universal and bool(done["universal"])
        for bank in done["banks"]:
            kept_ids.update(str(row["id"]) for row in bank)
    result = {
        "blocked": removed,
        "unverified": unverified,
        "kept": len(kept_ids),
        "kept_ids": kept_ids,
        "candidates": len(load()["rows"]),
        "fail": fail_n,
        "unknown": unknown_n,
        "passed": passed_n,
        "advice_pass": advice_pass,
        "reflection_pass": passed_n - advice_pass,
        "advice_share": (advice_pass / passed_n) if passed_n else 0,
        "universal": universal and fail_n == 0,
        "approved": False,
    }
    _CACHE["report"] = result
    return result


def kept_rows() -> list[dict[str, Any]]:
    if _CACHE.get("kept") is None:
        kept_ids = fragment_report()["kept_ids"]
        _CACHE["kept"] = [row for row in load()["rows"] if str(row["id"]) in kept_ids]
    return list(_CACHE["kept"])


def _kept_group(letter: str, role: str) -> list[dict[str, Any]]:
    if letter == "A":
        from studio.services.oracle_porte_revf import bank
        return bank(role)
    from studio.services.oracle_porte_grow import extras
    found = [row for row in kept_rows() if row["letter"] == letter and row["role"] == role]
    found.extend(extras(letter, role))
    return sorted(found, key=lambda row: int(row["number"]))


def choice_page(letter: str) -> dict[str, Any]:
    from studio.services.oracle_porte import BEAT, LETTERS, SYMBOL

    if letter not in LETTERS:
        return {"ok": False, "authored": False, "plain": "Porta non prevista."}
    if letter not in "ABCDE":
        return {
            "ok": True,
            "authored": False,
            "letter": letter,
            "zones": [],
            "plain": "Questa porta candidata non è scritta.",
        }
    zones = []
    for role in ROLES:
        numbers = [int(row["number"]) for row in _kept_group(letter, role)]
        rng = random.Random(20261216 + LETTERS.index(letter) * 10 + ROLES.index(role))
        rng.shuffle(numbers)
        zones.append({
            "role": role,
            "symbol": SYMBOL[role],
            "name": BEAT[role],
            "page": 29 + "ABCDE".index(letter) * 3 + ROLES.index(role),
            "ids": [str(number) for number in numbers],
        })
    return {
        "ok": True,
        "authored": True,
        "letter": letter,
        "zones": zones,
        "plain": "Porta A ricontrollata. Non è il libro." if letter == "A" else "Candidati. Un numero per simbolo. Non è il libro.",
    }


def read_local(letter: str, square: Any, triangle: Any, circle: Any) -> dict[str, Any]:
    if letter not in "ABCDE":
        return {"legal": False, "plain": "Questa porta candidata non è scritta."}
    found = {(row["role"], int(row["number"])): row for role in ROLES for row in _kept_group(letter, role)}
    parts = []
    for role, number in zip(ROLES, (square, triangle, circle)):
        try:
            key = int(number)
        except (TypeError, ValueError):
            return {"legal": False, "plain": "Manca un numero."}
        row = found.get((role, key))
        if row is None:
            return {"legal": False, "plain": "Quel pezzo non è nel dominio."}
        parts.append(row["text"])
    if letter == "A":
        from studio.services.oracle_porte_revf import read_sentence
        return read_sentence(parts)
    verdict = judge_door(parts[0], parts[1], parts[2], letter)
    return {
        "legal": verdict["formal"] == "FORMAL_PASS",
        "parts": parts,
        "text": " ".join(parts),
        "formal": verdict["formal"],
        "semantic": verdict["semantic"],
        "plain": "Una frase. Il senso non è certificato. Non è il libro.",
    }
