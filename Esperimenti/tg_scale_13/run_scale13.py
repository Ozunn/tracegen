"""TG-SCALE-13. Corregge la porta D e misura la porta G. Non promuove un cubo bucato."""
from __future__ import annotations

import hashlib
import itertools
import json
import re
import sys
import time
import tracemalloc
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.porte_contract import contract_source, load_contracts
from studio.services.porte_traits import property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_13"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACK = ARCHIVE / "TRACEGEN_TG_SCALE_13_PACK_011_CASELLARIO.zip"
CORPUS = ARCHIVE / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_12" / "job" / "families.json"
CANDIDATE = OUT / "staging" / "semantic_contracts_candidate.json"
OFFICIAL = ROOT / "studio" / "services" / "semantic_contracts.json"
LIVE = ROOT / "studio" / "data" / "project.json"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"
OLD_PDF = ROOT / "Esperimenti" / "tg_scale_12" / "job" / "Oracolo_TG_SCALE_12.pdf"
SHA_PACK = "7ad262fc3d4d0419fc726dd3a9afb2ce586be1200896b7b7d883e6c6f3da4981"
SHA_CORPUS = "90d7ed4db56619b824c6914992a36871a3958ee4295b26ac5aad671c7ca5ae19"
BAD_OBJECT = "i ricordi di un conflitto."
STRUCTURE = {"A": "D", "B": "T", "C": "NP_V_A_INF", "D": "N", "E": "N", "F": "NP_V_A_INF"}
WORD = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+")


def _canon(text: str) -> str:
    return " ".join(str(text or "").casefold().replace("’", "'").replace("‘", "'").split())


def _bare(text: str) -> str:
    return _canon(text).rstrip(".,;:!?")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _strings(node, found: set[str]) -> None:
    if isinstance(node, str):
        found.add(_bare(node))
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
                full.add(_bare(value))
            elif key in {"parts", "alternative_cuts", "alternative_parts"}:
                _strings(value, parts)
            else:
                _harvest(value, full, parts)
    elif isinstance(node, list):
        for item in node:
            _harvest(item, full, parts)


def _good(row: dict, sense: str = "") -> bool:
    editorial = row.get("editorial") or []
    return (
        row["formal"] == "FORMAL_PASS"
        and row["semantic"] == "SEMANTIC_TYPED_PASS"
        and (not sense or row.get("sense_id") == sense)
        and row.get("printable") is False
        and "EDITORIAL_REVIEW" in editorial
        and "EDITORIAL_CLEAR" not in editorial
    )


def _domain(families) -> tuple[int, list]:
    bad = []
    ok = 0
    for door in families:
        kind = STRUCTURE.get(door["letter"])
        banks = [[text for text in bank if text] for bank in door.get("banks") or []]
        if not kind or len(banks) != 3 or not all(banks):
            continue
        for combo in itertools.product(*banks):
            row = judge(*combo, kind)
            if _good(row):
                ok += 1
            else:
                bad.append({
                    "door": door["letter"], "formal": row["formal"], "semantic": row["semantic"],
                    "sense": row.get("sense_id"), "text": " ".join(combo),
                })
    return ok, bad


def _candidate(pack: dict) -> None:
    data = json.loads(OFFICIAL.read_text(encoding="utf-8"))
    data["version"] = "tg-scale-13-candidate"
    data["contracts"].append({
        "id": "relazione_cooperazione",
        "family": "nominale",
        "structure": "N",
        "provenance": "proposta: un comportamento rispettoso puo' sostenere un legame",
        "senses": [{
            "id": "favorire_legame",
            "form": "np_semplice",
            "subject": [item["lemma_proposto"] for item in pack["banks"]["subject"]],
            "predicate": [item["lemma_proposto"] for item in pack["banks"]["predicate"]],
            "object": [item["lemma_proposto"] for item in pack["banks"]["object"]],
        }],
    })
    CANDIDATE.parent.mkdir(parents=True, exist_ok=True)
    CANDIDATE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _corrected(families: list) -> tuple[list, str]:
    book = json.loads(json.dumps(families))
    removed = ""
    for door in book:
        if door["letter"] != "D":
            continue
        kept = []
        for text in door["banks"][2]:
            if text == BAD_OBJECT:
                removed = text
            else:
                kept.append(text)
        door["banks"][2] = kept
    return book, removed


