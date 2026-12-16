"""TG-SCALE-06. Conta il senso tipato e, se manca, stampa solo la prova formale."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import judge
from studio.services.pack_intake import load_pack
from studio.services.page_fit import text_fit
from studio.services.porte_traits import property_result
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import LETTERS, empty_families, place_door
from studio.services.scale_measures import density
from studio.services.scale_search import grow_verified

OUT = ROOT / "Esperimenti" / "tg_scale_06"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACKS = [
    ARCHIVE / "TRACEGEN_PACK_001_1000.zip",
    ARCHIVE / "TRACEGEN_PACK_002_1100.zip",
    ARCHIVE / "TRACEGEN_PACK_003_1000.zip",
    ARCHIVE / "TRACEGEN_PACK_004_1000_RISCarica.zip",
    ARCHIVE / "TRACEGEN_PACK_005_1000.zip",
]
LIVE = ROOT / "studio" / "data" / "project.json"


def _canon(text: str) -> str:
    return " ".join(str(text or "").casefold().split())


def _thought(row: dict, lot: str) -> dict | None:
    parts = row.get("parts")
    text = str(row.get("text") or "")
    if not isinstance(parts, list) or len(parts) != 3 or " ".join(str(part) for part in parts) != text:
        return None
    pieces = [str(part) for part in parts]
    if not all(piece and piece.strip() == piece for piece in pieces):
        return None
    return {"id": row.get("id"), "text": text, "fragments": pieces, "lot_id": lot, "intent": row.get("intent")}


def _fill(thoughts: list[dict]) -> list[list[list[str]]]:
    used: set[str] = set()
    doors = []
    for _ in range(24):
        available = [row for row in thoughts if not any(part in used for part in row["fragments"])]
        placed = None
        for width in (20, 10, 3):
            domain = grow_verified(available, width, repairs=8, max_paths=8000)
            banks = domain.get("banks") or [[], [], []]
            if domain.get("verified") and all(len(bank) >= 3 for bank in banks):
                placed = banks
                break
        if not placed:
            break
        doors.append(placed)
        for bank in placed:
            used.update(bank)
    return doors


def main() -> int:
    started = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evidence").mkdir(exist_ok=True)
    live_before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    loaded = [load_pack(path) for path in PACKS]
    witnesses = json.loads((OUT / "TRACEGEN_D03_TESTIMONI_GPT.json").read_text(encoding="utf-8"))
    results = []
    blocked_text = set()
    for row in witnesses["witnesses"]:
        judged = judge(row["parts"][0], row["parts"][1], row["parts"][2], row["structure"])
        got = property_result(judged, row)
        results.append({"id": row["id"], "expected": row["expected"], "got": got, "formal": judged["formal"], "semantic": judged["semantic"]})
        if row["expected"] in {"FORMAL_FAIL", "FAIL", "NOT_POSITIVE_WITHOUT_EVIDENCE"}:
            blocked_text.add(_canon(row["text"]))
    (OUT / "evidence" / "D03_WITNESSES_RESULTS.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in results), encoding="utf-8",
    )
    texts = []
    thoughts = []
    formal = Counter()
    typed_rows = []
    for pack in loaded:
        for row in pack["rows"]:
            texts.append(_canon(row.get("text")))
            thought = _thought(row, pack["lot_id"])
            if thought is None or _canon(thought["text"]) in blocked_text:
                continue
            judged = judge(*thought["fragments"], "N")
            formal[judged["formal"]] += 1
            if judged["semantic"] == "SEMANTIC_TYPED_PASS" and judged["formal"] == "FORMAL_PASS":
                typed_rows.append({"id": thought["id"], "lot": pack["lot_id"], "lemma": judged["lemma"]})
            if judged["formal"] == "FORMAL_PASS":
                thoughts.append(thought)
    doors = _fill(thoughts)
    families = empty_families()
    for index, banks in enumerate(doors):
        place_door(families, families[index]["letter"], banks)
    counts = density(families) if doors else {"words_printed": 0, "distinct_fragments": 0, "words_per_text_page": 0, "forms_mean": 0}
    fits = []
    for door in doors:
        fits.append([text_fit(bank).get("fits") for bank in door])
    live_after = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    joined = "".join(pack["sha256"] for pack in loaded)
    input_sha = hashlib.sha256(joined.encode("utf-8")).hexdigest()
    report = {
        "mode": "FORMAL_ONLY",
        "typed_primary_and_formal": typed_rows,
        "typed_count": len(typed_rows),
        "formal_primary": dict(formal),
        "exact_normalized_duplicates": sum(count - 1 for count in Counter(texts).values() if count > 1),
        "thoughts_formal_pass": len(thoughts),
        "doors": len(doors),
        "counts": counts,
        "page_fit": fits,
        "witnesses_missed": [row["id"] for row in results if row["got"] != row["expected"]],
        "live_unchanged": live_before == live_after,
        "admitted": 0,
        "input_sha256": input_sha,
        "seconds": round(time.time() - started, 1),
        "blocker": "Manca un cubo 3x3x3 con senso tipato: i passaggi tipati primari sono meno di nove e non condividono un frame.",
    }
    pdf = None
    if doors and not report["witnesses_missed"]:
        cover = f"FORMALE SOLTANTO · {len(doors)} porte · senso tipato non dimostrato"
        made = render(
            OUT / "job", families, cover, "Prova formale. Il senso tipato non e' dimostrato.",
            pdf_name="Oracolo_TG_SCALE_06_FORMALE.pdf",
            title="L’Oracolo delle tracce — TG-SCALE-06 · FORMALE SOLTANTO",
        )
        if made.get("ok"):
            pdf_path = Path(made["pdf"])
            pdf_sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
            snapshot = {
                "schema": "tracegen_tg_scale_06_snapshot_v1",
                "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
                "mode": "TG_SCALE_06_FORMAL_ONLY",
                "footer": "Prova formale TG-SCALE-06, non versione ufficiale. Il senso tipato non e' dimostrato.",
                "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
                "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
                "rules_version": "tg-scale-06-formale", "input_sha256": input_sha, "pdf_sha256": pdf_sha,
                "source_state": "STAGING_IMPORTED",
                "domains": [{"letter": LETTERS[index], "sizes": [len(bank) for bank in door]} for index, door in enumerate(doors)],
            }
            (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_06_FORMALE.pdf")
            pdf = {"sha256": pdf_sha, "snapshot_id": snapshot["snapshot_id"]}
    report["pdf"] = pdf
    (OUT / "evidence" / "D03_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"doors": len(doors), "words": counts.get("words_printed"), "typed": len(typed_rows), "missed": report["witnesses_missed"], "pdf": bool(pdf), "seconds": report["seconds"]}, ensure_ascii=False))
    return 0 if pdf else 1


if __name__ == "__main__":
    raise SystemExit(main())
