"""TG-SCALE-15-R2. Ogni porta nuova si misura da sola. Una porta bucata non blocca le altre."""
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
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import _flex, _morph, _tokens, judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.porte_constituent import (
    closed_circumstance, closed_complement, closed_infinitive, closed_predicate, closed_predication, closed_subject,
)
from studio.services.porte_contract import (
    _verb_number, contract_source, head_lemma, lexical_lemma, load_contracts,
)
from studio.services.porte_traits import agreement_state, property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_15"
PACK = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_TG_SCALE_15_R2_PACK_012_MULTI_PORTA.zip"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_14" / "job" / "families.json"
OFFICIAL = ROOT / "studio" / "services" / "semantic_contracts.json"
EXTRA = ROOT / "studio" / "services" / "contracts"
ACTIVE = ROOT / "Esperimenti" / "active_diagnostic.json"
LIVE = ROOT / "studio" / "data" / "project.json"
OLD_PDF = ROOT / "Esperimenti" / "tg_scale_14" / "job" / "Oracolo_TG_SCALE_14.pdf"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"
SHA_PACK = "ad39f147565430ce4accf99e242ea05da84084806e375b6f0fdfd41e6d954d5e"
OLD = {"A": "D", "B": "T", "C": "NP_V_A_INF", "D": "N", "E": "N", "F": "NP_V_A_INF", "G": "N"}
ROLES = {
    "D": ("circumstance", "predicate", "object"),
    "T": ("circumstance", "subject", "predicate"),
    "N": ("subject", "predicate", "object"),
    "P": ("subject", "predicate", "object"),
    "NP_V_A_INF": ("subject", "predicate", "object"),
}
ORDER = ("H", "J", "K", "L", "M", "N", "P", "Q")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _known(found: str, proposed: set[str]) -> bool:
    return bool(found) and (found in proposed or f"{found}si" in proposed)


def _good(row: dict, sense: str) -> bool:
    editorial = row.get("editorial") or []
    return (
        row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS"
        and row.get("sense_id") == sense and row.get("printable") is False
        and "EDITORIAL_REVIEW" in editorial and "EDITORIAL_CLEAR" not in editorial
    )


def _keep(item: dict, role: str, structure: str, proposed: dict) -> bool:
    tokens = _tokens(item["text"])
    if not item.get("text") or item.get("human_approved") or item.get("production_allowed"):
        return False
    if role == "circumstance":
        return closed_circumstance(tokens, _morph)
    if role == "predicate" and structure == "T":
        return closed_predication(tokens, _morph) and _known(lexical_lemma(tokens, _morph), proposed["predicate"]) and _verb_number(tokens, _morph) in {"", "sg"}
    if role == "predicate" and structure == "NP_V_A_INF":
        body = tokens[:-1] if tokens and tokens[-1] == "a" else []
        return bool(body) and closed_predicate(body, _morph) and _known(lexical_lemma(body, _morph), proposed["predicate"])
    if role == "predicate":
        ok = closed_predicate(tokens, _morph) and _known(lexical_lemma(tokens, _morph), proposed["predicate"])
        if structure == "P":
            ok = ok and "non" in tokens and _verb_number(tokens, _morph) in {"", "sg"}
        return ok
    if role == "object" and structure == "NP_V_A_INF":
        from studio.services.porte_constituent import _lemma as infinitive_lemma
        return closed_infinitive(tokens, _morph, _flex) and _known(infinitive_lemma(tokens[0], _morph), proposed["object"])
    closer = closed_subject if role == "subject" else closed_complement
    head = head_lemma(tokens, _morph)
    return closer(tokens, _morph, _flex) and agreement_state(tokens, _morph) == "PASS" and _known(head, proposed[role])


def _lemma(item: dict, role: str, structure: str) -> str:
    tokens = _tokens(item["text"])
    if role == "predicate" and structure == "NP_V_A_INF":
        return lexical_lemma(tokens[:-1], _morph)
    if role == "predicate":
        return lexical_lemma(tokens, _morph)
    if role == "object" and structure == "NP_V_A_INF":
        from studio.services.porte_constituent import _lemma as infinitive_lemma
        return infinitive_lemma(tokens[0], _morph)
    return head_lemma(tokens, _morph)


