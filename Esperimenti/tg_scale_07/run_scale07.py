"""TG-SCALE-07. Cerca cubi tipati nei contratti, senza scorciatoie e senza cubi a mano."""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.flex_split import exact_cuts
from studio.services.oracle_porte_verify import _morph, _tokens, judge
from studio.services.pack_intake import load_pack
from studio.services.page_fit import text_fit
from studio.services.porte_contract import _head_number, _verb_number, fragment_role, load_contracts
from studio.services.porte_traits import property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import LETTERS, empty_families, place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_07"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACKS = [
    ARCHIVE / "TRACEGEN_PACK_001_1000.zip",
    ARCHIVE / "TRACEGEN_PACK_002_1100.zip",
    ARCHIVE / "TRACEGEN_PACK_003_1000.zip",
    ARCHIVE / "TRACEGEN_PACK_004_1000_RISCarica.zip",
    ARCHIVE / "TRACEGEN_PACK_005_1000.zip",
    ARCHIVE / "TRACEGEN_TG_SCALE_07_MANDATO_E_PACK_006" / "TRACEGEN_PACK_006_1000.zip",
]
LIVE = ROOT / "studio" / "data" / "project.json"
ROLES = {
    "N": ("subject", "predicate", "object"),
    "T": ("circumstance", "subject", "predicate"),
    "D": ("circumstance", "predicate", "object"),
    "NP_V_A_INF": ("subject", "predicate", "object"),
}


def _canon(text: str) -> str:
    return " ".join(str(text or "").casefold().split())


def _add(bucket, item):
    key = item["text"]
    if any(found["text"] == key for found in bucket):
        return
    bucket.append(item)


def _index_piece(buckets, contract, sense, role, text, lot, origin, source_id):
    if fragment_role(contract["structure"], sense, role, text):
        _add(buckets[(contract["id"], sense["id"], role)], {
            "text": text, "lot": lot, "origin": origin, "source_id": source_id,
            "number": _number(role, text),
        })


def _number(role: str, text: str) -> str:
    tokens = _tokens(text)
    if role == "predicate":
        return _verb_number(tokens, _morph)
    if role == "subject":
        return _head_number(tokens, _morph)
    return ""


def _pick(rows, size, used, number=""):
    fresh = []
    seen = set()
    for row in rows:
        if row["text"] in used or row["text"] in seen:
            continue
        if number and row.get("number") != number:
            continue
        seen.add(row["text"])
        fresh.append(row)
    by_lot = defaultdict(list)
    for row in fresh:
        by_lot[row["lot"]].append(row)
    picked = []
    while len(picked) < size and any(by_lot.values()):
        for lot in list(by_lot):
            if by_lot[lot] and len(picked) < size:
                picked.append(by_lot[lot].pop(0))
    return picked if len(picked) == size else []


def _mixed(banks) -> bool:
    for combo in itertools.product(*banks):
        if len({item["lot"] for item in combo}) > 1:
            return True
    return False


def _prove(structure, contract_id, sense_id, banks):
    proofs = []
    bad = 0
    for combo in itertools.product(*banks):
        row = judge(combo[0]["text"], combo[1]["text"], combo[2]["text"], structure)
        good = (
            row["formal"] == "FORMAL_PASS"
            and row["semantic"] == "SEMANTIC_TYPED_PASS"
            and row.get("contract_id") == contract_id
            and row.get("sense_id") == sense_id
            and "EDITORIAL_CLEAR" not in (row.get("editorial") or [])
        )
        if not good:
            bad += 1
        proofs.append({
            "parts": [item["text"] for item in combo],
            "lots": [item["lot"] for item in combo],
            "origins": [item["origin"] for item in combo],
            "ids": [item["source_id"] for item in combo],
            "formal": row["formal"],
            "semantic": row["semantic"],
            "editorial": row["editorial"],
            "contract_id": row.get("contract_id"),
            "sense_id": row.get("sense_id"),
            "ok": good,
        })
    return bad == 0, proofs


