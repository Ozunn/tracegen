"""Orchestratore batch: registry -> zone -> screening -> certified."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from studio.services import phrase_screening as PS
from studio.services.corpus_registry import (
    CORPUS_ROOT,
    ROOT,
    assert_batch_eligible,
    resolve_path,
    verify_or_pin_hash,
)
from studio.services.corpus_units import units_from_texts

ZONES = (
    "00_manifests",
    "10_raw",
    "20_normalized",
    "30_units",
    "40_screened",
    "50_certified",
)


def _batch_dir(batch_id: str) -> Path:
    return CORPUS_ROOT / "batches" / batch_id


def ensure_zones(batch_id: str) -> Path:
    base = _batch_dir(batch_id)
    for z in ZONES:
        (base / z).mkdir(parents=True, exist_ok=True)
    return base


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, ensure_ascii=False) for r in rows]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(rows)


def _load_tagore_texts(path: Path, author: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        o = json.loads(ln)
        if o.get("author") != author:
            continue
        t = str(o.get("text_it") or o.get("text") or "").strip()
        if t:
            out.append({"text": t, "author": author, "raw": o})
    return out


def run_batch_tagore_seal(batch_id: str = "B000_seal_tagore") -> dict[str, Any]:
    """Batch certificabile: ripara Tagore locale via tubo sigillato."""
    sid = "tagore_uccelli_italib_jsonl"
    gate = assert_batch_eligible(sid)
    if not gate.get("ok"):
        return gate
    src = gate["source"]
    path = resolve_path(src)
    pin = verify_or_pin_hash(sid, path)
    if not pin.get("ok"):
        return pin
    base = ensure_zones(batch_id)
    t0 = time.time()
    rows = _load_tagore_texts(path, str(src.get("filter_author") or ""))
    # 10_raw: copia elenco grezzo
    raw_rows = [{"text": r["text"], "author": r["author"], "source_id": sid} for r in rows]
    _write_jsonl(base / "10_raw" / "units.jsonl", raw_rows)
    # 20+30
    units = units_from_texts([r["text"] for r in rows], merge=True, split_prose=False)
    norm_rows = []
    for u in units:
        norm_rows.append(
            {
                "text": u["text"],
                "author": src.get("filter_author"),
                "source_id": sid,
                "ocr_suspect": u.get("ocr_suspect"),
                "rights": src.get("rights"),
                "license": src.get("license"),
                "rights_verified": bool(src.get("rights_verified")),
                "provenance": src.get("title"),
            }
        )
    _write_jsonl(base / "20_normalized" / "units.jsonl", norm_rows)
    _write_jsonl(base / "30_units" / "units.jsonl", norm_rows)
    # 40 screen
    kept: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for r in norm_rows:
        if r.get("ocr_suspect"):
            rejected.append({**r, "screen_status": "QUARANTENA", "reasons": ["ocr_suspect"]})
            continue
        scr = PS.screen_text(str(r.get("text") or ""))
        if not scr.get("ok_mechanical"):
            rejected.append(
                {
                    **r,
                    "screen_status": scr.get("status"),
                    "reasons": scr.get("reasons") or [],
                }
            )
            continue
        kept.append(
            {
                **r,
                "screen_status": "AMMESSA_MECCANICA",
                "ok_mechanical": True,
                "theme": "esistenziale",
                "collection_id": "tagore_uccelli_migranti_sealed",
            }
        )
    _write_jsonl(base / "40_screened" / "kept.jsonl", kept)
    _write_jsonl(base / "40_screened" / "rejected.jsonl", rejected)
    cert_path = base / "50_certified" / "library_ready.jsonl"
    _write_jsonl(cert_path, kept)
    checks = {
        "batch_id": batch_id,
        "source_id": sid,
        "sha256": pin.get("sha256"),
        "n_raw": len(raw_rows),
        "n_units_after_merge": len(norm_rows),
        "n_kept": len(kept),
        "n_rejected": len(rejected),
        "ocr_rejected": sum(1 for r in rejected if "ocr_suspect" in (r.get("reasons") or [])),
        "elapsed_s": round(time.time() - t0, 2),
        "policy": "fail_closed_screen_and_ocr",
        "certified_path": str(cert_path.relative_to(ROOT)),
    }
    (base / "00_manifests" / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (base / "00_manifests" / "manifest.json").write_text(
        json.dumps(
            {
                "batch_id": batch_id,
                "sources": [sid],
                "zones": list(ZONES),
                "ok": True,
                "n_certified": len(kept),
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return {"ok": True, "checks": checks, "batch_dir": str(base)}
