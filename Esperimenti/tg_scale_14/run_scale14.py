"""TG-SCALE-14. Sostituisce un solo oggetto e stampa la porta G solo se il cubo e' pieno."""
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

from studio.services.oracle_porte_verify import _flex, _morph, _tokens, judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.porte_constituent import closed_complement
from studio.services.porte_contract import contract_source, head_lemma, load_contracts
from studio.services.porte_traits import agreement_state, property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_14"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACK = ARCHIVE / "TRACEGEN_TG_SCALE_13_PACK_011_CASELLARIO.zip"
PATCH = ARCHIVE / "TRACEGEN_TG_SCALE_14_PATCH_P011_O25.zip"
CORPUS = ARCHIVE / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_13" / "job" / "families.json"
BASE = ROOT / "Esperimenti" / "tg_scale_13" / "staging" / "semantic_contracts_candidate.json"
CANDIDATE = OUT / "staging" / "semantic_contracts_candidate.json"
OFFICIAL = ROOT / "studio" / "services" / "semantic_contracts.json"
ACTIVE = ROOT / "Esperimenti" / "active_diagnostic.json"
LIVE = ROOT / "studio" / "data" / "project.json"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"
OLD_PDF = ROOT / "Esperimenti" / "tg_scale_13" / "job" / "Oracolo_TG_SCALE_13.pdf"
SHA_PACK = "7ad262fc3d4d0419fc726dd3a9afb2ce586be1200896b7b7d883e6c6f3da4981"
SHA_JSON = "3160450002920a1e582c5d1b515e18c9c18df22495888f8912eb7d09d3a20d23"
SHA_PATCH = "2236b4ff2d1c3c5c3e88a895598fe9083699f8ec1675b29def6eb1b044d58f3c"
SHA_CORPUS = "90d7ed4db56619b824c6914992a36871a3958ee4295b26ac5aad671c7ca5ae19"
STRUCTURE = {"A": "D", "B": "T", "C": "NP_V_A_INF", "D": "N", "E": "N", "F": "NP_V_A_INF", "G": "N"}
WORD = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+")


def _bare(text: str) -> str:
    return " ".join(str(text or "").casefold().replace("’", "'").replace("‘", "'").split()).rstrip(".,;:!?")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _good(row: dict, sense: str = "") -> bool:
    editorial = row.get("editorial") or []
    return (
        row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS"
        and (not sense or row.get("sense_id") == sense) and row.get("printable") is False
        and "EDITORIAL_REVIEW" in editorial and "EDITORIAL_CLEAR" not in editorial
    )


def _walk(families) -> list[dict]:
    found = []
    for door in families:
        kind = STRUCTURE.get(door["letter"])
        banks = [[text for text in bank if text] for bank in door.get("banks") or []]
        if not kind or len(banks) != 3 or not all(banks):
            continue
        for combo in itertools.product(*banks):
            row = judge(*combo, kind)
            row["door"] = door["letter"]
            row["text"] = " ".join(combo)
            found.append(row)
    return found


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


def _patch(pack: dict, change: dict) -> dict:
    book = json.loads(json.dumps(pack))
    hit = [item for item in book["banks"]["object"] if item["id"] == "P011-O25"]
    if len(hit) != 1:
        raise SystemExit("oggetto P011-O25 assente")
    item = hit[0]
    if item["text"] != change["expected_old_text"] or item["lemma_proposto"] != change["expected_old_lemma"]:
        raise SystemExit("testo o lemma precedente diverso")
    item["text"] = change["text"]
    item["lemma_proposto"] = change["lemma_proposto"]
    item["principio"] = change["principio"]
    item["patch_id"] = "PATCH_P011_O25"
    item["replaces"] = change["expected_old_text"]
    return book


