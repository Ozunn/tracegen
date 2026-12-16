"""Progetto di collaudo P001. Non tocca studio/data ne' CURRENT."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from studio.services.closed_corpus_oracle import assess
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
    write_snapshot,
)

ROOT = Path(__file__).resolve().parents[2]
LIVE_DATA = (ROOT / "studio" / "data").resolve()
DEFAULT_SANDBOX = ROOT / "Esperimenti" / "p001_corpus_chiuso" / "sandbox"


def assert_isolated(dest: Path) -> None:
    resolved = dest.resolve()
    if resolved == LIVE_DATA or LIVE_DATA in resolved.parents:
        raise RuntimeError("rifiuto: il collaudo non si scrive nella libreria viva")


def _pages(rows: list[dict[str, Any]], family_id: str) -> list[dict[str, Any]]:
    sig = list(rows[0]["symbols"])
    pages = []
    for i, sym in enumerate(sig):
        forms = sorted({row["tokens"][i] for row in rows})
        pages.append(
            {
                "page_id": f"{family_id}_s{i}",
                "family_id": family_id,
                "symbol": sym,
                "path": sig,
                "forms": forms,
                "set_index": 0,
                "occurrence_id": family_id,
                "experimental": True,
                "rectangle_experimental": sym == "rectangle",
            }
        )
    return pages


def _quality(oracle: dict[str, Any], witness: list[str] | None) -> dict[str, Any]:
    levels = []
    for stat in oracle.get("signatures") or []:
        sample = []
        if stat.get("witness"):
            sample.append(
                {
                    "surface": " ".join(stat["witness"]),
                    "overall": "INTRUSO",
                    "valence": "nel prodotto visibile, assente dal corpus",
                }
            )
        levels.append(
            {
                "family_id": "firma:" + ">".join(stat.get("signature") or []),
                "path": stat.get("signature") or [],
                "coverage": "chiusa" if stat.get("closed") else "aperta",
                "pass_machine": stat.get("n") if stat.get("closed") else 0,
                "fail": stat.get("intruder_n") or 0,
                "samples": sample,
            }
        )
    text = " ".join(witness) if witness else ""
    return {
        "ok": True,
        "status": "P001_MISURA",
        "quality_gate": False,
        "book_machine_valid": False,
        "coda_ok": False,
        "CERTIFIED_BOOK": False,
        "levels": levels,
        "coda": {
            "ok": False,
            "blacklist": {"leak_n": 0},
            "path_compose": {
                "checked": 1,
                "fail_n": 1 if witness else 0,
                "fail_samples": [text] if text else [],
            },
            "issues": [
                "I blocchi chiusi da soli, fusi, producono frasi che il corpus non contiene.",
            ],
        },
        "coda_issues": [
            "Intruso fisico: " + text if text else "nessun intruso calcolato",
        ],
        "note": "Misura P001. Non e' una certificazione e non chiude il libro da 100 pagine.",
    }


def _pick_blocks(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    by_len: dict[int, dict[str, list[dict[str, Any]]]] = {}
    for row in rows:
        by_len.setdefault(int(row["length"]), {}).setdefault(row["block_id"], []).append(row)
    closed3 = []
    for bid, brows in sorted((by_len.get(3) or {}).items()):
        if assess(brows)["closed"]:
            closed3.append(bid)
    five = sorted((by_len.get(5) or {}))
    return {
        "closed3": closed3,
        "five": five,
        "groups": {bid: brows for length in by_len.values() for bid, brows in length.items()},
    }


def write_sandbox(rows: list[dict[str, Any]], oracle: dict[str, Any], dest: Path | None = None) -> dict[str, Any]:
    folder = dest or DEFAULT_SANDBOX
    assert_isolated(folder)
    picked = _pick_blocks(rows)
    groups = picked["groups"]
    closed_ids = picked["closed3"]
    if len(closed_ids) < 2:
        return {"ok": False, "reason": "servono_due_blocchi_chiusi_da_3"}
    first, second = closed_ids[0], closed_ids[1]
    quality = _quality(oracle, (assess(groups[first] + groups[second]).get("witness")))
    with temporary_data_dir(folder):
        proj = empty_project()
        proj["phrases"] = []
        proj["aliases"] = {}
        for i, row in enumerate(rows):
            proj["phrases"].append(
                {
                    "id": row["id"],
                    "n": i + 1,
                    "text": row["text"],
                    "source": "P001",
                    "provenance": "candidato P001, non approvato",
                    "rights": "RIGHTS_UNVERIFIED",
                    "approval": "CANDIDATE_NOT_APPROVED",
                    "screen": {
                        "status": "CANDIDATO",
                        "ok_mechanical": False,
                        "reasons": ["not_approved"],
                    },
                }
            )
            proj["aliases"][row["id"]] = {
                "alias": row["text"],
                "status": "BOZZA",
                "author": "p001_sandbox",
                "not_certified": True,
                "identity_status": "IDENTITY_RETAINED_WITH_REASON",
                "reason": "collaudo tecnico, non approvazione editoriale",
            }
        proj["experimental"] = True
        proj["CERTIFIED_BOOK"] = False
        proj["p001_sandbox"] = True
        save_project(proj)
        from studio.services.split_service import rebuild_tokens

        split = rebuild_tokens(only_approved=False, experimental_drafts=False)
        closed_pages = _pages(groups[first], "P001_BLOCCO_CHIUSO")
        fused_rows = groups[first] + groups[second]
        fused_pages = _pages(fused_rows, "P001_BLOCCHI_FUSI")
        rect_pages = []
        if picked["five"]:
            rect_pages = _pages(groups[picked["five"][0]], "P001_RETTANGOLO_SPERIMENTALE")
        snap_closed = write_snapshot(
            {
                "kind": "p001_corpus_sandbox",
                "book_mode": "chiuso",
                "pages": closed_pages,
                "p001_quality": quality,
                "experimental": True,
                "CERTIFIED": False,
                "touches_current": False,
            }
        )
        snap_fused = write_snapshot(
            {
                "kind": "p001_corpus_sandbox",
                "book_mode": "fuso",
                "pages": fused_pages,
                "p001_quality": quality,
                "experimental": True,
                "CERTIFIED": False,
                "touches_current": False,
            }
        )
        snap_rect = None
        if rect_pages:
            snap_rect = write_snapshot(
                {
                    "kind": "p001_corpus_sandbox",
                    "book_mode": "rettangolo",
                    "pages": rect_pages,
                    "p001_quality": quality,
                    "experimental": True,
                    "rectangle_not_approved": True,
                    "CERTIFIED": False,
                    "touches_current": False,
                }
            )
        proj = load_project()
        proj["snapshot_id"] = snap_closed["snapshot_id"]
        proj["p001_snapshots"] = {
            "chiuso": snap_closed["snapshot_id"],
            "fuso": snap_fused["snapshot_id"],
            "rettangolo": (snap_rect or {}).get("snapshot_id"),
        }
        proj["quality"]["last_report"] = quality
        proj["experimental"] = True
        proj["CERTIFIED_BOOK"] = False
        save_project(proj)
        (folder / "P001_SANDBOX.txt").write_text(
            "Collaudo P001 isolato. Non e' la libreria e non e' CURRENT.\n",
            encoding="utf-8",
        )
        (folder / "ui_prefs.json").write_text(
            '{"station":3,"library":{"only_qa":false}}',
            encoding="utf-8",
        )
    witness = assess(fused_rows).get("witness")
    return {
        "ok": True,
        "path": str(folder),
        "split_tokens": (split or {}).get("n_tokens") if isinstance(split, dict) else None,
        "snapshot_closed": snap_closed["snapshot_id"],
        "snapshot_fused": snap_fused["snapshot_id"],
        "snapshot_rectangle": (snap_rect or {}).get("snapshot_id"),
        "closed_block": first,
        "fused_block": second,
        "witness": witness,
        "live_library_untouched": True,
    }


def use_book(mode: str) -> dict[str, Any]:
    from studio.services.project_store import data_dir, load_project, save_project

    folder = data_dir()
    if not (folder / "P001_SANDBOX.txt").is_file():
        return {
            "ok": False,
            "reason": "libreria_viva_protetta",
            "message": "Questo comando vale solo nel collaudo P001, non nella libreria.",
        }
    proj = load_project()
    snaps = proj.get("p001_snapshots") or {}
    sid = snaps.get(mode)
    if not sid:
        return {"ok": False, "reason": "snapshot_assente", "mode": mode}
    proj["snapshot_id"] = sid
    save_project(proj)
    return {"ok": True, "mode": mode, "snapshot_id": sid, "certified": False}
