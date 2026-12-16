"""TG-SCALE-08. Misura il pack casellario senza dichiarare un cubo bucato."""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import _morph, _tokens, judge
from studio.services.porte_contract import head_lemma, lexical_lemma
from studio.services.porte_traits import property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_08"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACK = ARCHIVE / "TRACEGEN_PACK_007_CASELLARIO.zip"
CORPUS = ARCHIVE / "TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
PREVIOUS = ROOT / "Esperimenti" / "tg_scale_07" / "job" / "families.json"
LIVE = ROOT / "studio" / "data" / "project.json"
WITNESSES = ROOT / "Esperimenti" / "tg_scale_06" / "TRACEGEN_D03_TESTIMONI_GPT.json"


def _canon(text: str) -> str:
    return " ".join(str(text or "").casefold().split())


def _lemma(text: str, role: str) -> str:
    tokens = _tokens(text)
    if role == "predicate":
        return lexical_lemma(tokens, _morph)
    return head_lemma(tokens, _morph)


def _surfaces(node, found: set[str]) -> None:
    if isinstance(node, dict):
        text = node.get("text")
        if isinstance(text, str):
            found.add(_canon(text))
        for value in node.values():
            _surfaces(value, found)
    elif isinstance(node, list):
        for item in node:
            _surfaces(item, found)


def _corpus() -> set[str] | None:
    if not CORPUS.exists():
        return None
    found: set[str] = set()
    with zipfile.ZipFile(CORPUS) as bundle:
        for name in bundle.namelist():
            if name.endswith(".json"):
                _surfaces(json.loads(bundle.read(name)), found)
    return found


def _judge_bank(subjects, verbs, objects):
    rows = []
    bad = 0
    for combo in itertools.product(subjects, verbs, objects):
        row = judge(combo[0]["text"], combo[1]["text"], combo[2]["text"], "N")
        good = (
            row["formal"] == "FORMAL_PASS"
            and row["semantic"] == "SEMANTIC_TYPED_PASS"
            and row.get("sense_id") == "custodire_ricordo"
        )
        bad += 0 if good else 1
        rows.append({"parts": [item["text"] for item in combo], "formal": row["formal"], "semantic": row["semantic"], "ok": good})
    return bad == 0, rows


def main() -> int:
    started = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evidence").mkdir(exist_ok=True)
    live_before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    with zipfile.ZipFile(PACK) as bundle:
        payload = json.loads(bundle.read("TRACEGEN_PACK_007_CASELLARIO.json"))
        readme = bundle.read("LEGGIMI.md").decode("utf-8")
    banks = payload["banks"]
    subjects, verbs, objects = banks["subject"], banks["predicate"], banks["object"]
    formal, semantic = Counter(), Counter()
    full = []
    for subject in subjects:
        for verb in verbs:
            for obj in objects:
                row = judge(subject["text"], verb["text"], obj["text"], "N")
                formal[row["formal"]] += 1
                semantic[row["semantic"]] += 1
                full.append(row)
    bare = { _lemma(item["text"], "predicate") for item in verbs if not item["text"].casefold().startswith("può ") }
    twins = [item["text"] for item in verbs if item["text"].casefold().startswith("può ") and _lemma(item["text"], "predicate") in bare]
    kept_verbs = [item for item in verbs if item["text"] not in twins]
    subject_heads = {_lemma(item["text"], "subject") for item in subjects}
    loops = [item["text"] for item in objects if _lemma(item["text"], "object") in subject_heads]
    kept_objects = [item for item in objects if item["text"] not in loops]
    rectangle_ok, proofs = _judge_bank(subjects, kept_verbs, kept_objects)
    known = _corpus()
    pieces = [item["text"] for item in subjects + verbs + objects]
    duplicates = [] if known is None else sorted(_canon(text) for text in pieces if _canon(text) in known)
    witnesses = json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]
    missed = []
    for row in witnesses:
        judged = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
        if property_result(judged, row) != row["expected"]:
            missed.append(row["id"])
    book = json.loads(PREVIOUS.read_text(encoding="utf-8"))
    placed = False
    if rectangle_ok and not duplicates and "FINE MANDATO TG-SCALE-08" in readme:
        place_door(book, "E", [[item["text"] for item in subjects], [item["text"] for item in kept_verbs], [item["text"] for item in kept_objects]])
        placed = True
    counts = density(book) if placed else {}
    live_after = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    report = {
        "schema": "tracegen_tg_scale_08_pack007_v1",
        "status": "PARTIAL",
        "cube_10": False,
        "reason": "40 giri a vuoto sulla stessa testa e 3 verbi che ripetono un nucleo gia presente",
        "combinations": len(full),
        "formal": dict(formal),
        "semantic": dict(semantic),
        "typed": semantic.get("SEMANTIC_TYPED_PASS", 0),
        "rectangle": [len(subjects), len(kept_verbs), len(kept_objects)],
        "rectangle_ok": rectangle_ok,
        "proofs": len(proofs),
        "twins": twins,
        "loops": loops,
        "verb_lemmas": sorted({_lemma(item["text"], "predicate") for item in verbs}),
        "subject_lemmas": sorted(subject_heads),
        "duplicates_against_p001_p006": duplicates,
        "corpus_available": known is not None,
        "witnesses_missed": missed,
        "door_placed": placed,
        "counts": counts,
        "admitted": 0,
        "class_version": "tg-scale-08-1",
        "live_unchanged": live_before == live_after,
        "marker": "FINE MANDATO TG-SCALE-08" in readme,
        "seconds": round(time.time() - started, 1),
    }
    if placed:
        cover = "CASELLARIO · 5 porte"
        footer = "Prova TG-SCALE-08. Nessuna approvazione umana. Non e' la versione ufficiale."
        made = render(OUT / "job", book, cover, footer, pdf_name="Oracolo_TG_SCALE_08.pdf", title="L’Oracolo delle tracce — TG-SCALE-08")
        report["pdf_render"] = made.get("ok")
        if made.get("ok"):
            pdf_path = Path(made["pdf"])
            pdf_sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
            snapshot = {
                "schema": "tracegen_tg_scale_08_snapshot_v1",
                "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
                "mode": "TG_SCALE_08_CASELLARIO",
                "footer": footer,
                "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
                "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
                "rules_version": "tg-scale-08-1",
                "input_sha256": hashlib.sha256(PACK.read_bytes()).hexdigest(),
                "pdf_sha256": pdf_sha, "source_state": "RAW_READ",
                "rectangle": report["rectangle"],
            }
            (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_08.pdf")
            report["pdf_sha256"] = pdf_sha
    (OUT / "evidence" / "PACK007_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "evidence" / "RECTANGLE_PROOFS.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in proofs), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "typed", "rectangle", "rectangle_ok", "twins", "loops", "duplicates_against_p001_p006", "witnesses_missed", "door_placed", "counts", "seconds")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
