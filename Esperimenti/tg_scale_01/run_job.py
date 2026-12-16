"""Costruisce il job TG-SCALE-01 dal patrimonio dei 72 semi. Non importa e non mescola il vivo."""
from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Esperimenti" / "tg_scale_01" / "job"


def _load_seeds() -> list[dict]:
    from studio.services.oracle_24_render import PACKAGE

    rows = []
    for line in (PACKAGE / "editoriale" / "seed_anchors.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        raw = json.loads(line)
        rows.append({
            "id": str(raw["anchor_id"]),
            "text": str(raw["text"]),
            "origin": str(raw["door"]),
            "intent": str(raw["intent"]),
            "fragments": [str(part) for part in raw["fragments"]],
        })
    return rows


def main() -> None:
    import sys
    sys.path.insert(0, str(ROOT))
    from studio.services import scale_diagnostic as book
    from studio.services.oracle_24_render import PACKAGE
    from studio.services.scale_domain import (
        empty_families,
        place_door,
        printed_counts,
        provenance_counter,
        sample_banks,
        search_cube,
        witnesses,
    )

    live = ROOT / "studio" / "data" / "project.json"
    before = hashlib.sha256(live.read_bytes()).hexdigest()
    seeds = _load_seeds()
    doors = []
    used_ids: set[str] = set()
    used_parts: set[str] = set()
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    for letter in letters[:8]:
        available = [
            item for item in seeds
            if item["id"] not in used_ids and all(part not in used_parts for part in item["fragments"])
        ]
        found = search_cube(available, budget=30)
        if found is None or found["formal"]["FORMAL_FAIL"]:
            break
        doors.append((letter, found))
        used_ids.update(item["id"] for item in found["thoughts"])
        for bank in found["banks"]:
            used_parts.update(bank)
    if not doors:
        raise SystemExit("nessun cubo 3x3x3 nel patrimonio dei semi")
    wide = None
    sampled = sample_banks(seeds, 10)
    if sampled is not None:
        from studio.services.scale_domain import score_banks
        scored = score_banks(sampled)
        wide = {"width": 10, "paths": scored["paths"], "formal": scored["formal"], "printed": False}
    families = empty_families()
    for letter, found in doors:
        place_door(families, letter, found["banks"])
    populated = len(doors)
    cover = f"DIAGNOSTICO · {populated} porte di lavoro · non ammesso"
    gesture = (
        f"Questa prova mostra {populated} domini di lavoro, costruiti da semi reali. "
        "Le altre porte sono vuote. Nessuna frase e' ammessa."
    )
    rendered = book.render(OUT, families, cover, gesture)
    if not rendered.get("ok"):
        raise SystemExit(rendered.get("detail") or rendered)
    pdf = rendered["pdf"]
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    manifest = json.loads(rendered["manifest"].read_text(encoding="utf-8"))
    text_pages = [page for page in manifest if page.get("kind") == "text"]
    words = sum(int(page.get("words") or 0) for page in text_pages)
    all_banks = [part for _, found in doors for bank in found["banks"] for part in bank]
    counts = printed_counts([all_banks, [], []])
    snapshot = {
        "snapshot_id": uuid.uuid4().hex,
        "schema": "tracegen_tg_scale_01_snapshot_v1",
        "diagnostic": True,
        "production_allowed": False,
        "certified": False,
        "current": False,
        "author": "ASSENTE",
        "gpt": "ASSENTE",
        "admitted": 0,
        "input": "seed_anchors.jsonl",
        "input_sha256": hashlib.sha256((PACKAGE / "editoriale" / "seed_anchors.jsonl").read_bytes()).hexdigest(),
        "thought_ids": [item["id"] for _, door in doors for item in door["thoughts"]],
        "origins": sorted({item["origin"] for _, door in doors for item in door["thoughts"]}),
        "formal": {
            "FORMAL_PASS": sum(door["formal"]["FORMAL_PASS"] for _, door in doors),
            "FORMAL_FAIL": sum(door["formal"]["FORMAL_FAIL"] for _, door in doors),
            "FORMAL_UNKNOWN": sum(door["formal"]["FORMAL_UNKNOWN"] for _, door in doors),
        },
        "paths": sum(door["paths"] for _, door in doors),
        "sets_judged": sum(door["sets_judged"] for _, door in doors),
        "doors": [
            {"letter": letter, "formal": door["formal"], "paths": door["paths"], "origins": sorted({item["origin"] for item in door["thoughts"]})}
            for letter, door in doors
        ],
        "width_10": wide,
        "populated_doors": populated,
        "pdf_sha256": digest,
        "pdf_pages": 100,
        "manifest_text_pages": len(text_pages),
        "manifest_words": words,
        "words_per_text_page": round(words / 72, 2),
        "printed": counts,
        "provenance_counter_admitted": provenance_counter()["admitted"],
        "witnesses": witnesses(),
        "live_project_sha256_before": before,
        "b001_pdf_sha256_not_copied": "d7b80186100c90188c30ae28ac1f69414c9fd7cb4bff79b94ac0f3a3c3573b0a",
    }
    snapshot["live_project_sha256_after"] = hashlib.sha256(live.read_bytes()).hexdigest()
    (OUT / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    book.publish(OUT, snapshot)
    print(json.dumps({
        "pdf": digest,
        "formal": snapshot["formal"],
        "paths": snapshot["paths"],
        "doors": populated,
        "words_per_text_page": snapshot["words_per_text_page"],
        "live_same": snapshot["live_project_sha256_before"] == snapshot["live_project_sha256_after"],
        "sets": snapshot["sets_judged"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
