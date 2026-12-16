"""Export campione live congelato per gold prep (sola lettura; no gold labels)."""
from __future__ import annotations

import json
import random
import time
import zipfile
from collections import Counter
from pathlib import Path

from studio.services.library_qa_scan import last_scan_summary
from studio.services.project_store import data_dir, load_project
from studio.tools.live_sample_lib import (
    build_universe,
    export_row,
    pick_challenges,
    proportional,
    sha256_bytes,
    tag_challenges,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "studio" / "out" / "goldprep"
SEED = 20261212
N_ACTIVE = 100
N_HIDDEN = 200


def _b000_note() -> dict:
    cert = (
        ROOT
        / "studio"
        / "data"
        / "corpus"
        / "batches"
        / "B000_seal_tagore"
        / "00_manifests"
        / "CERTIFIED.json"
    )
    info: dict = {"path": str(cert.relative_to(ROOT)).replace("\\", "/")}
    if cert.is_file():
        d = json.loads(cert.read_text(encoding="utf-8"))
        info.update(
            {
                "batch_id": d.get("batch_id"),
                "n_kept": d.get("n_kept"),
                "certified": d.get("certified"),
                "sha256_source": d.get("sha256_source"),
            }
        )
    qa = ROOT / "studio" / "data" / "reports" / "library_qa_residuals.json"
    info["residuals_report"] = (
        str(qa.relative_to(ROOT)).replace("\\", "/") if qa.is_file() else None
    )
    info["same_revision_as_live_residuals"] = (
        "NO: B000 certifica batch Tagore sigillato; "
        "residui QA sono sullo snapshot Libreria live attuale (792 frasi, "
        "Tagore+Laozi+Leonardo+Oracolo). I residui condividono la revisione "
        "live del campione (n_phrases=792), non il perimetro solo-B000."
    )
    return info


def _annotate_prob(
    rows: list[dict],
    pool: list[dict],
    place_prefix: str,
) -> None:
    for r in rows:
        src_pool = [x for x in pool if x["source"] == r["source"]]
        drawn = sum(1 for x in rows if x["source"] == r["source"])
        r["sampling_stratum"] = f"{place_prefix}|{r['source']}"
        r["inclusion_probability"] = (drawn / len(src_pool)) if src_pool else None
        r["sample_role"] = "probability"


def main() -> int:
    observed_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    proj = load_project()
    universe, snap = build_universe(proj)
    residual_ids = {
        str(r.get("id") or "")
        for r in (last_scan_summary().get("rows") or [])
        if r.get("id")
    }
    tag_challenges(universe, residual_ids)
    rng = random.Random(SEED)
    active = [r for r in universe if r["current_place"] == "ATTIVA"]
    hidden = [r for r in universe if r["current_place"] == "NON_ATTIVA"]
    uni_counts = Counter(f"{r['source']}|{r['current_place']}" for r in universe)
    samp_a = proportional(active, min(N_ACTIVE, len(active)), rng)
    samp_h = proportional(hidden, min(N_HIDDEN, len(hidden)), rng)
    _annotate_prob(samp_a, active, "prob_active")
    _annotate_prob(samp_h, hidden, "prob_hidden")
    already = {r["id"] for r in samp_a + samp_h}
    challenges = pick_challenges(universe, already, residual_ids, rng)
    selected = samp_a + samp_h + challenges
    selected.sort(
        key=lambda r: (0 if r.get("sample_role") == "probability" else 1, r.get("n") or 0, r["id"])
    )
    export_rows = [export_row(r, snap, observed_at) for r in selected]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jsonl_path = OUT_DIR / "live_library_sample.jsonl"
    with jsonl_path.open("w", encoding="utf-8", newline="\n") as f:
        for row in export_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    export_hash = sha256_bytes(jsonl_path.read_bytes())
    role_counts = Counter(r.get("sample_role") for r in selected)
    place_counts = Counter(r["current_place"] for r in selected)
    src_counts = Counter(r["source"] for r in selected)
    challenge_tag_counts = Counter(
        t for r in selected for t in (r.get("challenge_tags") or [])
    )
    missing = {
        "library_locks_in_universe": sum(1 for r in universe if r["library_lock"]),
        "alias_locks_in_universe": sum(1 for r in universe if r["alias_lock"]),
        "note_locks": (
            "Nessun Lock Libreria/Alias attivo nello snapshot live; "
            "strato challenge_lock vuoto."
        ),
        "active_available": len(active),
        "hidden_available": len(hidden),
        "active_target": N_ACTIVE,
        "hidden_target": N_HIDDEN,
        "active_drawn": len(samp_a),
        "hidden_drawn": len(samp_h),
        "quotas_met": len(samp_a) == min(N_ACTIVE, len(active))
        and len(samp_h) == min(N_HIDDEN, len(hidden)),
    }
    manifest = {
        "schema_version": "live_library_sample_manifest_1.0",
        "created_at": observed_at,
        "seed": SEED,
        "method": (
            "probability_stratified_without_replacement_by_source_x_place; "
            "then challenge overlay without duplicate IDs"
        ),
        "baseline": {
            "git_commit_hint": "working tree; see Must Review FASE7 if needed",
            "project_data_dir": str(data_dir()),
            "snapshot_hash": snap,
            "n_universe_phrases": len(universe),
        },
        "export": {
            "path": "studio/out/goldprep/live_library_sample.jsonl",
            "sha256": export_hash,
            "n_records": len(export_rows),
            "encoding": "utf-8",
        },
        "universe_counts_by_source_place": dict(sorted(uni_counts.items())),
        "sample_counts": {
            "by_role": dict(role_counts),
            "by_place": dict(place_counts),
            "by_source": dict(src_counts),
            "challenge_tags": dict(challenge_tag_counts),
            "probability_active": len(samp_a),
            "probability_hidden": len(samp_h),
            "challenge": len(challenges),
        },
        "groups": {
            "n_distinct_group_id_in_sample": len({r["group_id"] for r in selected}),
            "n_distinct_group_id_universe": len({r["group_id"] for r in universe}),
        },
        "rights": {
            "transfer_policy": (
                "Testo incluso per fonti in EDITORIAL_POLICY "
                "APPROVED/AUTHOR_OWNED; runtime rights_screen conservato "
                "in rights_runtime (spesso ADMISSIBLE_PENDING_REVIEW)."
            ),
            "text_transferred_n": sum(1 for r in export_rows if r.get("text_transferred")),
            "text_withheld_n": sum(1 for r in export_rows if not r.get("text_transferred")),
        },
        "residuals_vs_b000": _b000_note(),
        "residual_ids_included": sorted(residual_ids),
        "missing_data": missing,
        "constraints_respected": [
            "no_gold_labels",
            "no_blacklist_mutation",
            "no_lock_mutation",
            "no_library_import",
            "no_review_tool_implementation",
            "no_holdout_search",
        ],
        "stop": "STOP_SUPERVISIONE — nessun GO implementativo / LOCK / CURRENT",
    }
    man_path = OUT_DIR / "live_library_sample_manifest.json"
    man_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    deliv = OUT_DIR / "Tracegen_Fase7_LIVE_SAMPLE_CURSOR.zip"
    readme = (
        "# Tracegen Fase7 — campione Libreria live (sola lettura)\n\n"
        f"- JSONL: `live_library_sample.jsonl` (SHA256 {export_hash})\n"
        f"- Manifest: `live_library_sample_manifest.json`\n"
        f"- Snapshot hash: `{snap}`\n"
        f"- Seed: `{SEED}`\n"
        f"- Record: {len(export_rows)} "
        f"(prob attive {len(samp_a)}, prob non attive {len(samp_h)}, "
        f"challenge {len(challenges)})\n"
        "- Nessuna etichetta gold; nessun GO implementativo.\n"
        "- Residui QA vs B000: vedi manifest.residuals_vs_b000\n"
    )
    readme_path = OUT_DIR / "README.md"
    readme_path.write_text(readme, encoding="utf-8")
    with zipfile.ZipFile(deliv, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(jsonl_path, "live_library_sample.jsonl")
        zf.write(man_path, "live_library_sample_manifest.json")
        zf.write(readme_path, "README.md")
    zsha = sha256_bytes(deliv.read_bytes())
    (OUT_DIR / "ZIP_SHA256.txt").write_text(f"{zsha}  {deliv.name}\n", encoding="utf-8")
    print("JSONL", jsonl_path)
    print("MANIFEST", man_path)
    print("ZIP", deliv)
    print("ZIP_SHA256", zsha)
    print("N", len(export_rows), "snap", snap[:16])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