def _domain(contract, sense, buckets, size, used, trace=None):
    roles = ROLES[contract["structure"]]
    numbers = ("sg", "pl") if contract["structure"] in {"N", "T", "NP_V_A_INF"} else ("",)
    for number in numbers:
        banks = []
        short = False
        for role in roles:
            need = number if role in {"subject", "predicate"} else ""
            chosen = _pick(buckets[(contract["id"], sense["id"], role)], size, used, need)
            if len(chosen) < size:
                short = True
                break
            banks.append(chosen)
        if short:
            if trace is not None:
                trace.append(number or "tutti")
            continue
        lots = {item["lot"] for bank in banks for item in bank}
        if len(lots) < 2 or not _mixed(banks):
            if trace is not None:
                trace.append("origine")
            continue
        ok, proofs = _prove(contract["structure"], contract["id"], sense["id"], banks)
        if not ok:
            if trace is not None:
                trace.append("prova")
            continue
        return {
            "contract_id": contract["id"],
            "sense_id": sense["id"],
            "family": contract["family"],
            "structure": contract["structure"],
            "size": size,
            "lots": sorted(lots),
            "provenance": contract["provenance"],
            "banks": [[item["text"] for item in bank] for bank in banks],
            "bank_meta": banks,
            "proofs": proofs,
            "verified": len(proofs),
        }
    return None


