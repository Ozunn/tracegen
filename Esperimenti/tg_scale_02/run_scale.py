"""TG-SCALE-02. Legge il vivo e scrive solo in questa cartella."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services.exclusion_registry import active_form_keys
from studio.services.oracle_24_render import PACKAGE
from studio.services.oracle_porte_verify import judge
from studio.services.pack_intake import classify, load_pack, stage
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import empty_families, place_door
from studio.services.scale_job_check import RULES_VERSION
from studio.services.scale_measures import density
from studio.services.scale_search import compare_small, grow_verified

LIVE = ROOT / "studio" / "data" / "project.json"
PACK = ROOT / "Must review" / "da smistare" / "TRACEGEN_PACK_001_1000.zip"
OUT = ROOT / "Esperimenti" / "tg_scale_02"
SEEDS = PACKAGE / "editoriale" / "seed_anchors.jsonl"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fold(text: str) -> str:
    return " ".join(str(text).casefold().split())


def _thought(ident: str, origin: str, text: str, parts: list[str], intent: str) -> dict | None:
    if len(parts) != 3 or " ".join(parts) != text:
        return None
    return {"id": ident, "origin": origin, "text": text, "fragments": parts, "intent": intent or "RIFLESSIONE"}


def _judge_many(rows: list[dict]) -> dict:
    formal = Counter()
    lemmas = Counter()
    middles = Counter()
    for row in rows:
        parts = row["fragments"]
        middles[parts[1]] += 1
        verdict = judge(parts[0], parts[1], parts[2], "N")
        formal[verdict["formal"]] += 1
        if verdict.get("lemma"):
            lemmas[verdict["lemma"]] += 1
    return {
        "input": len(rows),
        "formal": dict(formal),
        "distinct_middles": len(middles),
        "distinct_lemmas": len(lemmas),
        "admitted": 0,
    }


def _fill(rows: list[dict], doors: int = 8) -> list[list[list[str]]]:
    pool = list(rows)
    found = []
    for _ in range(doors):
        domain = grow_verified(pool, 20, repairs=24, max_paths=8000)
        banks = domain.get("banks") or [[], [], []]
        if not domain.get("verified") or any(len(bank) < 3 for bank in banks):
            break
        found.append(banks)
        used = {part for bank in banks for part in bank}
        pool = [row for row in pool if not any(part in used for part in row["fragments"])]
    return found


def main() -> int:
    started = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    before = _sha(LIVE)
    project = json.loads(LIVE.read_text(encoding="utf-8"))
    phrases = [row for row in project.get("phrases") or [] if isinstance(row, dict)]
    known = {_fold(row.get("text")) for row in phrases}
    blacklist = active_form_keys(project)
    tokens = [row for row in project.get("tokens") or [] if isinstance(row, dict)]
    by_phrase: dict[str, list] = {}
    for token in tokens:
        by_phrase.setdefault(str(token.get("phrase_id")), []).append(token)
    recoverable = 0
    for group in by_phrase.values():
        group.sort(key=lambda item: int(item.get("pos") or 0))
        roles = [str(item.get("role") or "") for item in group]
        if "VERB" in roles and roles.index("VERB") > 0 and roles.index("VERB") < len(roles) - 1:
            recoverable += 1
    lot_122 = []
    for row in phrases:
        if row.get("staging_lot") != "alias_b001_01":
            continue
        parts = [str(part) for part in row.get("parts_proposal") or []]
        made = _thought(str(row.get("id")), "libreria_122", str(row.get("text") or ""), parts, "RIFLESSIONE")
        if made:
            lot_122.append(made)
    seeds = []
    for line in SEEDS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        made = _thought(str(row.get("anchor_id")), str(row.get("door")), row["text"], list(row["fragments"]), row.get("intent") or "")
        if made:
            seeds.append(made)
            known.add(_fold(row["text"]))
    loaded = load_pack(PACK)
    pack_rows = loaded["rows"]
    for row in pack_rows:
        row["text"] = str(row["text"])
    grouped = classify(pack_rows, known, blacklist)
    staged = stage(OUT / "staging", grouped["accepted"], loaded["sha256"])
    accepted = []
    for row in grouped["accepted"]:
        made = _thought(row["id"], str(row.get("origin_family_id")), row["text"], list(row["parts"]), row.get("intent") or "")
        if made:
            accepted.append(made)
    pools = {
        "A_semi": seeds,
        "B_preesistente": lot_122,
        "C_preesistente_e_pack": lot_122 + accepted,
    }
    measured = {name: _judge_many(rows) for name, rows in pools.items()}
    widths = {}
    for name, rows in pools.items():
        widths[name] = {}
        for width in (3, 10, 20):
            domain = grow_verified(rows, width, repairs=24, max_paths=8000)
            widths[name][str(width)] = {
                "verified": bool(domain.get("verified")),
                "paths": domain.get("paths"),
                "formal": domain.get("formal"),
                "sizes": [len(bank) for bank in domain.get("banks") or []],
                "admitted": 0,
            }
    sample = compare_small(accepted[:12] or seeds[:6], 6)
    doors = _fill(accepted)
    families = empty_families()
    for index, banks in enumerate(doors):
        place_door(families, families[index]["letter"], banks)
    counts = density(families)
    middles = Counter(row["fragments"][1] for row in accepted)
    prep_like = sum(1 for text in middles if text.split()[-1].casefold() in {"da", "di", "a", "prima"})
    (OUT / "evidence").mkdir(exist_ok=True)
    report = {
        "pack_sha256": loaded["sha256"],
        "pack_rows": len(pack_rows),
        "rejected": grouped["rejected"],
        "blacklist_observed_not_a_sentence_veto": grouped["blacklist_observed"],
        "staging": staged,
        "phrases": len(phrases),
        "without_cut": len(phrases) - len(lot_122),
        "recoverable_verb_between": recoverable,
        "alias_drafts_not_approved": sum(1 for row in (project.get("aliases") or {}).values() if isinstance(row, dict) and str(row.get("status") or "").upper() == "BOZZA"),
        "pools": measured,
        "widths": widths,
        "compare_small": sample,
        "doors": len(doors),
        "density": {key: counts[key] for key in ("forms_min", "forms_mean", "forms_median", "forms_max", "forms_global_over_pages", "words_per_text_page", "words_printed", "words_content", "words_function", "distinct_fragments", "words_per_position", "fragments_per_position", "duplicate_fragments", "near_duplicates")},
        "centers": {"distinct": len(middles), "prep_like": prep_like},
        "admitted": 0,
        "live_sha_before": before,
    }
    (OUT / "evidence" / "misure.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    cover = f"DIAGNOSTICO · {len(doors)} porte di lavoro · non ammesso"
    gesture = "Domini verificati senza errori formali noti. Il non deciso non e' stampato come compatibile. Nessuna frase e' ammessa."
    made = render(
        OUT / "job", families, cover, gesture,
        pdf_name="Oracolo_TG_SCALE_02_DIAGNOSTICO.pdf",
        title="L’Oracolo delle tracce — TG-SCALE-02 · DIAGNOSTICO",
    )
    if not made.get("ok"):
        print(json.dumps(made, ensure_ascii=False))
        return 1
    pdf_sha = _sha(made["pdf"])
    manifest = json.loads(Path(made["manifest"]).read_text(encoding="utf-8"))
    snapshot = {
        "schema": "tracegen_tg_scale_02_snapshot_v1",
        "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
        "mode": "TG_SCALE_02_DIAGNOSTICO",
        "footer": "Prova diagnostica TG-SCALE-02, non versione ufficiale.",
        "diagnostic": True,
        "production_allowed": False,
        "certified": False,
        "current": False,
        "author": "ASSENTE",
        "gpt": "ASSENTE",
        "admitted": 0,
        "rules_version": RULES_VERSION,
        "input_sha256": loaded["sha256"],
        "pdf_sha256": pdf_sha,
        "domains": [{"letter": families[index]["letter"], "sizes": [len(bank) for bank in banks]} for index, banks in enumerate(doors)],
        "formal_note": "Solo incroci verificati senza FAIL e senza UNKNOWN sono nel PDF.",
        "manifest_pages": len(manifest),
    }
    (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_02_DIAGNOSTICO.pdf")
    after = _sha(LIVE)
    report["pdf_sha256"] = pdf_sha
    report["snapshot_id"] = snapshot["snapshot_id"]
    report["live_same"] = before == after
    report["seconds"] = round(time.time() - started, 1)
    (OUT / "evidence" / "misure.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"doors": len(doors), "pdf": pdf_sha, "live_same": report["live_same"], "seconds": report["seconds"], "widths": widths["C_preesistente_e_pack"]}, ensure_ascii=False))
    return 0 if report["live_same"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
