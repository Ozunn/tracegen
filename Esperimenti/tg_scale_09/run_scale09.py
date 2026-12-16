"""TG-SCALE-09. Misura il pack 008. Non sostituisce la porta se il cubo ha un buco."""
from __future__ import annotations

import hashlib
import itertools
import json
import sqlite3
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import contract_source
from studio.services.porte_traits import property_result

OUT = ROOT / "Esperimenti" / "tg_scale_09"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACK = ARCHIVE / "TRACEGEN_PACK_008_CASELLARIO.zip"
CORPUS = ARCHIVE / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
CANDIDATE = OUT / "staging" / "semantic_contracts_candidate.json"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_08" / "job" / "families.json"
LIVE = ROOT / "studio" / "data" / "project.json"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"
DB = ROOT / "Evergreen" / "LMP" / "acquired" / "lmp_sources.sqlite"


def _canon(text: str) -> str:
    return " ".join(str(text or "").casefold().replace("’", "'").replace("‘", "'").split())


def _strings(node, found: set[str]) -> None:
    if isinstance(node, str):
        found.add(_canon(node))
    elif isinstance(node, list):
        for item in node:
            _strings(item, found)
    elif isinstance(node, dict):
        for value in node.values():
            _strings(value, found)


def _harvest(node, full: set[str], parts: set[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "text" and isinstance(value, str):
                full.add(_canon(value))
            elif key in {"parts", "alternative_cuts", "alternative_parts"}:
                _strings(value, parts)
            else:
                _harvest(value, full, parts)
    elif isinstance(node, list):
        for item in node:
            _harvest(item, full, parts)


def _corpus():
    full, parts = set(), set()
    with zipfile.ZipFile(CORPUS) as bundle:
        for name in bundle.namelist():
            if name.endswith(".json"):
                _harvest(json.loads(bundle.read(name)), full, parts)
    return full, parts


def _cells(subjects, verbs, objects):
    rows = []
    counts = Counter()
    for combo in itertools.product(subjects, verbs, objects):
        row = judge(combo[0]["text"], combo[1]["text"], combo[2]["text"], "N")
        good = row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS" and row.get("sense_id") == "custodire_ricordo"
        counts[row["formal"] + "/" + row["semantic"]] += 1
        if not good:
            rows.append({"ids": [item["id"] for item in combo], "formal": row["formal"], "semantic": row["semantic"], "reasons": row["formal_reasons"]})
    return counts, rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evidence").mkdir(exist_ok=True)
    live_before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    with zipfile.ZipFile(PACK) as bundle:
        payload = json.loads(bundle.read("TRACEGEN_PACK_008_CASELLARIO.json"))
        readme = bundle.read("LEGGIMI.md").decode("utf-8")
    banks = payload["banks"]
    eligible = [item for item in banks["predicate"] if item.get("eligibility") == "CANDIDATE_CURRENT_CONTRACT"]
    proposed = [item for item in banks["predicate"] if item.get("eligibility") != "CANDIDATE_CURRENT_CONTRACT"]
    frozen_counts, frozen_bad = _cells(banks["subject"], eligible, banks["object"])
    full, parts = _corpus()
    pieces = [item["text"] for item in banks["subject"] + banks["predicate"] + banks["object"]]
    families = json.loads(FAMILIES.read_text(encoding="utf-8"))
    printed = {letter: {_canon(text) for bank in door["banks"] for text in bank if text} for letter, door in ((item["letter"], item) for item in families)}
    sentences = [" ".join(combo) for combo in itertools.product(
        [item["text"] for item in banks["subject"]],
        [item["text"] for item in banks["predicate"]],
        [item["text"] for item in banks["object"]],
    )]
    contract_source(str(CANDIDATE))
    wide_counts, wide_bad = _cells(banks["subject"], banks["predicate"], banks["object"])
    contract_source("")
    missed = []
    for row in json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]:
        judged = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
        if property_result(judged, row) != row["expected"]:
            missed.append(row["id"])
    con = sqlite3.connect("file:%s?mode=ro" % DB.as_posix(), uri=True)
    participles = [row[0] for row in con.execute("SELECT DISTINCT form FROM morphud_form WHERE lemma='intravedere' AND feats LIKE '%VerbForm=Part%'")]
    live_after = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    report = {
        "schema": "tracegen_tg_scale_09_pack008_v1",
        "status": "PARTIAL",
        "cube_10": False,
        "door_replaced": False,
        "blocker": "Un volto intravisto: la forma intravisto non e' nel dizionario, il soggetto non si chiude.",
        "frozen_10x7x10": {"cells": 700, "bad": len(frozen_bad), "counts": dict(frozen_counts)},
        "candidate_10x10x10": {"cells": 1000, "bad": len(wide_bad), "counts": dict(wide_counts), "version": "tg-scale-09-candidate", "promoted": False},
        "bad_ids": sorted({item for row in wide_bad for item in row["ids"]}),
        "affinities": {
            "racchiudere": "vicino a custodire e conservare: contenere in se",
            "richiamare": "vicino a evocare e risvegliare: oggetto diretto, non richiamare a",
            "rivelare": "vicino a restituire: rendere manifesto, non un concetto nuovo",
        },
        "distinct_sentences": len({_canon(text) for text in sentences}),
        "whole_thought_collisions": sorted(_canon(text) for text in sentences if _canon(text) in full),
        "historical_part_reuse": sorted(_canon(text) for text in pieces if _canon(text) in parts),
        "printed_door_collisions": {letter: sorted(_canon(text) for text in pieces if _canon(text) in texts) for letter, texts in printed.items() if any(_canon(text) in texts for text in pieces)},
        "internal_duplicates": len(pieces) - len({_canon(text) for text in pieces}),
        "intravisto_participles": participles,
        "witnesses_missed": missed,
        "admitted": 0,
        "editorial": "EDITORIAL_REVIEW",
        "live_unchanged": live_before == live_after,
        "marker": "FINE MANDATO TG-SCALE-09" in readme,
        "canonical_version": "tg-scale-08-1",
    }
    (OUT / "evidence" / "PACK008_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "evidence" / "CANDIDATE_FAILS.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in wide_bad), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "door_replaced", "blocker", "frozen_10x7x10", "candidate_10x10x10", "whole_thought_collisions", "historical_part_reuse", "printed_door_collisions", "internal_duplicates", "intravisto_participles", "witnesses_missed", "live_unchanged")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
