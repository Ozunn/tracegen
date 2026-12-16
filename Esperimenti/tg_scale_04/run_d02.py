"""D02: tre pack sulla stessa copia, tagli esatti, resa comparata. Il vivo non si scrive."""
from __future__ import annotations

import hashlib
import json
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT))

from studio.services.flex_pool import as_thoughts, register
from studio.services.oracle_24_render import PACKAGE
from studio.services.oracle_porte_verify import _verb, judge
from studio.services.pack_intake import import_onto, load_pack
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import LETTERS, empty_families, place_door
from studio.services.scale_job_check import RULES_VERSION
from studio.services.scale_measures import density
from studio.services.scale_search import grow_verified

OUT = ROOT / "Esperimenti" / "tg_scale_04"
LIVE = ROOT / "studio" / "data" / "project.json"
PACKS = [
    ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_PACK_001_1000.zip",
    ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_PACK_002_1100.zip",
    ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_PACK_003_1000.zip",
]


def _canon(text: str) -> str:
    return " ".join(str(text).casefold().split())


def _read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _thought(row: dict, lot: str) -> dict:
    return {
        "id": row.get("id"),
        "text": str(row.get("text") or ""),
        "intent": row.get("intent"),
        "concept_id": row.get("concept_id"),
        "origin": row.get("origin_family_id") or row.get("origin") or lot,
        "origin_family_id": row.get("origin_family_id"),
        "provenance": row.get("provenance"),
        "rights_state": row.get("rights_state"),
        "parts": row.get("parts") or row.get("parts_proposal"),
        "alternative_cuts": row.get("alternative_cuts") or [],
        "contract_id": row.get("contract_id") or "ASSENTE",
        "lot_id": lot,
        "version": "1",
    }


def _primary(rows: list[dict]) -> list[dict]:
    found = []
    for row in rows:
        parts = row.get("parts")
        text = str(row.get("text") or "")
        if isinstance(parts, list) and len(parts) == 3 and " ".join(str(part) for part in parts) == text:
            pieces = [str(part) for part in parts]
            if all(piece and piece.strip() == piece for piece in pieces):
                found.append({**row, "fragments": pieces})
    return found


def _diverse(rows: list[dict]) -> list[dict]:
    """Più tagli dello stesso pensiero, mai un pezzo contenuto in un altro già scelto."""
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        grouped.setdefault(str(row.get("thought_id") or row.get("id")), []).append(row)
    kept = []
    for group in grouped.values():
        group.sort(key=lambda row: (len(row["fragments"][1].split()), row["fragments"][1]))
        chosen: list[dict] = []
        taken: list[str] = []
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
            chosen.append(row)
            taken.extend(parts)
            if len(chosen) == 3:
                break
        kept.extend(chosen)
    return kept


def _supported(cuts: list[dict], source: dict[str, dict]) -> list[dict]:
    rows = []
    for row in as_thoughts(cuts, source):
        verb = _verb(row["fragments"][1], "Fin")
        if verb and verb.get("lemma") and verb.get("number"):
            rows.append(row)
    return _diverse(rows)


def _fill(thoughts: list[dict]) -> list[list[list[str]]]:
    used: set[str] = set()
    doors = []
    for _ in range(24):
        available = [row for row in thoughts if not any(part in used for part in row["fragments"])]
        placed = None
        for width in (50, 20, 10, 3):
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


def _lengths(cuts: list[dict]) -> dict:
    buckets = [Counter(), Counter(), Counter()]
    structures = Counter()
    for cut in cuts:
        for role, part in enumerate(cut["parts"]):
            buckets[role][len(part.split())] += 1
        verb = _verb(cut["parts"][1], "Fin")
        structures["supportata" if verb and verb.get("lemma") and verb.get("number") else "da_classificare"] += 1
    return {
        "per_ruolo": [{str(k): v for k, v in sorted(bucket.items())} for bucket in buckets],
        "strutture": dict(structures),
    }


