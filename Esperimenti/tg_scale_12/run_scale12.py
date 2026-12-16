"""TG-SCALE-12. Misura la porta F. Promuove il contratto solo se il cubo e' pieno."""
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

from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.porte_contract import contract_source, load_contracts
from studio.services.porte_traits import property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_12"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACK = ARCHIVE / "TRACEGEN_TG_SCALE_12_PACK_010_CASELLARIO.zip"
CORPUS = ARCHIVE / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_11" / "job" / "families.json"
CANDIDATE = OUT / "staging" / "semantic_contracts_candidate.json"
OFFICIAL = ROOT / "studio" / "services" / "semantic_contracts.json"
LIVE = ROOT / "studio" / "data" / "project.json"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"
OLD_PDF = ROOT / "Esperimenti" / "tg_scale_11" / "job" / "Oracolo_TG_SCALE_11.pdf"
SHA_PACK = "4e7dce66a8a7177c222b2b8011f49014e0dfc4623be085515b42e868a280cc4c"
SHA_CORPUS = "90d7ed4db56619b824c6914992a36871a3958ee4295b26ac5aad671c7ca5ae19"
STRUCTURE = {"A": "D", "B": "T", "C": "NP_V_A_INF", "D": "N", "E": "N"}


def _canon(text: str) -> str:
    return " ".join(str(text or "").casefold().replace("’", "'").replace("‘", "'").split())


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def _domain(families, letters) -> tuple[int, list]:
    bad = []
    ok = 0
    for door in families:
        if door["letter"] not in letters or not any(door["banks"]):
            continue
        banks = [[text for text in bank if text] for bank in door["banks"]]
        for combo in itertools.product(*banks):
            row = judge(*combo, STRUCTURE[door["letter"]])
            if _good(row):
                ok += 1
            else:
                bad.append({"door": door["letter"], "formal": row["formal"], "semantic": row["semantic"], "text": " ".join(combo)})
    return ok, bad