def _walk(families) -> tuple[int, dict]:
    senses = {}
    ok = 0
    for door in families:
        kind = OLD.get(door["letter"])
        banks = [[text for text in bank if text] for bank in door.get("banks") or []]
        if not kind or len(banks) != 3 or not all(banks):
            continue
        for combo in itertools.product(*banks):
            row = judge(*combo, kind)
            senses[(door["letter"], " ".join(combo))] = row.get("sense_id")
            ok += int(row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS" and row.get("printable") is False)
    return ok, senses


def _cube(banks: list[list[dict]], structure: str, sense: str) -> tuple[int, int, list, dict]:
    bad = []
    counts: dict[str, int] = {}
    ok = 0
    total = 0
    for combo in itertools.product(*banks):
        total += 1
        row = judge(*[item["text"] for item in combo], structure)
        need = structure in {"N", "P", "T", "NP_V_A_INF"}
        passed = _good(row, sense) and (not need or row.get("agreement") == "PASS")
        ok += int(passed)
        if passed:
            continue
        for item in combo:
            counts[item["id"]] = counts.get(item["id"], 0) + 1
        if len(bad) < 8:
            bad.append({"ids": [item["id"] for item in combo], "formal": row["formal"], "semantic": row["semantic"], "sense": row.get("sense_id")})
    return ok, total, bad, counts


def main() -> int:
    tracemalloc.start()
    started = time.perf_counter()
    (OUT / "evidence").mkdir(parents=True, exist_ok=True)
    official_before = OFFICIAL.read_text(encoding="utf-8")
    pointer_before = ACTIVE.read_bytes()
    published = False
    report: dict = {"schema": "tracegen_tg_scale_15_report_v1", "status": "HOLE", "published": False}
    try:
        report.update(_measure(official_before, started))
        published = bool(report.get("published"))
    finally:
        if not published:
            OFFICIAL.write_text(official_before, encoding="utf-8")
            ACTIVE.write_bytes(pointer_before)
            contract_source("")
            if EXTRA.is_dir():
                for path in EXTRA.glob("tg15_*.json"):
                    path.unlink()
        tracemalloc.stop()
    (OUT / "evidence" / "SCALE15_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report.get(key) for key in ("status", "baseline_typed", "published_doors", "published")}, ensure_ascii=False))
    return 0 if report.get("status") in {"PASS", "PARTIAL"} and report.get("baseline_typed") == 11872 else 1


def _measure(official_before: str, started: float) -> dict:
    live_before, old_pdf = _sha(LIVE), _sha(OLD_PDF)
    families = json.loads(FAMILIES.read_text(encoding="utf-8"))
    base_ok, base_senses = _walk(families)
    incoming = OUT / "_incoming"
    doors = []
    with zipfile.ZipFile(PACK) as bundle:
        readme = bundle.read("LEGGIMI_MANDATO_TG_SCALE_15_R2.md").decode("utf-8")
        index = json.loads(bundle.read("INDEX.json"))
        for name in ORDER:
            door = next(item for item in index["doors"] if item["door"] == name)
            doors.append(json.loads(bundle.read(door["path"])))
    if base_ok != 11872 or _sha(PACK) != SHA_PACK or "FINE MANDATO TG-SCALE-15-R2" not in readme:
        return {"status": "BASELINE_FAIL", "baseline_typed": base_ok, "published": False}
    prepared = []
    request = []
    for data in doors:
        structure = data["structure"]
        proposal = data["contract_proposal"]["senses"][0]
        proposed = {key: {str(item).casefold() for item in proposal.get(key) or []} for key in ("subject", "predicate", "object")}
        roles = ROLES[structure]
        kept = {}
        for role in roles:
            kept[role] = []
            for item in data["banks"][role]:
                if _keep(item, role, structure, proposed):
                    item = dict(item)
                    item["lemma_misurato"] = _lemma(item, role, structure)
                    kept[role].append(item)
                else:
                    request.append({"door": data["door_candidate"], "id": item["id"], "role": role, "cause": "preflight"})
        if structure in {"N", "P"}:
            heads = {item["lemma_misurato"] for item in kept["subject"]}
            for item in list(kept["object"]):
                if item["lemma_misurato"] in heads:
                    kept["object"].remove(item)
                    request.append({"door": data["door_candidate"], "id": item["id"], "role": "object", "cause": "stessa_testa"})
        sizes = [len(kept[role]) for role in roles]
        ordered = sorted(sizes, reverse=True)
        wide = len(ordered) == 3 and ordered[0] >= 10 and ordered[1] >= 10 and ordered[2] >= 3
        prepared.append({"data": data, "kept": kept, "roles": roles, "sizes": sizes, "wide": wide, "proposal": proposal})
    candidate = json.loads(official_before)
    candidate["version"] = "tg-scale-15-candidate"
    for item in prepared:
        if not item["wide"]:
            continue
        data, proposal, kept, roles = item["data"], item["proposal"], item["kept"], item["roles"]
        sense = {"id": proposal["id"], "predicate": sorted({row["lemma_misurato"] for row in kept["predicate"]})}
        if "subject" in kept:
            sense["subject"] = sorted({row["lemma_misurato"] for row in kept["subject"]})
        if data["structure"] == "NP_V_A_INF":
            from studio.services.porte_constituent import infinitive_heads
            heads = set()
            for row in kept["object"]:
                heads.update(infinitive_heads(_tokens(row["text"]), _morph, _flex))
            sense["object"] = sorted({row["lemma_misurato"] for row in kept["object"]})
            sense["complement"] = sorted(heads)
        elif "object" in kept:
            sense["object"] = sorted({row["lemma_misurato"] for row in kept["object"]})
        if data["structure"] == "T":
            sense["form"] = "predicazione"
        candidate["contracts"].append({
            "id": data["contract_id"], "family": data["contract_proposal"]["family"],
            "structure": data["structure"], "provenance": "misura TG-SCALE-15-R2, non approvazione",
            "senses": [sense],
        })
        item["sense"] = proposal["id"]
    path = OUT / "staging" / "semantic_contracts_candidate.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contract_source(str(path))
    shifted = [row for row in _walk(families)[1].items() if base_senses.get(row[0]) != row[1]]
    results = []
    book = json.loads(json.dumps(families))
    for item in prepared:
        data = item["data"]
        if not item["wide"] or shifted:
            results.append({"door": data["door_candidate"], "status": "QUARANTINE", "sizes": item["sizes"], "wide": item["wide"]})
            continue
        banks = [item["kept"][role] for role in item["roles"]]
        removed = []
        ok = total = 0
        bad = []
        for _round in range(4):
            ok, total, bad, counts = _cube(banks, data["structure"], item["sense"])
            if ok == total or not counts:
                break
            worst = max(counts, key=counts.get)
            trial = []
            host = None
            for role, bank in zip(item["roles"], banks):
                if any(row["id"] == worst for row in bank):
                    host = role
                    trial.append(len(bank) - 1)
                else:
                    trial.append(len(bank))
            ordered = sorted(trial, reverse=True)
            if host is None or ordered[0] < 10 or ordered[1] < 10 or ordered[2] < 3:
                break
            banks = [[row for row in bank if row["id"] != worst] if role == host else bank for role, bank in zip(item["roles"], banks)]
            removed.append(worst)
            request.append({"door": data["door_candidate"], "id": worst, "role": host, "cause": "rettangolo"})
        fits = all(text_fit([row["text"] for row in bank]).get("ok") and choice_fit(len(bank)).get("ok") for bank in banks)
        full = ok == total and total and fits
        status = "FULL_BANKS" if full and not removed else ("RECTANGLE_PARTIAL" if full else ("LAYOUT_STOP" if ok == total and total else "HOLE"))
        results.append({"door": data["door_candidate"], "status": status, "ok": ok, "total": total, "sizes": [len(bank) for bank in banks], "removed": removed, "bad": bad})
        if full:
            place_door(book, data["door_candidate"], [[row["text"] for row in bank] for bank in banks])
    passed = [row for row in results if row["status"] in {"FULL_BANKS", "RECTANGLE_PARTIAL"}]
    witnesses = json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]
    contract_source("")
    missed = [row["id"] for row in witnesses if property_result(judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"]), row) != row["expected"]]
    report = {
        "status": "PARTIAL" if passed else "HOLE", "baseline_typed": base_ok, "shifted": len(shifted),
        "doors": results, "published_doors": [row["door"] for row in passed], "request_n": len(request),
        "witnesses_missed": missed, "published": False, "admitted": 0,
        "live_unchanged": _sha(LIVE) == live_before, "previous_pdf_unchanged": _sha(OLD_PDF) == old_pdf,
    }
    (OUT / "PACK_REQUEST_NEXT.json").write_text(json.dumps({"holes": request, "doors": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if shifted or missed or not passed or _sha(OLD_PDF) != old_pdf:
        _finish(report, started)
        return report
    EXTRA.mkdir(parents=True, exist_ok=True)
    for stale in EXTRA.glob("tg15_*.json"):
        stale.unlink()
    promoted = json.loads(official_before)
    promoted["version"] = "tg-scale-15-1"
    promoted["note"] = "Porte nuove solo se il rettangolo misurato e' pieno. Il senso non certifica il valore letterario."
    OFFICIAL.write_text(json.dumps(promoted, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for contract in candidate["contracts"]:
        if contract["id"] in {row["data"]["contract_id"] for row in prepared if row["data"]["door_candidate"] in report["published_doors"]}:
            name = EXTRA / f"tg15_{contract['id']}.json"
            name.write_text(json.dumps({"contracts": [contract]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contract_source("")
    spot = True
    for item in prepared:
        if item["data"]["door_candidate"] not in report["published_doors"]:
            continue
        banks = [item["kept"][role] for role in item["roles"]]
        row = judge(*[bank[0]["text"] for bank in banks], item["data"]["structure"])
        spot = spot and _good(row, item["sense"])
    if load_contracts()["version"] != "tg-scale-15-1" or _walk(families)[0] != 11872 or not spot:
        report["status"] = "ROLLBACK"
        _finish(report, started)
        return report
    made = render(
        OUT / "job", book, f"CASELLARIO · {7 + len(passed)} porte",
        "Prova TG-SCALE-15-R2. Nessuna approvazione umana. Non e' la versione ufficiale.",
        pdf_name="Oracolo_TG_SCALE_15.pdf", title="L’Oracolo delle tracce — TG-SCALE-15-R2",
    )
    if not made.get("ok") or _sha(OLD_PDF) != old_pdf or _sha(LIVE) != live_before:
        report["status"] = "LAYOUT_STOP"
        _finish(report, started)
        return report
    pdf = Path(made["pdf"])
    counts = density(book)
    snapshot = {
        "schema": "tracegen_tg_scale_15_snapshot_v1",
        "snapshot_id": hashlib.sha256(_sha(pdf).encode()).hexdigest()[:32],
        "mode": "TG_SCALE_15_R2", "diagnostic": True, "production_allowed": False,
        "certified": False, "current": False, "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
        "rules_version": "tg-scale-15-1", "input_sha256": _sha(PACK), "pdf_sha256": _sha(pdf),
        "footer": "Prova TG-SCALE-15-R2. Nessuna approvazione umana. Non e' la versione ufficiale.",
        "added_doors": report["published_doors"],
    }
    (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_15.pdf")
    report["published"] = True
    report["pdf_sha256"] = snapshot["pdf_sha256"]
    report["counts"] = {key: value for key, value in counts.items() if key != "forms_per_page"}
    report["words_per_door"] = {
        door["letter"]: sum(len(str(part).split()) for bank in door["banks"] for part in bank) for door in book
    }
    _finish(report, started)
    return report


def _finish(report: dict, started: float) -> None:
    current, peak = tracemalloc.get_traced_memory()
    report["seconds"] = round(time.perf_counter() - started, 2)
    report["ram_peak_mb"] = round(peak / 1048576, 1)
    del current


if __name__ == "__main__":
    raise SystemExit(main())
