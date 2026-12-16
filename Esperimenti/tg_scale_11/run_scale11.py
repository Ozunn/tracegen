"""TG-SCALE-11. Allarga la porta E e rimisura. Non muta i pacchetti precedenti."""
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

from studio.services.oracle_porte_verify import _morph, _tokens, judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.porte_contract import head_lemma, lexical_lemma, load_contracts
from studio.services.porte_traits import property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_11"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACK8 = ARCHIVE / "TRACEGEN_PACK_008_CASELLARIO.zip"
PATCH = ARCHIVE / "TRACEGEN_TG_SCALE_10_PATCH_P008_S04.zip"
PACK9 = ARCHIVE / "TRACEGEN_TG_SCALE_11_PACK_009_CASELLARIO.zip"
CORPUS = ARCHIVE / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_10" / "job" / "families.json"
LIVE = ROOT / "studio" / "data" / "project.json"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"
OLD_PDF = ROOT / "Esperimenti" / "tg_scale_10" / "job" / "Oracolo_TG_SCALE_10.pdf"
SHA8 = "c295369c0cb3923dfa4ca6efabfd37f12c183baca9b78e68b07cfb5fc1c2481c"
SHA_PATCH = "19e8b172828cdde7f7f7727b04931682c984c465ed6e682df0dd423239d6a213"
SHA_CORPUS = "90d7ed4db56619b824c6914992a36871a3958ee4295b26ac5aad671c7ca5ae19"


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


def _good(row: dict) -> bool:
    editorial = row.get("editorial") or []
    return (
        row["formal"] == "FORMAL_PASS"
        and row["semantic"] == "SEMANTIC_TYPED_PASS"
        and row.get("sense_id") == "custodire_ricordo"
        and row.get("agreement") == "PASS"
        and row.get("printable") is False
        and "EDITORIAL_REVIEW" in editorial
        and "EDITORIAL_CLEAR" not in editorial
    )


def _apply(pack: dict, patch: dict) -> list[dict]:
    done = json.loads(json.dumps(pack))
    wanted = patch["replacement"]
    found = [item for item in done["banks"]["subject"] if item["id"] == wanted["id"]]
    if len(found) != 1 or found[0]["text"] != wanted["expected_old_text"]:
        raise SystemExit("testo precedente non verificato")
    found[0]["text"] = wanted["text"]
    return [done["banks"][role] for role in ("subject", "predicate", "object")]


def _stamp(item: dict, pack_id: str) -> dict:
    return {
        "id": item["id"],
        "text": item["text"],
        "origin": item.get("origin_pack") or pack_id,
        "principio": item.get("principio") or "",
    }