def main() -> int:
    tracemalloc.start()
    started = time.perf_counter()
    (OUT / "evidence").mkdir(parents=True, exist_ok=True)
    live_before = _sha(LIVE)
    old_pdf = _sha(OLD_PDF)
    official_before = OFFICIAL.read_text(encoding="utf-8")
    pack_sha = _sha(PACK)
    with zipfile.ZipFile(PACK) as bundle:
        extra = json.loads(bundle.read("TRACEGEN_PACK_010_CASELLARIO.json"))
        readme = bundle.read("LEGGIMI_MANDATO_TG_SCALE_12.md").decode("utf-8")
    families = json.loads(FAMILIES.read_text(encoding="utf-8"))
    old_ok, old_bad = _domain(families, STRUCTURE)
    contract_source(str(CANDIDATE))
    subjects = extra["banks"]["subject"]
    verbs = extra["banks"]["predicate"]
    objects = extra["banks"]["object"]
    proof = OUT / "evidence" / "CELLE.jsonl"
    bad = []
    seen = set()
    ok = 0
    with proof.open("w", encoding="utf-8") as handle:
        for subject, verb, obj in itertools.product(subjects, verbs, objects):
            row = judge(subject["text"], verb["text"], obj["text"], "NP_V_A_INF")
            passed = _good(row, "apprendere_dall_esperienza") and row.get("agreement") == "PASS"
            ok += int(passed)
            sentence = _canon(" ".join((subject["text"], verb["text"], obj["text"])))
            seen.add(sentence)
            record = {
                "s": subject["id"], "so": subject["origin_pack"],
                "v": verb["id"], "vo": verb["origin_pack"],
                "o": obj["id"], "oo": obj["origin_pack"],
                "formal": row["formal"], "semantic": row["semantic"],
                "agreement": row.get("agreement"), "sense": row.get("sense_id"),
                "reasons": row.get("formal_reasons"), "printable": row.get("printable"),
            }
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            if not passed:
                bad.append({**record, "example": sentence})
    contract_source("")
    full, parts = set(), set()
    with zipfile.ZipFile(CORPUS) as bundle:
        for name in bundle.namelist():
            if name.endswith(".json"):
                _harvest(json.loads(bundle.read(name)), full, parts)
    pieces = subjects + verbs + objects
    piece_set = {_canon(item["text"]) for item in pieces}
    reuse = sorted(item["text"] for item in pieces if _canon(item["text"]) in parts)
    collisions = []
    for door in families:
        if door["letter"] not in STRUCTURE:
            continue
        hit = sorted(text for bank in door["banks"] for text in bank if text and _canon(text) in piece_set)
        if hit:
            collisions.append({"letter": door["letter"], "texts": hit})
    missed = []
    witnesses = json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]
    for row in witnesses:
        judged = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
        if property_result(judged, row) != row["expected"]:
            missed.append(row["id"])
    negatives = [
        judge("Una sconfitta", "può insegnare a", "riconoscere un chilometro.", "NP_V_A_INF"),
        judge("Una difficoltà", "può costringere a", "ricostruire un muro.", "NP_V_A_INF"),
        judge("Un errore banale", "può insegnare a", "riconoscere.", "NP_V_A_INF"),
        judge("Un errore banale", "può insegnare a", "evaporare.", "NP_V_A_INF"),
        judge("Un errore banale", "possono insegnare a", "riconoscere una debolezza.", "NP_V_A_INF"),
        judge("Una difficoltà improvviso", "può aiutare a", "rivedere una convinzione.", "NP_V_A_INF"),
        judge("Un chilometro", "può insegnare a", "riconoscere una debolezza.", "NP_V_A_INF"),
        judge("Un errore banale", "può insegnare di", "riconoscere una debolezza.", "NP_V_A_INF"),
    ]
    contract_source(str(CANDIDATE))
    negatives = [
        judge("Una sconfitta", "può insegnare a", "riconoscere un chilometro.", "NP_V_A_INF"),
        judge("Una difficoltà", "può costringere a", "ricostruire un muro.", "NP_V_A_INF"),
        judge("Un errore banale", "può insegnare a", "riconoscere.", "NP_V_A_INF"),
        judge("Un errore banale", "può insegnare a", "evaporare.", "NP_V_A_INF"),
        judge("Un errore banale", "possono insegnare a", "riconoscere una debolezza.", "NP_V_A_INF"),
        judge("Una difficoltà improvviso", "può aiutare a", "rivedere una convinzione.", "NP_V_A_INF"),
        judge("Un chilometro", "può insegnare a", "riconoscere una debolezza.", "NP_V_A_INF"),
        judge("Un errore banale", "può insegnare di", "riconoscere una debolezza.", "NP_V_A_INF"),
        judge("Un errore banale", "può insegnare a", "riconoscere una debolezza.", "NP_V_A_INF"),
        judge("Una difficoltà improvvisa", "può aiutare a", "rivedere una convinzione.", "NP_V_A_INF"),
    ]
    contract_source("")
    banks = [
        [item["text"] for item in subjects],
        [item["text"] for item in verbs],
        [item["text"] for item in objects],
    ]
    layout = {"subject": text_fit(banks[0]), "predicate": text_fit(banks[1]), "object": text_fit(banks[2]), "choice": choice_fit(20)}
    whole = sorted(text for text in seen if text in full)
    fits = all(item.get("ok") for item in layout.values())
    gate = (
        pack_sha == SHA_PACK and _sha(CORPUS) == SHA_CORPUS
        and extra["banks"] and extra.get("contract_state") == "PROPOSED_NOT_VALIDATED"
        and old_ok == 5078 and len(old_bad) == 3
        and all(item["semantic"] == "SEMANTIC_FAIL" and "ricordi" in item["text"] for item in old_bad)
        and ok == 3200 and not bad and len(seen) == 3200
        and len({_canon(item["text"]) for item in pieces}) == 48
        and not whole and not collisions and not missed and len(witnesses) == 38
        and all(row["semantic"] != "SEMANTIC_TYPED_PASS" for row in negatives[:8])
        and all(row["semantic"] == "SEMANTIC_TYPED_PASS" for row in negatives[8:])
        and "FINE MANDATO TG-SCALE-12" in readme
        and all(item["origin_pack"] == "TRACEGEN_PACK_010" for item in pieces)
        and load_contracts()["version"] == "tg-scale-10-1"
    )
    current, peak = tracemalloc.get_traced_memory()
    report = {
        "schema": "tracegen_tg_scale_12_report_v1",
        "status": "PASS" if gate and fits else "PARTIAL",
        "gate": gate, "layout_ok": fits,
        "old_domain": old_ok, "old_bad": old_bad, "new_ok": ok, "bad_n": len(bad), "bad": bad[:20],
        "distinct_sentences": len(seen), "distinct_fragments": len(piece_set),
        "whole_thought_collisions": whole, "door_collisions": collisions,
        "historical_part_reuse": reuse, "witnesses_missed": missed,
        "negative_typed": [row["semantic"] for row in negatives],
        "layout": layout, "origin": "TRACEGEN_PACK_010", "mixed": False,
        "limit": "Il nome dentro una preposizione non e' un controllo separato. Peso, punto, margine e strada restano dubbi editoriali.",
        "seconds": round(time.perf_counter() - started, 2),
        "ram_peak_mb": round(peak / 1048576, 1),
        "admitted": 0, "published": False,
        "live_unchanged": _sha(LIVE) == live_before,
        "previous_pdf_unchanged": _sha(OLD_PDF) == old_pdf,
    }
    if gate and fits:
        promoted = json.loads(CANDIDATE.read_text(encoding="utf-8"))
        promoted["version"] = "tg-scale-12-1"
        promoted["note"] = "La sesta porta misura un apprendimento possibile. I verbi non sono otto idee. Il senso non certifica il valore letterario."
        OFFICIAL.write_text(json.dumps(promoted, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        contract_source("")
        check = sum(_good(judge(*combo, "NP_V_A_INF"), "apprendere_dall_esperienza") for combo in itertools.product(*banks))
        if check != 3200 or load_contracts()["version"] != "tg-scale-12-1":
            OFFICIAL.write_text(official_before, encoding="utf-8")
            contract_source("")
            report["status"] = "PARTIAL"
        else:
            book = json.loads(FAMILIES.read_text(encoding="utf-8"))
            before = {row["letter"]: row["banks"] for row in book if row["letter"] != "F"}
            place_door(book, "F", banks)
            after = {row["letter"]: row["banks"] for row in book if row["letter"] != "F"}
            if before != after:
                raise SystemExit("porte A-E cambiate")
            cover = "CASELLARIO · 6 porte"
            footer = "Prova TG-SCALE-12. Nessuna approvazione umana. Non e' la versione ufficiale."
            made = render(OUT / "job", book, cover, footer, pdf_name="Oracolo_TG_SCALE_12.pdf", title="L’Oracolo delle tracce — TG-SCALE-12")
            if not made.get("ok"):
                report["status"] = "LAYOUT_STOP"
                report["render"] = made
            else:
                pdf = Path(made["pdf"])
                pdf_sha = _sha(pdf)
                counts = density(book)
                snapshot = {
                    "schema": "tracegen_tg_scale_12_snapshot_v1",
                    "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
                    "mode": "TG_SCALE_12_CASELLARIO",
                    "footer": footer,
                    "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
                    "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
                    "rules_version": "tg-scale-12-1",
                    "input_sha256": pack_sha, "pdf_sha256": pdf_sha, "source_state": "RAW_READ",
                    "added_door": "F", "rectangle": [20, 8, 20],
                }
                (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_12.pdf")
                report["published"] = True
                report["pdf_sha256"] = pdf_sha
                report["counts"] = {key: value for key, value in counts.items() if key != "forms_per_page"}
                report["populated_pages"] = [value for value in counts["forms_per_page"] if value]
                report["previous_pdf"] = "Esperimenti/tg_scale_11/job/Oracolo_TG_SCALE_11.pdf"
    (OUT / "evidence" / "SCALE12_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "gate", "layout_ok", "old_domain", "new_ok", "bad_n", "published", "seconds", "ram_peak_mb")}, ensure_ascii=False))
    tracemalloc.stop()
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
