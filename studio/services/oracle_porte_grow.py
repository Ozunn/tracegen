"""Crescita storica. Il patrimonio non si estrae piu dal PDF.

I pezzi veri stanno in frammenti.jsonl, dentro lo ZIP del serbatoio.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studio.services import oracle_porte as P
from studio.services import oracle_porte_revd as R
from studio.services import oracle_porte_select as S
from studio.services import oracle_porte_verify as V

ROOT = P.ROOT / "serbatoio"
ROLES = ("CIRCLE", "SQUARE", "TRIANGLE")


def extras(letter: str, role: str) -> list[dict[str, Any]]:
    path = ROOT / "porta_A_100.json"
    if letter != "A" or not path.is_file():
        return []
    added = json.loads(path.read_text(encoding="utf-8")).get("added", [])
    return [row for row in added if row.get("role") == role]


def reservoir() -> list[dict[str, Any]]:
    return []


def _fits(row: dict[str, Any], index: int, banks: list[list[dict[str, Any]]], letter: str) -> bool:
    trial = [list(bank) for bank in banks]
    trial[index] = [row]
    seen = S._counts(trial, R.judge_door, letter)
    return not seen["bad"] and not seen["unknown"] and seen["passed"] == (
        len(trial[0]) * len(trial[1]) * len(trial[2])
    )


def _as_plural(text: str) -> str:
    tokens = V._tokens(text)
    if len(tokens) != 2 or tokens[0] not in {"il", "lo", "la", "un", "una", "uno"}:
        return ""
    con = V._db()
    if con is None:
        return ""
    row = con.execute(
        "SELECT lemma, gender FROM flexit_form WHERE form=? AND number='sing' AND pos LIKE 'NOUN%'",
        (tokens[1],),
    ).fetchone()
    if row is None:
        return ""
    forms = {
        item[0]
        for item in con.execute(
            "SELECT form FROM flexit_form WHERE lemma=? AND gender=? AND number='plur' AND pos LIKE 'NOUN%'",
            (row[0], row[1]),
        )
    }
    if len(forms) != 1:
        return ""
    plural = next(iter(forms))
    if str(row[1]).startswith("fem"):
        article = "le"
    elif plural[0] in "aeiouzxy" or plural[:2] in {"gn", "ps", "pn", "sc", "sp", "st", "sb", "sf", "sg", "sm", "sn", "sv"}:
        article = "gli"
    else:
        article = "i"
    return f"{article} {plural}."


def _shape(role: str, text: str) -> bool:
    if role == "SQUARE":
        return V._phrase_number(text) == "sg"
    if role == "CIRCLE":
        return V._phrase_number(text) == "pl"
    return V._verb(text, "Fin") is not None or V._verb(text, "Inf") is not None


def grow(letter: str = "A", target: int = 20, limit: int = 80) -> dict[str, Any]:
    base = S.cover_failures([R._group(letter, role) for role in R.ROLES], R.judge_door, letter)
    banks = [list(bank) for bank in base["banks"]]
    role_index = {role: R.ROLES.index(role) for role in R.ROLES}
    seen = {role: {row["text"] for row in banks[role_index[role]]} for role in R.ROLES}
    added: list[dict[str, Any]] = []
    examined = {role: 0 for role in R.ROLES}
    for role in ROLES:
        index = role_index[role]
        for candidate in reservoir():
            if len(banks[index]) >= target:
                break
            if not _shape(role, candidate["text"]) or candidate["text"] in seen[role]:
                continue
            examined[role] += 1
            if examined[role] > limit:
                break
            row = {
                "id": f"grow-{letter}-{role}-{examined[role]}",
                "letter": letter,
                "role": role,
                "number": 100 + examined[role],
                "text": candidate["text"],
                "source": candidate["source"],
            }
            if _fits(row, index, banks, letter):
                banks[index].append(row)
                seen[role].add(row["text"])
                added.append(row)
        if role == "CIRCLE":
            for candidate in reservoir():
                if len(banks[index]) >= target or examined[role] > limit:
                    break
                text = _as_plural(candidate["text"])
                if not text or text in seen[role] or not _shape(role, text):
                    continue
                examined[role] += 1
                row = {
                    "id": f"grow-{letter}-{role}-pl-{examined[role]}",
                    "letter": letter,
                    "role": role,
                    "number": 100 + examined[role],
                    "text": text,
                    "source": "ADAPTED_PLURAL_NOT_APPROVED",
                }
                if _fits(row, index, banks, letter):
                    banks[index].append(row)
                    seen[role].add(text)
                    added.append(row)
    final = S._counts(banks, R.judge_door, letter)
    report = {
        "letter": letter,
        "target": target,
        "sizes": [len(bank) for bank in banks],
        "added": len(added),
        "examined": examined,
        "fail": len(final["bad"]),
        "unknown": len(final["unknown"]),
        "passed": final["passed"],
        "reached": all(len(bank) >= target for bank in banks),
        "approved": False,
        "zip_found": False,
    }
    (ROOT / f"porta_{letter}_cresciuta.json").write_text(
        json.dumps({"report": report, "added": added}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report


def densify(letter: str = "A", tries: int = 20) -> dict[str, int]:
    path = ROOT / "porta_A_100.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    if "added" not in raw:
        return {"SQUARE": 0, "CIRCLE": 0}
    added = raw["added"]
    base = S.cover_failures([R._group(letter, role) for role in R.ROLES], R.judge_door, letter)
    banks = [list(bank) for bank in base["banks"]]
    for row in added:
        banks[R.ROLES.index(row["role"])].append(row)
    gained = {"SQUARE": 0, "CIRCLE": 0}
    for role in ("SQUARE", "CIRCLE"):
        index = R.ROLES.index(role)
        have = {row["text"] for row in banks[index]}
        longer = sorted(
            (row for row in reservoir() if row["text"] not in have and _shape(role, row["text"])),
            key=lambda row: len(V._tokens(row["text"])),
            reverse=True,
        )
        used = 0
        for candidate in longer:
            if used >= tries:
                break
            pool = [row for row in banks[index] if str(row["id"]).startswith("grow-")]
            shortest = min(pool, key=lambda row: len(V._tokens(row["text"])))
            if len(V._tokens(candidate["text"])) <= len(V._tokens(shortest["text"])):
                break
            used += 1
            trial = dict(shortest)
            trial["text"] = candidate["text"]
            trial["source"] = "LONGER_CANDIDATE_NOT_APPROVED"
            alone = [list(bank) for bank in banks]
            alone[index] = [trial]
            if any(R.judge_door(s["text"], t["text"], c["text"], letter)["formal"] != "FORMAL_PASS"
                   for s in alone[0] for t in alone[1] for c in alone[2]):
                continue
            before = len(V._tokens(shortest["text"]))
            shortest["text"] = candidate["text"]
            shortest["source"] = trial["source"]
            gained[role] += len(V._tokens(candidate["text"])) - before
    report = json.loads(path.read_text(encoding="utf-8"))
    report["added"] = [row for bank in banks for row in bank if str(row["id"]).startswith("grow-")]
    report["report"]["densified"] = gained
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return gained