def main() -> int:
    tracemalloc.start()
    started = time.perf_counter()
    (OUT / "evidence").mkdir(parents=True, exist_ok=True)
    official_before = OFFICIAL.read_text(encoding="utf-8")
    pointer_before = ACTIVE.read_bytes()
    published = False
    report: dict = {"schema": "tracegen_tg_scale_14_report_v1", "status": "HOLE", "published": False}
    try:
        report.update(_measure(official_before, started))
        published = bool(report.get("published"))
    finally:
        if not published:
            OFFICIAL.write_text(official_before, encoding="utf-8")
            ACTIVE.write_bytes(pointer_before)
            contract_source("")
        tracemalloc.stop()
    (OUT / "evidence" / "SCALE14_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report.get(key) for key in ("status", "baseline_typed", "new_ok", "old_kept", "replaced_ok", "published")}, ensure_ascii=False))
    return 0 if report.get("published") else 1


def _measure(official_before: str, started: float) -> dict:
    live_before = _sha(LIVE)
    old_pdf = _sha(OLD_PDF)
    families_sha = _sha(FAMILIES)
    families = json.loads(FAMILIES.read_text(encoding="utf-8"))
    door_d = next(door for door in families if door["letter"] == "D")
    counts = density(families)
    base_rows = _walk(families)
    base_senses = {(row["door"], row["text"]): row.get("sense_id") for row in base_rows}
    base_ok = sum(_good(row) for row in base_rows)
    with zipfile.ZipFile(PACK) as bundle:
        raw = bundle.read("TRACEGEN_PACK_011_CASELLARIO.json")
        pack = json.loads(raw)
    with zipfile.ZipFile(PATCH) as bundle:
        change = json.loads(bundle.read("PATCH_P011_O25.json"))["replacement"]
        readme = bundle.read("LEGGIMI_MANDATO_TG_SCALE_14.md").decode("utf-8")
    patched = _patch(pack, change)
    tokens = _tokens(change["text"])
    preflight = {
        "noun": any(row.get("upos") == "NOUN" for row in _morph("sensibilità")),
        "closed": closed_complement(tokens, _morph, _flex),
        "agreement": agreement_state(tokens, _morph),
        "head": head_lemma(tokens, _morph),
    }
    others = [
        left == right for left, right in zip(pack["banks"]["subject"] + pack["banks"]["predicate"], patched["banks"]["subject"] + patched["banks"]["predicate"])
    ]
    for left, right in zip(pack["banks"]["object"], patched["banks"]["object"]):
        if left["id"] == "P011-O25":
            continue
        others.append(left == right)
    candidate = json.loads(BASE.read_text(encoding="utf-8"))
    sense = candidate["contracts"][-1]["senses"][0]
    objects = sense["object"]
    replaced = objects.count("empatia") == 1 and "sensibilità" not in objects
    objects[objects.index("empatia")] = "sensibilità"
    candidate["version"] = "tg-scale-14-candidate"
    CANDIDATE.parent.mkdir(parents=True, exist_ok=True)
    CANDIDATE.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contract_source(str(CANDIDATE))
    shifted = [row for row in _walk(families) if base_senses[(row["door"], row["text"])] != row.get("sense_id") or not _good(row)]
    subjects, verbs, objs = patched["banks"]["subject"], patched["banks"]["predicate"], patched["banks"]["object"]
    pieces = subjects + verbs + objs
    proof = OUT / "evidence" / "CELLE.jsonl"
    bad, seen = [], set()
    kept = replaced_ok = 0
    with proof.open("w", encoding="utf-8") as handle:
        for subject, verb, obj in itertools.product(subjects, verbs, objs):
            row = judge(subject["text"], verb["text"], obj["text"], "N")
            passed = _good(row, "favorire_legame") and row.get("agreement") == "PASS" and row.get("contract_id") == "relazione_cooperazione"
            kept += int(passed and obj["id"] != "P011-O25")
            replaced_ok += int(passed and obj["id"] == "P011-O25")
            seen.add(_bare(" ".join((subject["text"], verb["text"], obj["text"]))))
            record = {"s": subject["id"], "v": verb["id"], "o": obj["id"], "formal": row["formal"], "semantic": row["semantic"], "agreement": row.get("agreement"), "sense": row.get("sense_id"), "printable": row.get("printable")}
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            if not passed:
                bad.append(record)
    full, parts = set(), set()
    with zipfile.ZipFile(CORPUS) as bundle:
        for name in bundle.namelist():
            if name.endswith(".json"):
                _harvest(json.loads(bundle.read(name)), full, parts)
    piece_set = {_bare(item["text"]) for item in pieces}
    old_pieces = {_bare(text) for door in families for bank in door["banks"] for text in bank if text}
    old_sentences = {_bare(" ".join(combo)) for door in families if door["letter"] in STRUCTURE and door["letter"] != "G" for combo in itertools.product(*[[text for text in bank if text] for bank in door["banks"]])}
    lemmas = {role: {item["lemma_proposto"] for item in patched["banks"][role]} for role in ("subject", "object")}
    contract_source("")
    witnesses = json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]
    missed = [row["id"] for row in witnesses if property_result(judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"]), row) != row["expected"]]
    contract_source(str(CANDIDATE))
    samples = {
        "gentile": judge("Un saluto gentile", "può favorire", "la fiducia comune.", "N"),
        "chiara": judge("Una risposta chiara", "può sostenere", "un dialogo sereno.", "N"),
        "ostile": judge("Una risposta ostile", "può rafforzare", "la fiducia reciproca.", "N"),
        "insulto": judge("Un insulto deliberato", "può rafforzare", "la fiducia reciproca.", "N"),
        "visita": judge("Una visita concordata", "può rafforzare", "l’autonomia personale.", "N"),
        "correzione": judge("Una correzione discreta", "può favorire", "una serenità condivisa.", "N"),
        "riconciliazione": judge("Un saluto cordiale", "può favorire", "una riconciliazione possibile.", "N"),
        "nuova": judge("Un ascolto paziente", "può promuovere", "una maggiore sensibilità.", "N"),
    }
    banks = [[item["text"] for item in group] for group in (subjects, verbs, objs)]
    layout = {"subject": text_fit(banks[0]), "predicate": text_fit(banks[1]), "object": text_fit(banks[2]), "choice": choice_fit(30)}
    flags = all(not item["human_approved"] and not item["production_allowed"] and item["origin_pack"] == "TRACEGEN_PACK_011" and item["rights_state"] == "DECLARED_NOT_VERIFIED" for item in pieces)
    baseline_ok = (
        base_ok == 8272 and not any(not _good(row) for row in base_rows)
        and [len(bank) for bank in door_d["banks"]] == [3, 3, 2]
        and counts["words_printed"] == 517 and counts["distinct_fragments"] == 154
        and not shifted and families_sha == _sha(FAMILIES)
    )
    cube_ok = kept == 3480 and replaced_ok == 120 and not bad and len(seen) == 3600 and len(piece_set) == 64
    safe = (
        _sha(PACK) == SHA_PACK and hashlib.sha256(raw).hexdigest() == SHA_JSON and _sha(PATCH) == SHA_PATCH
        and _sha(CORPUS) == SHA_CORPUS and preflight == {"noun": True, "closed": True, "agreement": "PASS", "head": "sensibilità"}
        and all(others) and replaced and flags and not missed and len(witnesses) == 38
        and not (piece_set & old_pieces) and not (seen & old_sentences) and not (seen & full)
        and not (lemmas["subject"] & lemmas["object"]) and "FINE MANDATO TG-SCALE-14" in readme
        and samples["insulto"]["semantic"] != "SEMANTIC_TYPED_PASS"
        and samples["gentile"]["sense_id"] == "favorire_legame" and samples["nuova"]["sense_id"] == "favorire_legame"
        and all(item.get("ok") for item in layout.values()) and load_contracts()["version"] == "tg-scale-14-candidate"
    )
    report = {
        "status": "HOLE", "baseline_ok": baseline_ok, "cube_ok": cube_ok, "baseline_typed": base_ok,
        "new_ok": kept + replaced_ok, "old_kept": kept, "replaced_ok": replaced_ok, "bad_n": len(bad), "bad": bad[:8],
        "preflight": preflight, "samples": {key: row.get("semantic") for key, row in samples.items()},
        "hostile_limit": samples["ostile"].get("sense_id") == "favorire_legame",
        "historical_part_reuse": sorted(item["text"] for item in pieces if _bare(item["text"]) in parts),
        "subject_object_overlap": sorted(lemmas["subject"] & lemmas["object"]),
        "layout": layout, "published": False, "admitted": 0,
        "live_unchanged": _sha(LIVE) == live_before, "previous_pdf_unchanged": _sha(OLD_PDF) == old_pdf,
    }
    if not (baseline_ok and cube_ok and safe):
        _finish(report, started)
        return report
    promoted = json.loads(CANDIDATE.read_text(encoding="utf-8"))
    promoted["version"] = "tg-scale-14-1"
    promoted["note"] = "La settima porta misura un legame possibile. I quattro verbi non sono quattro idee. Il senso non certifica il valore letterario."
    OFFICIAL.write_text(json.dumps(promoted, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contract_source("")
    book = json.loads(json.dumps(families))
    before = {row["letter"]: row["banks"] for row in book if row["letter"] != "G"}
    place_door(book, "G", banks)
    after = {row["letter"]: row["banks"] for row in book if row["letter"] != "G"}
    final = _walk(book)
    final_ok = sum(_good(row) for row in final)
    stable = all(base_senses[(row["door"], row["text"])] == row.get("sense_id") for row in final if row["door"] != "G")
    new_sense = all(row.get("sense_id") == "favorire_legame" and row.get("agreement") == "PASS" for row in final if row["door"] == "G")
    if after != before or final_ok != 11872 or not stable or not new_sense or load_contracts()["version"] != "tg-scale-14-1":
        OFFICIAL.write_text(official_before, encoding="utf-8")
        contract_source("")
        report["status"] = "ROLLBACK"
        report["final_typed"] = final_ok
        _finish(report, started)
        return report
    made = render(OUT / "job", book, "CASELLARIO · 7 porte", "Prova TG-SCALE-14. Nessuna approvazione umana. Non e' la versione ufficiale.", pdf_name="Oracolo_TG_SCALE_14.pdf", title="L’Oracolo delle tracce — TG-SCALE-14")
    if not made.get("ok") or _sha(OLD_PDF) != old_pdf or _sha(LIVE) != live_before:
        OFFICIAL.write_text(official_before, encoding="utf-8")
        contract_source("")
        report["status"] = "LAYOUT_STOP"
        report["render"] = {key: made.get(key) for key in ("ok", "reason")}
        _finish(report, started)
        return report
    pdf = Path(made["pdf"])
    measured = density(book)
    snapshot = {
        "schema": "tracegen_tg_scale_14_snapshot_v1",
        "snapshot_id": hashlib.sha256(_sha(pdf).encode()).hexdigest()[:32],
        "mode": "TG_SCALE_14_CASELLARIO",
        "footer": "Prova TG-SCALE-14. Nessuna approvazione umana. Non e' la versione ufficiale.",
        "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
        "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
        "rules_version": "tg-scale-14-1", "input_sha256": _sha(PATCH), "pdf_sha256": _sha(pdf),
        "source_state": "RAW_READ", "added_door": "G", "rectangle": [30, 4, 30],
    }
    (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_14.pdf")
    report["status"] = "PASS"
    report["published"] = True
    report["final_typed"] = final_ok
    report["pdf_sha256"] = snapshot["pdf_sha256"]
    report["counts"] = {key: value for key, value in measured.items() if key != "forms_per_page"}
    report["populated_pages"] = [value for value in measured["forms_per_page"] if value]
    report["words_per_door"] = {door["letter"]: sum(len(WORD.findall(part)) for bank in door["banks"] for part in bank) for door in book}
    report["intent_paths"] = {"consiglio": 1000, "riflessione": final_ok - 1000}
    _finish(report, started)
    return report


def _finish(report: dict, started: float) -> None:
    current, peak = tracemalloc.get_traced_memory()
    report["seconds"] = round(time.perf_counter() - started, 2)
    report["ram_peak_mb"] = round(peak / 1048576, 1)
    del current


if __name__ == "__main__":
    raise SystemExit(main())
