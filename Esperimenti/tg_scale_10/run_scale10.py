"""TG-SCALE-10. Sostituisce un solo soggetto in copia e rimisura. Non tocca il pack."""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import contract_source
from studio.services.porte_traits import property_result

OUT = ROOT / "Esperimenti" / "tg_scale_10"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACK = ARCHIVE / "TRACEGEN_PACK_008_CASELLARIO.zip"
PATCH = ARCHIVE / "TRACEGEN_TG_SCALE_10_PATCH_P008_S04.zip"
CORPUS = ARCHIVE / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
CANDIDATE = ROOT / "Esperimenti" / "tg_scale_09" / "staging" / "semantic_contracts_candidate.json"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_08" / "job" / "families.json"
LIVE = ROOT / "studio" / "data" / "project.json"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"
EXPECTED_PACK = "c295369c0cb3923dfa4ca6efabfd37f12c183baca9b78e68b07cfb5fc1c2481c"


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


def _good(row: dict) -> bool:
    return (
        row["formal"] == "FORMAL_PASS"
        and row["semantic"] == "SEMANTIC_TYPED_PASS"
        and row.get("sense_id") == "custodire_ricordo"
        and "EDITORIAL_CLEAR" not in (row.get("editorial") or [])
    )


def _cells(subjects, verbs, objects):
    bad = []
    ok = 0
    for combo in itertools.product(subjects, verbs, objects):
        row = judge(combo[0]["text"], combo[1]["text"], combo[2]["text"], "N")
        if _good(row):
            ok += 1
        else:
            bad.append({"ids": [item["id"] for item in combo], "formal": row["formal"], "semantic": row["semantic"], "reasons": row["formal_reasons"]})
    return ok, bad