def main() -> int:
    tracemalloc.start()
    started = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evidence").mkdir(exist_ok=True)
    live_before = _sha(LIVE)
    old_pdf = _sha(OLD_PDF)
    hashes = {"pack008": _sha(PACK8), "patch": _sha(PATCH), "corpus": _sha(CORPUS), "pack009": _sha(PACK9)}
    with zipfile.ZipFile(PACK8) as bundle:
        pack = json.loads(bundle.read("TRACEGEN_PACK_008_CASELLARIO.json"))
    with zipfile.ZipFile(PATCH) as bundle:
        patch = json.loads(bundle.read("PATCH_P008_S04.json"))
    with zipfile.ZipFile(PACK9) as bundle:
        extra = json.loads(bundle.read("TRACEGEN_PACK_009_CASELLARIO.json"))
        readme = bundle.read("LEGGIMI_MANDATO_TG_SCALE_11.md").decode("utf-8")
    base = _apply(pack, patch)
    expected = extra["base_banks_expected"]
    base_ok = all(
        [_canon(item["text"]) for item in bank] == [_canon(text) for text in expected[role]]
        for bank, role in zip(base, ("subject", "predicate", "object"))
    )
    families = json.loads(FAMILIES.read_text(encoding="utf-8"))
    door_e = next(row for row in families if row["letter"] == "E")["banks"]
    printed_ok = all(
        [_canon(text) for text in printed] == [_canon(item["text"]) for item in bank]
        for printed, bank in zip(door_e, base)
    )
    subjects = [_stamp(item, "TRACEGEN_PACK_008") for item in base[0]]
    verbs = [_stamp(item, "TRACEGEN_PACK_008") for item in base[1]]
    objects = [_stamp(item, "TRACEGEN_PACK_008") for item in base[2]]
    new_s = [_stamp(item, "TRACEGEN_PACK_009") for item in extra["banks"]["subject"]]
    new_o = [_stamp(item, "TRACEGEN_PACK_009") for item in extra["banks"]["object"]]
    blocks = (
        ("vecchio", subjects, objects),
        ("soggetto_nuovo", new_s, objects),
        ("oggetto_nuovo", subjects, new_o),
        ("entrambi_nuovi", new_s, new_o),
    )
    proof = OUT / "evidence" / "CELLE.jsonl"
    bad = []
    counts = {}
    seen = set()
    mix = {}
    with proof.open("w", encoding="utf-8") as handle:
        for lot, left, right in blocks:
            ok = 0
            for subject, verb, obj in itertools.product(left, verbs, right):
                row = judge(subject["text"], verb["text"], obj["text"], "N")
                passed = _good(row)
                ok += int(passed)
                sentence = _canon(" ".join((subject["text"], verb["text"], obj["text"])))
                seen.add(sentence)
                origins = tuple(sorted({subject["origin"], verb["origin"], obj["origin"]}))
                mix[origins] = mix.get(origins, 0) + 1
                record = {
                    "lot": lot,
                    "s": subject["id"], "so": subject["origin"],
                    "v": verb["id"], "vo": verb["origin"],
                    "o": obj["id"], "oo": obj["origin"],
                    "formal": row["formal"], "semantic": row["semantic"],
                    "agreement": row.get("agreement"), "printable": row.get("printable"),
                }
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                if not passed:
                    bad.append({**record, "reasons": row.get("formal_reasons"), "example": sentence})
            counts[lot] = {"ok": ok, "n": len(left) * len(verbs) * len(right)}
    full, parts = set(), set()
    with zipfile.ZipFile(CORPUS) as bundle:
        for name in bundle.namelist():
            if name.endswith(".json"):
                _harvest(json.loads(bundle.read(name)), full, parts)
    pieces = subjects + new_s + verbs + objects + new_o
    reuse = sorted({item["text"] for item in new_s + new_o if _canon(item["text"]) in parts})
    verb_reuse = sorted({item["text"] for item in verbs if _canon(item["text"]) in parts})
    collisions = []
    piece_set = {_canon(item["text"]) for item in pieces}
    for door in families:
        if door["letter"] == "E":
            continue
        hit = sorted(text for bank in door["banks"] for text in bank if text and _canon(text) in piece_set)
        if hit:
            collisions.append({"letter": door["letter"], "texts": hit})
    heads_s = {head_lemma(_tokens(item["text"]), _morph) for item in subjects + new_s}
    heads_o = {head_lemma(_tokens(item["text"]), _morph) for item in objects + new_o}
    lemmas = {lexical_lemma(_tokens(item["text"]), _morph) for item in verbs}
    missed = []
    for row in json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]:
        judged = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
        if property_result(judged, row) != row["expected"]:
            missed.append(row["id"])
    negatives = [
        judge("Una voce distante", "custodisce", "una voce familiare.", "N"),
        judge("Un diario", "racchiude", "un chilometro.", "N"),
        judge("Una canzone", "richiama", "a un ricordo.", "N"),
        judge("Un volto stanco", "custodiscono", "un nome caro.", "N"),
        judge("Le case antico", "stanno", "qui.", "N"),
    ]
    whole = sorted(text for text in seen if text in full)
    layout = {
        "subject": text_fit([item["text"] for item in subjects + new_s]),
        "predicate": text_fit([item["text"] for item in verbs]),
        "object": text_fit([item["text"] for item in objects + new_o]),
        "choice": choice_fit(20),
    }
    distinct_pieces = len({_canon(item["text"]) for item in pieces})
    cube = sum(item["ok"] for item in counts.values()) == 4000 and not bad
    gate = (
        hashes["pack008"] == SHA8 and hashes["patch"] == SHA_PATCH and hashes["corpus"] == SHA_CORPUS
        and base_ok and printed_ok and extra["banks"]["predicate"] == []
        and load_contracts()["version"] == "tg-scale-10-1"
        and cube and len(seen) == 4000 and not whole and not collisions
        and distinct_pieces == 50 and not (heads_s & heads_o) and lemmas == {
            "custodire", "conservare", "trattenere", "restituire", "evocare",
            "riportare", "risvegliare", "racchiudere", "richiamare", "rivelare",
        }
        and not missed and len(json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]) == 38
        and negatives[0]["semantic"] == "SEMANTIC_FAIL"
        and all(row["semantic"] != "SEMANTIC_TYPED_PASS" for row in negatives[1:4])
        and negatives[4]["agreement"] == "FAIL"
        and "FINE MANDATO TG-SCALE-11" in readme
        and all(item["origin"] in {"TRACEGEN_PACK_007", "TRACEGEN_PACK_008"} for item in subjects + verbs + objects)
        and all(item["origin"] == "TRACEGEN_PACK_009" for item in new_s + new_o)
    )
    fits = all(item.get("ok") for item in layout.values())
    current, peak = tracemalloc.get_traced_memory()
    report = {
        "schema": "tracegen_tg_scale_11_report_v1",
        "status": "PASS" if gate and fits else "PARTIAL",
        "gate": gate, "layout_ok": fits,
        "hashes_ok": hashes["pack008"] == SHA8 and hashes["patch"] == SHA_PATCH and hashes["corpus"] == SHA_CORPUS,
        "base_matches_expected": base_ok, "base_matches_printed_door": printed_ok,
        "blocks": counts, "bad_n": len(bad), "bad": bad[:30],
        "distinct_sentences": len(seen), "distinct_fragments": distinct_pieces,
        "shared_heads": sorted(heads_s & heads_o), "verb_lemmas": sorted(lemmas),
        "whole_thought_collisions": whole, "door_collisions": collisions,
        "historical_part_reuse": reuse, "old_verb_part_hits": verb_reuse,
        "provenance_counts": {" + ".join(key): value for key, value in sorted(mix.items())},
        "witnesses_missed": missed,
        "negative_typed": [row["semantic"] for row in negatives],
        "layout": layout,
        "mixed_combinations": 3000, "old_only": 1000,
        "doubtful_not_approved": [
            "Il profumo del caffe' / un nome di battesimo: immagine debole, resta in revisione.",
            "Una canzone di protesta / una scena di festa: accostamento non certificato come senso letterario.",
        ],
        "images_not_synonyms": ["La casa natale", "Una casa abbandonata"],
        "seconds": round(time.perf_counter() - started, 2),
        "ram_peak_mb": round(peak / 1048576, 1),
        "admitted": 0, "published": False,
        "live_unchanged": _sha(LIVE) == live_before,
        "previous_pdf_unchanged": _sha(OLD_PDF) == old_pdf,
    }
    if gate and fits:
        book = json.loads(FAMILIES.read_text(encoding="utf-8"))
        before = {row["letter"]: row["banks"] for row in book if row["letter"] != "E"}
        banks = [
            [item["text"] for item in subjects + new_s],
            [item["text"] for item in verbs],
            [item["text"] for item in objects + new_o],
        ]
        place_door(book, "E", banks)
        after = {row["letter"]: row["banks"] for row in book if row["letter"] != "E"}
        if before != after:
            raise SystemExit("porte A-D cambiate")
        cover = "CASELLARIO · 5 porte"
        footer = "Prova TG-SCALE-11. Nessuna approvazione umana. Non e' la versione ufficiale."
        made = render(OUT / "job", book, cover, footer, pdf_name="Oracolo_TG_SCALE_11.pdf", title="L’Oracolo delle tracce — TG-SCALE-11")
        if not made.get("ok"):
            report["status"] = "LAYOUT_STOP"
            report["render"] = made
        else:
            pdf = Path(made["pdf"])
            pdf_sha = _sha(pdf)
            counts_now = density(book)
            snapshot = {
                "schema": "tracegen_tg_scale_11_snapshot_v1",
                "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
                "mode": "TG_SCALE_11_CASELLARIO",
                "footer": footer,
                "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
                "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
                "rules_version": "tg-scale-10-1",
                "input_sha256": hashes["pack009"],
                "pdf_sha256": pdf_sha, "source_state": "RAW_READ",
                "replaced_door": "E", "rectangle": [20, 10, 20],
            }
            (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_11.pdf")
            report["published"] = True
            report["pdf_sha256"] = pdf_sha
            report["counts"] = counts_now
            report["previous_pdf"] = "Esperimenti/tg_scale_10/job/Oracolo_TG_SCALE_10.pdf"
    (OUT / "evidence" / "SCALE11_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "gate", "layout_ok", "blocks", "bad_n", "distinct_sentences", "historical_part_reuse", "published", "seconds", "ram_peak_mb", "live_unchanged")}, ensure_ascii=False))
    tracemalloc.stop()
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