def main() -> int:
    started = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evidence").mkdir(exist_ok=True)
    live_before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    loaded = [load_pack(path) for path in PACKS]
    copy = {"phrases": [], "snapshot_id": "vecchio", "pipeline": {}}
    folder = OUT / "staging"
    folder.mkdir(exist_ok=True)
    imported = []
    for pack in loaded:
        result = import_onto(copy, pack["rows"], pack["lot_id"], pack["sha256"], folder)
        imported.append({"lot": pack["lot_id"], "ok": result.get("ok"), "inserted": result.get("inserted"), "rows": len(pack["rows"])})
    (folder / "project.json").write_text(json.dumps({"n": len(copy["phrases"])}), encoding="utf-8")
    reloaded_n = json.loads((folder / "project.json").read_text(encoding="utf-8"))["n"]
    kept = json.loads(json.dumps(copy))
    journal_undo = __import__("studio.services.alias_lot_journal", fromlist=["undo"]).undo
    undone = journal_undo(kept, loaded[1]["lot_id"], data_dir=folder)
    remaining = Counter(row["staging_lot"] for row in kept["phrases"])
    live_after = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    live = json.loads(LIVE.read_text(encoding="utf-8"))
    phrases = [row for row in live.get("phrases") or [] if isinstance(row, dict)]
    by_status = Counter(str(row.get("status")) for row in phrases)
    staging = [row for row in phrases if row.get("staging_lot") == "alias_b001_01"]
    imported_cards = [row for row in phrases if row.get("status") == "imported"]
    seeds = _read_jsonl(PACKAGE / "editoriale" / "seed_anchors.jsonl")
    reserve = _read_jsonl(ROOT / "Esperimenti" / "alias_b001_02" / "data" / "alias_output.jsonl")
    texts = {
        "libreria": {_canon(row.get("text")) for row in phrases},
        "semi": {_canon(row.get("text")) for row in seeds},
        "riserva": {_canon(row.get("text") or row.get("alias")) for row in reserve},
        "staging": {_canon(row.get("text")) for row in staging},
    }
    for index, pack in enumerate(loaded):
        texts[pack["lot_id"]] = {_canon(row.get("text")) for row in pack["rows"]}
    pack_thoughts = [_thought(row, pack["lot_id"]) for pack in loaded for row in pack["rows"]]
    historical = []
    for row in staging:
        historical.append(_thought(row, "alias_b001_01"))
    for row in seeds:
        historical.append(_thought({"id": row.get("id"), "text": row.get("text"), "origin": "seme"}, "semi"))
    for index, row in enumerate(reserve):
        historical.append(_thought({"id": row.get("id") or f"riserva-{index}", "text": row.get("text") or row.get("alias"), "origin": "riserva"}, "riserva"))
    for row in imported_cards:
        historical.append(_thought(row, "libreria_importata"))
    groups = {
        "A": [row for row in pack_thoughts if row["lot_id"] == loaded[0]["lot_id"]],
        "B": pack_thoughts,
        "C": pack_thoughts,
        "D": pack_thoughts + historical,
    }
    reports = {}
    best = None
    for name, rows in groups.items():
        distinct = len({_canon(row["text"]) for row in rows if row.get("text")})
        primary = _primary(rows)
        pooled = register(rows if name in {"C", "D"} else [])
        cuts = pooled.get("cuts") or []
        source = {str(row.get("id")): row for row in rows}
        printable_rows = _primary(rows) if name in {"A", "B"} else _supported(cuts, source)
        search_rows = printable_rows
        search_note = "completo"
        if len(search_rows) > 4000:
            step = max(1, len(search_rows) // 4000)
            search_rows = [search_rows[index] for index in range(0, len(search_rows), step)][:4000]
            search_note = "campione_uniforme_4000_il_registro_resta_intero"
        doors = _fill(search_rows) if search_rows else []
        families = empty_families()
        for index, banks in enumerate(doors):
            place_door(families, families[index]["letter"], banks)
        counts = density(families) if doors else {"words_printed": 0, "distinct_fragments": 0, "words_per_text_page": 0, "forms_mean": 0}
        reports[name] = {
            "thoughts_distinct": distinct,
            "input_rows": len(rows),
            "primary_cuts": len(primary),
            "theoretical_cuts": pooled.get("theoretical", 0) if name in {"C", "D"} else len(primary),
            "enumerated_cuts": len(cuts) if name in {"C", "D"} else len(primary),
            "dropped": pooled.get("dropped", {}),
            "fragments_distinct": pooled.get("fragments", 0) if name in {"C", "D"} else None,
            "supported_for_current_judge": len(printable_rows),
            "search_pool": search_note,
            "doors": len(doors),
            "words_printed": counts["words_printed"],
            "fragments_printed": counts["distinct_fragments"],
            "words_per_text_page": counts["words_per_text_page"],
            "forms_mean": counts["forms_mean"],
            "lengths": _lengths(cuts) if name in {"C", "D"} else {},
        }
        if best is None or counts["words_printed"] > best[0]:
            best = (counts["words_printed"], name, doors, counts)
    reasons = Counter()
    witnesses = []
    for row in _primary(pack_thoughts)[:300]:
        verdict = judge(row["fragments"][0], row["fragments"][1], row["fragments"][2], "N")
        formal = verdict.get("formal")
        reasons[formal] += 1
        if len(witnesses) < 24 and formal in {"FORMAL_FAIL", "FORMAL_UNKNOWN", "FORMAL_PASS"}:
            witnesses.append({
                "text": row["text"], "fragments": row["fragments"], "structure": row.get("contract_id"),
                "id": row.get("id"), "formal": formal, "reasons": verdict.get("formal_reasons"),
                "semantic": verdict.get("semantic"), "printable": verdict.get("printable"),
            })
    witnesses.append({
        "text": "Il coraggio dipende la volontà.", "fragments": ["Il coraggio", "dipende", "la volontà."],
        "structure": "N", "id": "testimone-reggenza", "formal": judge("Il coraggio", "dipende", "la volontà.", "N")["formal"],
        "reasons": ["reggenza"], "note": "errore noto, non deve diventare PASS",
    })
    funnel = {
        "libreria": len(phrases),
        "importate_senza_taglio": len(imported_cards),
        "staging_122": len(staging),
        "semi": len(seeds),
        "riserva": len(reserve),
        "stato": dict(by_status),
        "pack": imported,
        "sovrapposizioni": {
            "semi_in_libreria": len(texts["semi"] & texts["libreria"]),
            "riserva_in_libreria": len(texts["riserva"] & texts["libreria"]),
            "pack3_in_pack1": len(texts[loaded[2]["lot_id"]] & texts[loaded[0]["lot_id"]]),
            "pack3_in_pack2": len(texts[loaded[2]["lot_id"]] & texts[loaded[1]["lot_id"]]),
            "nota": "Non sommare questi insiemi.",
        },
        "import_copy": {
            "inserted_before_undo": sum(item.get("inserted") or 0 for item in imported),
            "persisted_marker": reloaded_n,
            "undo_removed": undone.get("removed"),
            "remaining_lots": dict(remaining),
        },
        "live_sha_before": live_before,
        "live_sha_after": live_after,
        "live_unchanged": live_before == live_after,
        "admitted": 0,
        "levels": {
            "1_originale": len(phrases),
            "2_importato_sulla_copia": sum(item.get("inserted") or 0 for item in imported),
            "3_candidato": sum(item.get("inserted") or 0 for item in imported),
            "4_profilato": reports["C"]["enumerated_cuts"],
            "5_evidenza_formale_campione": reasons.get("FORMAL_PASS", 0),
            "6_semantico_verificato": 0,
            "7_ammesso": 0,
        },
    }
    words, name, doors, counts = best
    pdf = None
    if doors:
        families = empty_families()
        for index, banks in enumerate(doors):
            place_door(families, families[index]["letter"], banks)
        cover = f"DIAGNOSTICO · {len(doors)} porte di lavoro · non ammesso"
        made = render(
            OUT / "job", families, cover, "Tagli flessibili. Nessuna frase e' ammessa.",
            pdf_name="Oracolo_TG_SCALE_04_DIAGNOSTICO.pdf",
            title="L’Oracolo delle tracce — TG-SCALE-04 · DIAGNOSTICO",
        )
        if made.get("ok"):
            pdf_path = Path(made["pdf"])
            pdf_sha = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
            snapshot = {
                "schema": "tracegen_tg_scale_04_snapshot_v1",
                "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
                "mode": "TG_SCALE_04_DIAGNOSTICO",
                "footer": "Prova diagnostica TG-SCALE-04, non versione ufficiale.",
                "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
                "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
                "rules_version": RULES_VERSION, "input_sha256": loaded[2]["sha256"], "pdf_sha256": pdf_sha,
                "domains": [{"letter": LETTERS[index], "sizes": [len(bank) for bank in door]} for index, door in enumerate(doors)],
            }
            (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
            if words >= 1370:
                publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_04_DIAGNOSTICO.pdf")
            pdf = {"sha256": pdf_sha, "words": words, "layout": name, "snapshot_id": snapshot["snapshot_id"]}
    evidence = OUT / "evidence"
    (evidence / "FUNNEL_D02.json").write_text(json.dumps(funnel, ensure_ascii=False, indent=2), encoding="utf-8")
    (evidence / "SPLIT_YIELD.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")
    (evidence / "STRUCTURE_INVENTORY.json").write_text(json.dumps(reports["D"]["lengths"], ensure_ascii=False, indent=2), encoding="utf-8")
    (evidence / "UNKNOWN_REASONS.json").write_text(json.dumps({"sample_primary": 300, "formal": dict(reasons)}, ensure_ascii=False, indent=2), encoding="utf-8")
    with (evidence / "D03_WITNESSES.jsonl").open("w", encoding="utf-8") as handle:
        for row in witnesses:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = {"import": imported, "undo": dict(remaining), "live": live_before == live_after, "best": {"layout": name, "words": words, "doors": len(doors)}, "pdf": pdf, "seconds": round(time.time() - started, 1)}
    (evidence / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
