"""Confronta i tre scelti sullo stesso vincolo. Il libro gia' stampato resta."""
from __future__ import annotations

import itertools
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale17_solve import ROLES, _fit_cap, _score, conflicts, exact, greedy, repair
from scale17_walk import KIND, canon

EVIDENCE = ROOT / "Esperimenti" / "tg_scale_17" / "evidence"


def _thoughts() -> set[str]:
    path = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
    found = set()
    with zipfile.ZipFile(path) as bundle:
        for name in bundle.namelist():
            if not (name.startswith("TRACEGEN_PACK_") and name.endswith(".json")):
                continue
            for row in json.loads(bundle.read(name))["candidates"]:
                found.add(canon(row.get("text") or ""))
    return found


def _old_sentences(families: list) -> set[str]:
    found = set()
    for door in families:
        banks = [[text for text in bank if text] for bank in door.get("banks") or []]
        if len(banks) == 3 and all(banks):
            found.update(canon(" ".join(combo)) for combo in itertools.product(*banks))
    return found


def _new_hits(order, banks, chosen, known: set[str]) -> list[tuple[str, str, str]]:
    groups = []
    fresh = []
    for index, role in enumerate(order):
        extra = [row["text"] for row in chosen if row["role"] == role]
        groups.append(banks[index] + extra)
        fresh.append(set(extra))
    hits = []
    for combo in itertools.product(*groups):
        if not any(part in fresh[index] for index, part in enumerate(combo)):
            continue
        if canon(" ".join(combo)) in known:
            hits.append(combo)
            if len(hits) >= 5:
                break
    return hits


def main() -> int:
    families = json.loads((ROOT / "Esperimenti" / "tg_scale_16" / "job" / "families.json").read_text(encoding="utf-8"))
    pages = json.loads((EVIDENCE / "PAGE_DENSITY.json").read_text(encoding="utf-8"))
    baseline = json.loads((EVIDENCE / "BASELINE_24.json").read_text(encoding="utf-8"))
    eligible = json.loads((EVIDENCE / "P014_ELIGIBLE.json").read_text(encoding="utf-8"))["eligible"]
    sense_of = {row["door"]: next(iter(row["senses"])) for row in baseline["doors"]}
    book = {door["letter"]: [[text for text in bank if text] for bank in door["banks"]] for door in families}
    role_index = {name: index for index, name in enumerate(("left", "center", "right"))}
    del role_index
    report, selected, judged = [], [], 0
    known = _old_sentences(families) | _thoughts()
    for letter, kind in KIND.items():
        rows = [row for row in eligible if row["door"] == letter]
        if not rows:
            continue
        order = ROLES[kind]
        banks = book[letter]
        groups = {role: [row for row in rows if row["role"] == role] for role in order}
        pairs, triples, used = conflicts(kind, sense_of[letter], order, banks, groups)
        judged += used
        banned = {(min(one, two), max(one, two)) for one, two in pairs}
        triple_set = {tuple(sorted(item)) for item in triples}
        gaps = {role: max(0, 300 - next(page["words"] for page in pages if page["door"] == letter and page["role"] == index)) for index, role in enumerate(order)}
        caps = {role: _fit_cap(banks[index], groups[role]) for index, role in enumerate(order)}
        first = greedy(rows, banned, triple_set, gaps, caps)
        second = repair(rows, first, banned, triple_set, gaps, caps)
        third, status = exact(rows, pairs, triples, gaps, caps)
        methods = {"greedy": _score(first, gaps), "repair": _score(second, gaps), "cp_sat": _score(third, gaps)}
        winner = third if methods["cp_sat"] >= methods["repair"] and methods["cp_sat"] >= methods["greedy"] else (second if methods["repair"] >= methods["greedy"] else first)
        hits = _new_hits(order, banks, winner, known)
        report.append({
            "door": letter, "eligible": len(rows), "pairs": len(pairs), "triples": len(triples),
            "caps": caps, "status": status, "methods": {name: {"credit": value[0], "words": value[1]} for name, value in methods.items()},
            "chosen": len(winner), "words": methods["cp_sat"][1] if winner is third else _score(winner, gaps)[1],
            "history_hits": len(hits),
        })
        if not hits:
            selected.extend(winner)
        print(letter, report[-1]["methods"], "chosen", len(winner), "hits", len(hits), flush=True)
    payload = {"judged_conflicts": judged, "doors": report, "selected_n": len(selected), "selected_words": sum(row["words"] for row in selected)}
    (EVIDENCE / "SOLVER_COMPARISON.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE / "SELECTED.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in ("selected_n", "selected_words", "judged_conflicts")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