def main() -> int:
    tracemalloc.start()
    started = time.perf_counter()
    (OUT / "evidence").mkdir(parents=True, exist_ok=True)
    live_before = _sha(LIVE)
    old_pdf = _sha(OLD_PDF)
    official_before = OFFICIAL.read_text(encoding="utf-8")
    families = json.loads(FAMILIES.read_text(encoding="utf-8"))
    before_ok, before_bad = _domain(families)
    book, removed = _corrected(families)
    same = {
        row["letter"]: row["banks"] for row in book if row["letter"] != "D"
    } == {row["letter"]: row["banks"] for row in families if row["letter"] != "D"}
    after_ok, after_bad = _domain(book)
    lost, lost_good = [], []
    for door in families:
        if door["letter"] != "D":
            continue
        for combo in itertools.product(*door["banks"]):
            if combo[2] != BAD_OBJECT:
                continue
            row = judge(*combo, "N")
            target = lost_good if _good(row) else lost
            target.append({"formal": row["formal"], "semantic": row["semantic"], "text": " ".join(combo)})
    with zipfile.ZipFile(PACK) as bundle:
        raw = bundle.read("TRACEGEN_PACK_011_CASELLARIO.json")
        pack = json.loads(raw)
        readme = bundle.read("LEGGIMI_MANDATO_TG_SCALE_13.md").decode("utf-8")
    _candidate(pack)
    contract_source(str(CANDIDATE))
    subjects, verbs, objects = pack["banks"]["subject"], pack["banks"]["predicate"], pack["banks"]["object"]
    pieces = subjects + verbs + objects
    proof = OUT / "evidence" / "CELLE.jsonl"
    bad, seen = [], set()
    ok = 0
    with proof.open("w", encoding="utf-8") as handle:
        for subject, verb, obj in itertools.product(subjects, verbs, objects):
            row = judge(subject["text"], verb["text"], obj["text"], "N")
            passed = (
                _good(row, "favorire_legame") and row.get("agreement") == "PASS"
                and row.get("contract_id") == "relazione_cooperazione"
            )
            ok += int(passed)
            sentence = _bare(" ".join((subject["text"], verb["text"], obj["text"])))
            seen.add(sentence)
            record = {
                "s": subject["id"], "v": verb["id"], "o": obj["id"],
                "formal": row["formal"], "semantic": row["semantic"], "agreement": row.get("agreement"),
                "sense": row.get("sense_id"), "reasons": row.get("formal_reasons"), "printable": row.get("printable"),
            }
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            if not passed:
                bad.append({**record, "object": obj["text"]})
    holes = sorted({row["o"] for row in bad})
    full, parts = set(), set()
    with zipfile.ZipFile(CORPUS) as bundle:
        for name in bundle.namelist():
            if name.endswith(".json"):
                _harvest(json.loads(bundle.read(name)), full, parts)
    piece_set = {_bare(item["text"]) for item in pieces}
    reuse = sorted(item["text"] for item in pieces if _bare(item["text"]) in parts)
    old_pieces = {_bare(text) for door in families for bank in door["banks"] for text in bank if text}
    old_sentences = {
        _bare(" ".join(combo))
        for door in families if door["letter"] in STRUCTURE
        for combo in itertools.product(*[[text for text in bank if text] for bank in door["banks"]])
    }
    collisions = sorted(piece_set & old_pieces)
    sentence_collisions = sorted(seen & old_sentences)
    whole = sorted(seen & full)
    witnesses = json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]
    contract_source("")
    missed = [
        row["id"] for row in witnesses
        if property_result(judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"]), row) != row["expected"]
    ]
    contract_source(str(CANDIDATE))
    samples = {
        "gentile": judge("Un saluto gentile", "può favorire", "la fiducia comune.", "N"),
        "chiara": judge("Una risposta chiara", "può sostenere", "un dialogo sereno.", "N"),
        "ostile": judge("Una risposta ostile", "può rafforzare", "la fiducia reciproca.", "N"),
        "insulto": judge("Un insulto deliberato", "può rafforzare", "la fiducia reciproca.", "N"),
        "visita": judge("Una visita concordata", "può rafforzare", "l’autonomia personale.", "N"),
        "correzione": judge("Una correzione discreta", "può favorire", "una serenità condivisa.", "N"),
        "saluto_riconciliazione": judge("Un saluto cordiale", "può favorire", "una riconciliazione possibile.", "N"),
    }
    contract_source("")
    banks = [[item["text"] for item in group] for group in (subjects, verbs, objects)]
    layout = {
        "subject": text_fit(banks[0]), "predicate": text_fit(banks[1]),
        "object": text_fit(banks[2]), "choice": choice_fit(30),
    }
    flags_ok = all(not item["human_approved"] and not item["production_allowed"] for item in pieces)
    rights_ok = all(item["rights_state"] == "DECLARED_NOT_VERIFIED" for item in pieces)
    origin_ok = all(item["origin_pack"] == "TRACEGEN_PACK_011" for item in pieces)
    baseline_ok = (
        removed == BAD_OBJECT and same and not after_bad and after_ok == before_ok - len(lost_good)
        and len(lost) == 3 and len(lost_good) == 6
        and all("ricordi" in row["text"] and row["semantic"] == "SEMANTIC_FAIL" for row in lost)
    )
    cube_ok = ok == 3600 and not bad and len(seen) == 3600 and len(piece_set) == 64
    engine_ok = (
        _sha(PACK) == SHA_PACK and _sha(CORPUS) == SHA_CORPUS
        and not missed and len(witnesses) == 38 and "FINE MANDATO TG-SCALE-13" in readme
    )
    pack_ok = flags_ok and rights_ok and origin_ok and not collisions and not sentence_collisions and not whole
    safe = engine_ok and pack_ok and samples["insulto"]["semantic"] != "SEMANTIC_TYPED_PASS"
    current, peak = tracemalloc.get_traced_memory()
    report = {
        "schema": "tracegen_tg_scale_13_report_v1",
        "status": "HOLE", "baseline_ok": baseline_ok, "cube_ok": cube_ok,
        "before_typed": before_ok, "before_bad": before_bad, "after_typed": after_ok, "after_bad": after_bad,
        "removed_object": removed, "rejected_cells": lost, "lost_positive_cells": lost_good,
        "new_ok": ok, "holes": holes, "bad_n": len(bad), "bad_sample": bad[:8],
        "distinct_sentences": len(seen), "distinct_fragments": len(piece_set),
        "fragment_collisions": collisions, "sentence_collisions": sentence_collisions,
        "whole_thought_collisions": whole, "historical_part_reuse": reuse,
        "witnesses_missed": missed, "samples": {key: row.get("semantic") for key, row in samples.items()},
        "hostile_limit": samples["ostile"].get("sense_id") == "favorire_legame",
        "layout": layout, "origin": "TRACEGEN_PACK_011", "json_sha256": hashlib.sha256(raw).hexdigest(),
        "seconds": round(time.perf_counter() - started, 2), "ram_peak_mb": round(peak / 1048576, 1),
        "admitted": 0, "published": False, "live_unchanged": _sha(LIVE) == live_before,
        "previous_pdf_unchanged": _sha(OLD_PDF) == old_pdf,
        "limit": "Empatia non e' nel dizionario locale: la testa resta maggiore e il sintagma non si chiude. Un aggettivo ostile, se concorda, non e' distinto dal motore.",
    }
    if baseline_ok and safe and cube_ok and all(item.get("ok") for item in layout.values()):
        promoted = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        promoted["version"] = "tg-scale-13-1"
        OFFICIAL.write_text(json.dumps(promoted, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        contract_source("")
        check = sum(_good(judge(*combo, "N"), "favorire_legame") for combo in itertools.product(*banks))
        if check != 3600 or load_contracts()["version"] != "tg-scale-13-1":
            OFFICIAL.write_text(official_before, encoding="utf-8")
            contract_source("")
        else:
            place_door(book, "G", banks)
            report["status"] = "PASS"
    elif not baseline_ok:
        report["status"] = "BASELINE_FAIL"
    if report["status"] in {"PASS", "HOLE"} and baseline_ok and engine_ok:
        cover = "CASELLARIO · 7 porte" if report["status"] == "PASS" else "CASELLARIO · 6 porte"
        footer = "Prova TG-SCALE-13. Nessuna approvazione umana. Non e' la versione ufficiale."
        made = render(OUT / "job", book, cover, footer, pdf_name="Oracolo_TG_SCALE_13.pdf", title="L’Oracolo delle tracce — TG-SCALE-13")
        if not made.get("ok"):
            report["status"] = "LAYOUT_STOP"
            report["render"] = made
        else:
            pdf = Path(made["pdf"])
            counts = density(book)
            snapshot = {
                "schema": "tracegen_tg_scale_13_snapshot_v1",
                "snapshot_id": hashlib.sha256(_sha(pdf).encode()).hexdigest()[:32],
                "mode": "TG_SCALE_13_CASELLARIO" if report["status"] == "PASS" else "TG_SCALE_13_BASELINE_CORRETTA",
                "footer": footer, "diagnostic": True, "production_allowed": False,
                "certified": False, "current": False, "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
                "rules_version": load_contracts()["version"], "input_sha256": _sha(PACK),
                "pdf_sha256": _sha(pdf), "source_state": "RAW_READ",
                "removed_object": removed, "added_door": "G" if report["status"] == "PASS" else "",
            }
            (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_13.pdf")
            report["published"] = True
            report["pdf_sha256"] = snapshot["pdf_sha256"]
            report["counts"] = {key: value for key, value in counts.items() if key != "forms_per_page"}
            report["populated_pages"] = [value for value in counts["forms_per_page"] if value]
            report["words_per_door"] = {
                door["letter"]: sum(len(WORD.findall(part)) for bank in door["banks"] for part in bank)
                for door in book
            }
    if OFFICIAL.read_text(encoding="utf-8") != official_before and report["status"] != "PASS":
        OFFICIAL.write_text(official_before, encoding="utf-8")
        contract_source("")
    (OUT / "evidence" / "SCALE13_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        key: report[key] for key in (
            "status", "baseline_ok", "cube_ok", "before_typed", "after_typed", "new_ok", "holes", "published", "seconds", "ram_peak_mb",
        )
    }, ensure_ascii=False))
    tracemalloc.stop()
    return 0 if report["published"] and baseline_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