def _apply(pack: dict, patch: dict) -> dict:
    done = json.loads(json.dumps(pack))
    wanted = patch["replacement"]
    found = [item for item in done["banks"]["subject"] if item["id"] == wanted["id"]]
    if len(found) != 1 or found[0]["text"] != wanted["expected_old_text"]:
        raise SystemExit("testo precedente non verificato")
    found[0]["text"] = wanted["text"]
    same = [
        item["id"]
        for item in pack["banks"]["subject"] + pack["banks"]["predicate"] + pack["banks"]["object"]
        if item["id"] != wanted["id"]
    ]
    after = {item["id"]: item["text"] for item in done["banks"]["subject"] + done["banks"]["predicate"] + done["banks"]["object"]}
    before = {item["id"]: item["text"] for item in pack["banks"]["subject"] + pack["banks"]["predicate"] + pack["banks"]["object"]}
    if any(after[item] != before[item] for item in same):
        raise SystemExit("un altro pezzo e' cambiato")
    return done


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evidence").mkdir(exist_ok=True)
    (OUT / "staging").mkdir(exist_ok=True)
    live_before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    pack_sha = hashlib.sha256(PACK.read_bytes()).hexdigest()
    with zipfile.ZipFile(PACK) as bundle:
        pack = json.loads(bundle.read("TRACEGEN_PACK_008_CASELLARIO.json"))
    with zipfile.ZipFile(PATCH) as bundle:
        patch = json.loads(bundle.read("PATCH_P008_S04.json"))
        readme = bundle.read("LEGGIMI.md").decode("utf-8")
    staged = _apply(pack, patch)
    (OUT / "staging" / "PACK_008_S04.json").write_text(json.dumps(staged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    banks = staged["banks"]
    official_verbs = [item for item in banks["predicate"] if item.get("eligibility") == "CANDIDATE_CURRENT_CONTRACT"]
    official_ok, official_bad = _cells(banks["subject"], official_verbs, banks["object"])
    contract_source(str(CANDIDATE))
    wide_ok, wide_bad = _cells(banks["subject"], banks["predicate"], banks["object"])
    focus = [row for row in wide_bad if "P008-S04" in row["ids"]]
    contract_source("")
    old = judge("Un volto intravisto", "custodisce", "un nome caro.", "N")
    full, parts = set(), set()
    with zipfile.ZipFile(CORPUS) as bundle:
        for name in bundle.namelist():
            if name.endswith(".json"):
                _harvest(json.loads(bundle.read(name)), full, parts)
    pieces = [item["text"] for item in banks["subject"] + banks["predicate"] + banks["object"]]
    sentences = [" ".join(combo) for combo in itertools.product(*( [item["text"] for item in banks[role]] for role in ("subject", "predicate", "object") ))]
    families = json.loads(FAMILIES.read_text(encoding="utf-8"))
    doors = {item["letter"]: {_canon(text) for bank in item["banks"] for text in bank if text} for item in families}
    missed = []
    for row in json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]:
        judged = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
        if property_result(judged, row) != row["expected"]:
            missed.append(row["id"])
    negatives = [
        judge("Un diario", "racchiude", "un chilometro.", "N"),
        judge("Una canzone", "richiama", "a un ricordo.", "N"),
        judge("Un gesto", "rivela", "un nome antico e custodisce.", "N"),
        judge("Una voce", "richiama", "una voce lontana.", "N"),
        judge("Un diario", "richiamano", "un ricordo.", "N"),
    ]
    contract_source(str(CANDIDATE))
    negatives = [
        judge("Un diario", "racchiude", "un chilometro.", "N"),
        judge("Una canzone", "richiama", "a un ricordo.", "N"),
        judge("Un gesto", "rivela", "un nome antico e custodisce.", "N"),
        judge("Una voce", "richiama", "una voce lontana.", "N"),
        judge("Un diario", "richiamano", "un ricordo.", "N"),
        judge("Le case antico", "stanno", "qui.", "N"),
    ]
    contract_source("")
    heads_s = set()
    heads_o = set()
    from studio.services.oracle_porte_verify import _morph, _tokens
    from studio.services.porte_contract import head_lemma, lexical_lemma
    for item in banks["subject"]:
        heads_s.add(head_lemma(_tokens(item["text"]), _morph))
    for item in banks["object"]:
        heads_o.add(head_lemma(_tokens(item["text"]), _morph))
    lemmas = {lexical_lemma(_tokens(item["text"]), _morph) for item in banks["predicate"]}
    collisions = {letter: sorted(_canon(text) for text in pieces if _canon(text) in texts) for letter, texts in doors.items() if letter != "E" and any(_canon(text) in texts for text in pieces)}
    gate = (
        pack_sha == EXPECTED_PACK
        and official_ok == 700 and not official_bad
        and wide_ok == 1000 and not wide_bad and not focus
        and not missed
        and not any(_canon(text) in full for text in sentences)
        and not collisions
        and len({_canon(text) for text in sentences}) == 1000
        and not (heads_s & heads_o)
        and len(lemmas) == 10
        and old["formal"] == "FORMAL_FAIL"
        and all(row["semantic"] != "SEMANTIC_TYPED_PASS" for row in negatives[:5])
        and negatives[5]["agreement"] == "FAIL"
        and "FINE MANDATO TG-SCALE-10" in readme
    )
    report = {
        "schema": "tracegen_tg_scale_10_patch_v1",
        "status": "PASS" if gate else "PARTIAL",
        "gate": gate,
        "pack_sha_ok": pack_sha == EXPECTED_PACK,
        "old_text": "Un volto intravisto",
        "new_text": "Un volto intraveduto",
        "official_700": official_ok,
        "candidate_1000": wide_ok,
        "official_bad": official_bad,
        "candidate_bad": wide_bad,
        "intravisto_still_fails": old["formal"] == "FORMAL_FAIL",
        "whole_thought_collisions": sorted(_canon(text) for text in sentences if _canon(text) in full),
        "door_collisions_except_e": collisions,
        "distinct_sentences": len({_canon(text) for text in sentences}),
        "shared_heads": sorted(heads_s & heads_o),
        "verb_lemmas": sorted(lemmas),
        "witnesses_missed": missed,
        "negative_typed": [row["semantic"] for row in negatives],
        "lexical_debt": "intravisto e' attestato da Treccani e manca nel dizionario locale",
        "promoted": False,
        "door_replaced": False,
        "admitted": 0,
        "live_unchanged": hashlib.sha256(LIVE.read_bytes()).hexdigest() == live_before,
    }
    (OUT / "evidence" / "PATCH_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "gate", "official_700", "candidate_1000", "intravisto_still_fails", "whole_thought_collisions", "door_collisions_except_e", "shared_heads", "verb_lemmas", "witnesses_missed", "negative_typed", "live_unchanged")}, ensure_ascii=False))
    return 0 if gate else 1


if __name__ == "__main__":
    raise SystemExit(main())