def main() -> int:
    started = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evidence").mkdir(exist_ok=True)
    live_before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    loaded = [load_pack(path) for path in PACKS]
    catalog = load_contracts()
    buckets = defaultdict(list)
    primary_n = 0
    flex_seen = 0
    flex_kept = 0
    for pack in loaded:
        for row in pack["rows"]:
            parts = row.get("parts")
            text = str(row.get("text") or "")
            if not isinstance(parts, list) or len(parts) != 3 or " ".join(str(part) for part in parts) != text:
                continue
            primary_n += 1
            for contract in catalog["contracts"]:
                roles = ROLES.get(contract["structure"])
                if not roles:
                    continue
                for sense in contract["senses"]:
                    for role, piece in zip(roles, parts):
                        _index_piece(buckets, contract, sense, role, str(piece), pack["lot_id"], "primario", row.get("id"))
    weak = []
    for contract in catalog["contracts"]:
        roles = ROLES.get(contract["structure"]) or ()
        for sense in contract["senses"]:
            for role in roles:
                rows = buckets[(contract["id"], sense["id"], role)]
                lots = {item["lot"] for item in rows}
                if len(rows) < 10 or len(lots) < 2:
                    weak.append((contract, sense, role))
    scanned = 0
    if weak:
        for pack in loaded:
            for row in pack["rows"]:
                if flex_kept > 1200 or scanned > 700:
                    break
                parts = row.get("parts")
                text = str(row.get("text") or "")
                if not isinstance(parts, list) or len(parts) != 3 or text.count(" ") > 18:
                    continue
                scanned += 1
                for cut in exact_cuts(text):
                    flex_seen += 1
                    if cut["parts"] == [str(part) for part in parts]:
                        continue
                    for contract, sense, role in weak:
                        before = len(buckets[(contract["id"], sense["id"], role)])
                        piece = cut["parts"][ROLES[contract["structure"]].index(role)]
                        _index_piece(buckets, contract, sense, role, piece, pack["lot_id"], "alternativo", row.get("id"))
                        flex_kept += len(buckets[(contract["id"], sense["id"], role)]) - before
            if flex_kept > 1200 or scanned > 700:
                break
    used: set[str] = set()
    domains = []
    attempted_10 = []
    for contract in catalog["contracts"]:
        if contract["family"] == "nominale" and contract["id"] == "accogliere_mente":
            continue
        for sense in contract["senses"]:
            found = _domain(contract, sense, buckets, 3, used)
            if found:
                domains.append(found)
                for bank in found["banks"]:
                    used.update(bank)
            trace = []
            wide = _domain(contract, sense, buckets, 10, used, trace)
            roles = ROLES[contract["structure"]]
            attempted_10.append({
                "contract_id": contract["id"],
                "sense_id": sense["id"],
                "declared": bool(wide),
                "blocked_on": trace,
                "available": {role: len(buckets[(contract["id"], sense["id"], role)]) for role in roles},
            })
            if wide:
                domains.append(wide)
                for bank in wide["banks"]:
                    used.update(bank)
    families_found = {item["family"] for item in domains if item["size"] == 3}
    gate = len([item for item in domains if item["size"] == 3]) >= 3 and len(families_found) >= 3
    witnesses = json.loads((ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json").read_text(encoding="utf-8"))
    witness_rows = []
    for row in witnesses["witnesses"]:
        judged = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
        witness_rows.append({"id": row["id"], "expected": row["expected"], "got": property_result(judged, row), "formal": judged["formal"], "semantic": judged["semantic"]})
    doors = []
    seen_families = set()
    for item in sorted(domains, key=lambda row: (-row["size"], row["family"])):
        if item["family"] in seen_families:
            continue
        doors.append(item)
        seen_families.add(item["family"])
    book = empty_families()
    for index, domain in enumerate(doors):
        place_door(book, LETTERS[index], domain["banks"])
    counts = density(book) if doors else {"words_printed": 0, "distinct_fragments": 0, "words_per_text_page": 0, "forms_mean": 0}
    live_after = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    report = {
        "schema": "tracegen_tg_scale_07_d03_v1",
        "baseline": "0370f8553161312b6abedd2f10016c2dfcd102d2",
        "status": "PASS" if gate else "PARTIAL",
        "primary_rows": primary_n,
        "flex_cuts_seen": flex_seen,
        "flex_role_hits": flex_kept,
        "domains_3": [{k: v for k, v in item.items() if k != "proofs"} for item in domains if item["size"] == 3],
        "domains_10": [{k: v for k, v in item.items() if k != "proofs"} for item in domains if item["size"] == 10],
        "attempted_10": attempted_10,
        "witnesses_missed": [row["id"] for row in witness_rows if row["got"] != row["expected"]],
        "counts": counts,
        "admitted": 0,
        "editorial": "EDITORIAL_REVIEW",
        "live_unchanged": live_before == live_after,
        "seconds": round(time.time() - started, 1),
    }
    (OUT / "evidence" / "D03_WITNESSES_RESULTS.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in witness_rows), encoding="utf-8")
    (OUT / "evidence" / "DOMAIN_PROOFS.jsonl").write_text("".join(json.dumps({"contract_id": item["contract_id"], "size": item["size"], "proof": proof}, ensure_ascii=False) + "\n" for item in domains for proof in item["proofs"]), encoding="utf-8")
    if doors:
        cover = "SENSO TIPATO · {} porte".format(len(doors)) if gate else "PARZIALE · senso tipato incompleto"
        footer = "Prova TG-SCALE-07. Nessuna approvazione umana. Non e' la versione ufficiale."
        made = render(OUT / "job", book, cover, footer, pdf_name="Oracolo_TG_SCALE_07.pdf", title="L’Oracolo delle tracce — TG-SCALE-07")
        report["pdf_render"] = made.get("ok")
        if made.get("ok"):
            pdf_path = Path(made["pdf"])
            pdf_sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
            snapshot = {
                "schema": "tracegen_tg_scale_07_snapshot_v1",
                "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
                "mode": "TG_SCALE_07_TYPED" if gate else "TG_SCALE_07_PARTIAL",
                "footer": footer,
                "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
                "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
                "rules_version": "tg-scale-07-contratti",
                "input_sha256": hashlib.sha256("".join(pack["sha256"] for pack in loaded).encode()).hexdigest(),
                "pdf_sha256": pdf_sha, "source_state": "RAW_READ",
                "domains": [{"letter": LETTERS[index], "contract": item["contract_id"], "sizes": [len(bank) for bank in item["banks"]]} for index, item in enumerate(doors)],
            }
            (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_07.pdf")
            report["pdf_sha256"] = pdf_sha
    (OUT / "evidence" / "D03_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "domains": len(report["domains_3"]), "primary": primary_n, "flex": flex_kept, "seconds": report["seconds"], "missed": report["witnesses_missed"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
