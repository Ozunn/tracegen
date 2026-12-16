"""TG-SCALE-05. Tiene solo i pezzi chiusi e ristampa il diagnostico."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.flex_split import exact_cuts
from studio.services.oracle_porte_verify import _flex, _morph, _tokens, judge
from studio.services.pack_intake import load_pack
from studio.services.porte_constituent import closed_complement, closed_predicate, closed_subject
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import LETTERS, empty_families, place_door
from studio.services.scale_measures import density
from studio.services.scale_search import grow_verified

OUT = ROOT / "Esperimenti" / "tg_scale_05"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACKS = [
    ARCHIVE / "TRACEGEN_PACK_001_1000.zip",
    ARCHIVE / "TRACEGEN_PACK_002_1100.zip",
    ARCHIVE / "TRACEGEN_PACK_003_1000.zip",
    ARCHIVE / "TRACEGEN_PACK_004_1000_RISCarica.zip",
]
LIVE = ROOT / "studio" / "data" / "project.json"
RULES = "tg-scale-05-costituenti"
WITNESSES = [
    ("Le storie di famiglia", "abbiamo", "attenzione alle voci più deboli."),
    ("I cambiamenti di vita ridipingono le", "abbandonano", "contributi meritevoli."),
    ("La curiosità verso se stessi rivela", "vale", "il tempo delle interpretazioni altrui."),
]


def _closed(parts: list[str]) -> bool:
    return (
        closed_subject(_tokens(parts[0]), _morph, _flex)
        and closed_predicate(_tokens(parts[1]), _morph)
        and closed_complement(_tokens(parts[2]), _morph, _flex)
    )


def _collect(rows: list[dict]) -> list[dict]:
    kept = []
    for row in rows:
        text = str(row.get("text") or "")
        for cut in exact_cuts(text):
            parts = cut["parts"]
            if _closed(parts):
                kept.append({"id": row.get("id"), "text": text, "fragments": parts})
    return kept


def _diverse(rows: list[dict]) -> list[dict]:
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        grouped.setdefault(str(row.get("id")), []).append(row)
    chosen_all = []
    for group in grouped.values():
        group.sort(key=lambda row: (len(row["fragments"][1].split()), row["fragments"][1]))
        taken: list[str] = []
        kept = []
        for row in group:
            parts = row["fragments"]
            if any(
                part != other and (
                    other.startswith(part + " ") or other.endswith(" " + part) or (" " + part + " ") in other
                    or part.startswith(other + " ") or part.endswith(" " + other) or (" " + other + " ") in part
                )
                for part in parts for other in taken
            ):
                continue
            kept.append(row)
            taken.extend(parts)
            if len(kept) == 3:
                break
        chosen_all.extend(kept)
    return chosen_all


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


def _audit(doors: list[list[list[str]]]) -> dict:
    bad = []
    judged = 0
    for door in doors:
        for triple in product(*door):
            judged += 1
            row = judge(*triple, "N")
            if row["formal"] != "FORMAL_PASS":
                bad.append({"triple": triple, "formal": row["formal"], "reasons": row["formal_reasons"]})
                if len(bad) >= 12:
                    return {"judged": judged, "bad": bad, "ok": False}
    return {"judged": judged, "bad": bad, "ok": not bad}


def main() -> int:
    started = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evidence").mkdir(exist_ok=True)
    live_before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    loaded = [load_pack(path) for path in PACKS]
    rows = [row for pack in loaded for row in pack["rows"]]
    closed = _diverse(_collect(rows))
    doors = _fill(closed)
    families = empty_families()
    for index, banks in enumerate(doors):
        place_door(families, families[index]["letter"], banks)
    counts = density(families) if doors else {"words_printed": 0, "distinct_fragments": 0, "words_per_text_page": 0, "forms_mean": 0}
    audit = _audit(doors)
    witnesses = []
    for parts in WITNESSES:
        row = judge(*parts, "N")
        witnesses.append({"parts": parts, "formal": row["formal"], "reasons": row["formal_reasons"]})
    live_after = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    report = {
        "closed_cuts": len(closed),
        "doors": len(doors),
        "counts": counts,
        "audit": audit,
        "witnesses": witnesses,
        "live_unchanged": live_before == live_after,
        "admitted": 0,
        "pack_sha256": [pack["sha256"] for pack in loaded],
        "seconds": round(time.time() - started, 1),
    }
    pdf = None
    if doors and audit["ok"] and all(item["formal"] == "FORMAL_FAIL" for item in witnesses):
        cover = f"DIAGNOSTICO · {len(doors)} porte di lavoro · non ammesso"
        made = render(
            OUT / "job", families, cover, "Pezzi chiusi. Nessuna frase e' ammessa.",
            pdf_name="Oracolo_TG_SCALE_05_DIAGNOSTICO.pdf",
            title="L’Oracolo delle tracce — TG-SCALE-05 · DIAGNOSTICO",
        )
        if made.get("ok"):
            pdf_path = Path(made["pdf"])
            pdf_sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
            snapshot = {
                "schema": "tracegen_tg_scale_05_snapshot_v1",
                "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
                "mode": "TG_SCALE_05_DIAGNOSTICO",
                "footer": "Prova diagnostica TG-SCALE-05, non versione ufficiale.",
                "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
                "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
                "rules_version": RULES, "input_sha256": loaded[3]["sha256"], "pdf_sha256": pdf_sha,
                "domains": [{"letter": LETTERS[index], "sizes": [len(bank) for bank in door]} for index, door in enumerate(doors)],
            }
            (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_05_DIAGNOSTICO.pdf")
            pdf = {"sha256": pdf_sha, "snapshot_id": snapshot["snapshot_id"]}
    report["pdf"] = pdf
    (OUT / "evidence" / "D03_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"doors": len(doors), "words": counts.get("words_printed"), "audit": audit["ok"], "pdf": bool(pdf), "seconds": report["seconds"]}, ensure_ascii=False))
    return 0 if pdf else 1


if __name__ == "__main__":
    raise SystemExit(main())
