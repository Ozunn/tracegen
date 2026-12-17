"""TG-SCALE-16. Nove porte in un solo lotto. Una porta bucata non blocca le altre."""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
import time
import tracemalloc
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from scale16_measure import (  # noqa: E402
    ADVICE, NEGATIVES, cause_of, fingerprint, fit_banks, lemma_of, sample_cube, shrink, _good,
)
from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import contract_source, load_contracts
from studio.services.porte_traits import property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_16"
PACK = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_TG_SCALE_16_PACK_013_MULTI_PORTA.zip"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_15" / "job" / "families.json"
OFFICIAL = ROOT / "studio" / "services" / "semantic_contracts.json"
EXTRA = ROOT / "studio" / "services" / "contracts"
ACTIVE = ROOT / "Esperimenti" / "active_diagnostic.json"
LIVE = ROOT / "studio" / "data" / "project.json"
OLD_PDF = ROOT / "Esperimenti" / "tg_scale_15" / "job" / "Oracolo_TG_SCALE_15.pdf"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"
PRIOR = ROOT / "Esperimenti" / "tg_scale_15" / "PACK_REQUEST_NEXT.json"
SHA_PACK = "f66392aae3b4ee2443b2fa9f66c910cadbe821f1d8bbfbf284a3a5c8e8055e48"
SHA_LIVE = "d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd"
SHA_PDF = "69d1f688ba365e8027864705535abea6c567babdeba357d477a9a74d64a94aec"
SHA_BASE = "46939f09d47fdb1f4391c30ccd8d6f1f052582a8c2069c4c4d4d39e23effb5e2"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    tracemalloc.start()
    started = time.perf_counter()
    (OUT / "evidence").mkdir(parents=True, exist_ok=True)
    official_before = OFFICIAL.read_text(encoding="utf-8")
    pointer_before = ACTIVE.read_bytes()
    published = False
    report: dict = {"schema": "tracegen_tg_scale_16_report_v1", "status": "HOLE", "published": False}
    try:
        report.update(_measure(official_before, started))
        published = bool(report.get("published"))
    finally:
        if not published:
            OFFICIAL.write_text(official_before, encoding="utf-8")
            ACTIVE.write_bytes(pointer_before)
            for path in EXTRA.glob("tg16_*.json"):
                path.unlink()
        contract_source("")
        tracemalloc.stop()
    (OUT / "evidence" / "SCALE16_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report.get(key) for key in ("status", "baseline_sha", "published_doors", "published", "words_per_text_page")}, ensure_ascii=False))
    return 0 if report.get("baseline_sha") == SHA_BASE else 1


def _stop(report: dict, holes: list, results: list, started: float) -> dict:
    _request(holes, results, report)
    _finish(report, started)
    return report


def _measure(official_before: str, started: float) -> dict:
    live, old_pdf = _sha(LIVE), _sha(OLD_PDF)
    families = json.loads(FAMILIES.read_text(encoding="utf-8"))
    base_sha, base_typed, old_sentences = fingerprint(families)
    with zipfile.ZipFile(PACK) as bundle:
        readme = bundle.read("LEGGIMI_MANDATO_TG_SCALE_16.md").decode("utf-8")
        index = json.loads(bundle.read("INDEX.json"))
        doors = []
        for item in index["doors"]:
            raw = bundle.read(item["path"])
            if hashlib.sha256(raw).hexdigest() != item["sha256"]:
                return {"status": "PACK_FAIL", "baseline_sha": base_sha, "published": False}
            doors.append(json.loads(raw))
    guards = (
        base_sha == SHA_BASE and base_typed == 81703 and _sha(PACK) == SHA_PACK
        and live == SHA_LIVE and old_pdf == SHA_PDF and "FINE MANDATO TG-SCALE-16" in readme
    )
    if not guards:
        return {"status": "BASELINE_FAIL", "baseline_sha": base_sha, "baseline_typed": base_typed, "published": False}
    holes, esclusi, prepared = _prepare(doors, families)
    _stage(prepared)
    shifted, _, _ = fingerprint(families)
    probes, blocked = _probes()
    results, book, staged = _doors(prepared, shifted, blocked, old_sentences, holes, families)
    (OUT / "evidence" / "ESCLUSI.json").write_text(json.dumps(esclusi, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _fails(results)
    passed = [row for row in results if row["status"] in {"FULL_BANKS", "RECTANGLE_PARTIAL"}]
    witnesses = json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]
    missed = [row["id"] for row in witnesses if property_result(judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"]), row) != row["expected"]]
    report = {
        "status": "PARTIAL" if passed else "HOLE", "baseline_sha": base_sha, "shifted": shifted != SHA_BASE,
        "doors": results, "published_doors": [row["door"] for row in passed], "holes_n": len(holes),
        "probes": probes, "witnesses_missed": missed, "published": False, "admitted": 0,
        "live_unchanged": _sha(LIVE) == live, "previous_pdf_unchanged": _sha(OLD_PDF) == old_pdf,
    }
    if shifted != SHA_BASE or missed or not passed or _sha(OLD_PDF) != old_pdf:
        return _stop(report, holes, results, started)
    _promote(official_before, staged, report)
    contract_source("")
    if load_contracts()["version"] != "tg-scale-16-1" or fingerprint(families)[0] != SHA_BASE:
        report["status"] = "ROLLBACK"
        return _stop(report, holes, results, started)
    confirmed = _confirm(staged, book)
    report["published_doors"] = confirmed
    if not confirmed:
        report["status"] = "ROLLBACK"
        return _stop(report, holes, results, started)
    made = render(
        OUT / "job", book, f"CASELLARIO · {15 + len(confirmed)} porte",
        "Prova TG-SCALE-16. Nessuna approvazione umana. Non e' la versione ufficiale.",
        pdf_name="Oracolo_TG_SCALE_16.pdf", title="L’Oracolo delle tracce — TG-SCALE-16",
    )
    if not made.get("ok") or _sha(OLD_PDF) != old_pdf or _sha(LIVE) != live:
        report["status"] = "LAYOUT_STOP"
        report["render"] = made.get("detail", "")
        return _stop(report, holes, results, started)
    _publish(report, book, made, confirmed, live)
    _request(holes, results, report)
    _finish(report, started)
    return report


def _prepare(doors: list, families: list) -> tuple[list, list, list]:
    holes, esclusi, prepared = [], [], []
    seen = {str(text).casefold() for door in families for bank in door.get("banks") or [] for text in bank}
    for data in doors:
        proposal = data["contract_proposal"]["senses"][0]
        proposed = {key: {str(item).casefold() for item in proposal.get(key) or []} for key in ("subject", "predicate")}
        roles = list(data["role_order"])
        kept: dict[str, list] = {}
        for role in roles:
            kept[role] = []
            for item in data["banks"][role]:
                cause = cause_of(item, role, data["structure"], proposed)
                if not cause and item["text"].casefold() in seen:
                    cause = "duplicato"
                if cause:
                    hole = {"door": data["door_candidate"], "id": item["id"], "role": role, "cause": cause, "lemma": lemma_of(item, role)}
                    holes.append(hole)
                    esclusi.append({**hole, "text": item["text"]})
                    continue
                row = dict(item)
                row["lemma_misurato"] = lemma_of(item, role)
                row["role"] = role
                kept[role].append(row)
        sizes = [len(kept[role]) for role in roles]
        prepared.append({"data": data, "kept": kept, "roles": roles, "sizes": sizes, "wide": all(size >= 10 for size in sizes), "sense": proposal["id"]})
    return holes, esclusi, prepared


def _stage(prepared: list) -> None:
    candidate = load_contracts()
    candidate["version"] = "tg-scale-16-candidate"
    blocks = []
    for item in prepared:
        if not item["wide"]:
            continue
        data, kept = item["data"], item["kept"]
        verbal = kept.get("predicate", kept.get("predication", kept.get("command", [])))
        sense = {"id": item["sense"], "predicate": sorted({row["lemma_misurato"] for row in verbal})}
        if "subject" in kept:
            sense["subject"] = sorted({row["lemma_misurato"] for row in kept["subject"]})
        if data["structure"] == "T":
            sense["form"] = "predicazione"
        blocks.append({"id": data["contract_id"], "family": data["contract_proposal"]["family"], "structure": data["structure"], "provenance": "misura TG-SCALE-16, non approvazione", "senses": [sense]})
    blocks.sort(key=lambda row: row["id"])
    candidate["contracts"] = list(candidate["contracts"]) + blocks
    staging = OUT / "staging" / "semantic_contracts_candidate.json"
    staging.parent.mkdir(parents=True, exist_ok=True)
    staging.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contract_source(str(staging))


def _probes() -> tuple[dict, set[str]]:
    probes, blocked = {}, set()
    for structure, rows in NEGATIVES.items():
        bad = [list(row) for row in rows if judge(*row, structure)["formal"] == "FORMAL_PASS"]
        probes[structure] = {"formal_pass_negatives": bad}
        if bad:
            blocked.add(structure)
    return probes, blocked


def _doors(prepared, shifted, blocked, old_sentences, holes, families):
    results, staged = [], []
    book = json.loads(json.dumps(families))
    for item in prepared:
        data = item["data"]
        print(data["door_candidate"], "preflight", item["sizes"], flush=True)
        if not item["wide"] or shifted != SHA_BASE or data["structure"] in blocked:
            results.append({"door": data["door_candidate"], "status": "QUARANTINE", "sizes": item["sizes"], "wide": item["wide"], "structure": data["structure"]})
            continue
        banks = [item["kept"][role] for role in item["roles"]]
        sample = sample_cube(banks, data["structure"], item["sense"])
        active, removed, fails = shrink(banks, data["structure"], item["sense"], old_sentences)
        original = [len(data["banks"][role]) for role in item["roles"]]
        full = fit_banks(active, removed, holes, data["door_candidate"]) and not fails and all(len(bank) >= 10 for bank in active)
        for fail_id in removed:
            if any(row["id"] == fail_id and row["cause"] == "impaginazione" for row in holes):
                continue
            role = next((bank[0]["role"] for bank in banks if any(row["id"] == fail_id for row in bank)), "")
            holes.append({"door": data["door_candidate"], "id": fail_id, "role": role, "cause": "rettangolo", "lemma": ""})
        status = "FULL_BANKS" if full and not removed and [len(bank) for bank in active] == original else ("RECTANGLE_PARTIAL" if full else "HOLE")
        results.append({
            "door": data["door_candidate"], "title": data["title"], "intent": data["intent"], "structure": data["structure"],
            "status": status, "sizes_before": original, "sizes_after_preflight": item["sizes"], "sizes": [len(bank) for bank in active],
            "removed": removed, "sample_3x3": sample, "fail_n": len(fails), "fail_sample": fails[:12],
        })
        if full:
            staged.append((item, active))
            place_door(book, data["door_candidate"], [[row["text"] for row in bank] for bank in active])
    return results, book, staged


def _fails(results: list) -> None:
    path = OUT / "evidence" / "CELL_FAILS.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for row in results:
            for fail in row.get("fail_sample") or []:
                handle.write(json.dumps({"door": row["door"], **fail}, ensure_ascii=False) + "\n")


def _confirm(staged: list, book: list) -> list[str]:
    confirmed = []
    for item, active in staged:
        banks = [[row["text"] for row in bank] for bank in active]
        total = 1
        for bank in banks:
            total *= len(bank)
        ok = sum(int(_good(judge(*combo, item["data"]["structure"]), item["sense"], item["data"]["structure"])) for combo in itertools.product(*banks))
        if ok == total and total:
            confirmed.append(item["data"]["door_candidate"])
            continue
        place_door(book, item["data"]["door_candidate"], [[], [], []])
        path = EXTRA / f"tg16_{item['data']['contract_id']}.json"
        if path.is_file():
            path.unlink()
    return confirmed


def _publish(report: dict, book: list, made: dict, confirmed: list, live: str) -> None:
    counts = density(book)
    advice = paths = 0
    for door in book:
        banks = [[text for text in bank if text] for bank in door.get("banks") or []]
        if len(banks) != 3 or not all(banks):
            continue
        total = len(banks[0]) * len(banks[1]) * len(banks[2])
        paths += total
        if door["letter"] in ADVICE:
            advice += total
    measures = (
        f"Percorsi tipati {paths} · Frammenti in anteprima {counts['distinct_fragments']}"
        f" · Porte popolate {15 + len(confirmed)}/24 · Parole per pagina di testo {counts['words_per_text_page']}"
        f" · Approvazione definitiva: non avviata (0)"
    )
    pdf = Path(made["pdf"])
    snapshot = {
        "schema": "tracegen_tg_scale_16_snapshot_v1", "snapshot_id": hashlib.sha256(_sha(pdf).encode()).hexdigest()[:32],
        "mode": "TG_SCALE_16", "diagnostic": True, "production_allowed": False, "certified": False,
        "current": False, "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
        "rules_version": "tg-scale-16-1", "input_sha256": _sha(PACK), "pdf_sha256": _sha(pdf),
        "footer": "Prova TG-SCALE-16. Nessuna approvazione umana. Non e' la versione ufficiale.",
        "measures": measures, "added_doors": confirmed,
    }
    (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_16.pdf")
    report["published"] = True
    report["pdf_sha256"] = snapshot["pdf_sha256"]
    report["measures"] = measures
    report["words_per_text_page"] = counts["words_per_text_page"]
    report["advice_paths"] = advice
    report["advice_pct"] = round(100 * advice / paths, 2) if paths else 0
    report["counts"] = {key: value for key, value in counts.items() if key != "forms_per_page"}
    del live


def _promote(official_before: str, staged: list, report: dict) -> None:
    promoted = json.loads(official_before)
    promoted["version"] = "tg-scale-16-1"
    promoted["note"] = "Porte nuove solo se il rettangolo misurato e' pieno. Il senso non certifica il valore letterario."
    OFFICIAL.write_text(json.dumps(promoted, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    EXTRA.mkdir(parents=True, exist_ok=True)
    catalog = json.loads((OUT / "staging" / "semantic_contracts_candidate.json").read_text(encoding="utf-8"))["contracts"]
    for item, _active in staged:
        data = item["data"]
        if data["door_candidate"] not in report["published_doors"]:
            continue
        block = next(row for row in catalog if row["id"] == data["contract_id"])
        (EXTRA / f"tg16_{data['contract_id']}.json").write_text(json.dumps({"contracts": [block]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _request(holes: list, results: list, report: dict) -> None:
    prior = json.loads(PRIOR.read_text(encoding="utf-8"))
    untouched = []
    for row in prior.get("holes") or []:
        item = dict(row)
        item["stato"] = "intatto"
        untouched.append(item)
    payload = {"holes_precedenti_intatti": untouched, "holes_nuovi": holes, "doors": results, "domanda_precedente": prior.get("domanda")}
    (OUT / "PACK_REQUEST_NEXT.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report["holes_precedenti"] = len(untouched)


def _finish(report: dict, started: float) -> None:
    _current, peak = tracemalloc.get_traced_memory()
    report["seconds"] = round(time.perf_counter() - started, 2)
    report["ram_peak_mb"] = round(peak / 1048576, 1)


if __name__ == "__main__":
    raise SystemExit(main())
