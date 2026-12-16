"""Ingresso unico dogana: registry -> adapter -> OCR/units -> screen -> CERTIFIED."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from studio.services import phrase_screening as PS
from studio.services.corpus_adapters import run_adapter, sniff_report
from studio.services.corpus_certify import certify_batch
from studio.services.corpus_pipeline import ZONES, ensure_zones
from studio.services.corpus_registry import (
    ROOT,
    assert_batch_eligible,
    resolve_path,
    verify_or_pin_hash,
)
from studio.services.corpus_units import units_from_texts


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, ensure_ascii=False) for r in rows]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(rows)


def ingest_source(
    source_id: str,
    *,
    batch_id: str = "",
    max_pages: int = 0,
    promote_curated_name: str = "",
) -> dict[str, Any]:
    """Pipeline completa fail-closed per una sorgente registrata."""
    gate = assert_batch_eligible(source_id)
    if not gate.get("ok"):
        return gate
    src = gate["source"]
    path = resolve_path(src)
    pin = verify_or_pin_hash(source_id, path)
    if not pin.get("ok"):
        return pin
    sniff = sniff_report(path, registry_kind=str(src.get("kind") or ""))
    if not sniff.get("ok"):
        return {"ok": False, "reason": "adapter_unknown", "sniff": sniff}
    bid = batch_id or f"B_{source_id}_{time.strftime('%Y%m%d_%H%M%S')}"
    base = ensure_zones(bid)
    t0 = time.time()
    adapted = run_adapter(
        path,
        source_id=source_id,
        registry_kind=str(src.get("kind") or ""),
        author_filter=str(src.get("filter_author") or ""),
        genre=str(src.get("default_genre") or ""),
        max_pages=max_pages,
    )
    if not adapted.ok:
        return {
            "ok": False,
            "reason": "adapter_failed",
            "detail": adapted.reason,
            "adapter": adapted.adapter,
        }
    raw_rows = [r.to_dict() for r in adapted.records]
    _write_jsonl(base / "10_raw" / "units.jsonl", raw_rows)
    # unitize per genere (raggruppa)
    by_genre: dict[str, list[str]] = {}
    meta_by_text: dict[str, dict[str, Any]] = {}
    for r in adapted.records:
        g = r.genre or "aforisma"
        by_genre.setdefault(g, []).append(r.text)
        meta_by_text[r.text] = r.to_dict()
    unit_rows: list[dict[str, Any]] = []
    for g, texts in by_genre.items():
        for u in units_from_texts(texts, genre=g):
            unit_rows.append(
                {
                    **u,
                    "source_id": source_id,
                    "rights": src.get("rights"),
                    "license": src.get("license"),
                    "rights_verified": bool(src.get("rights_verified")),
                    "provenance": src.get("title"),
                    "source_url": src.get("source_url") or "",
                }
            )
    _write_jsonl(base / "20_normalized" / "units.jsonl", unit_rows)
    _write_jsonl(base / "30_units" / "units.jsonl", unit_rows)
    kept: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for r in unit_rows:
        reasons: list[str] = []
        if r.get("ocr_suspect"):
            reasons.append("ocr_suspect")
        if r.get("too_long"):
            reasons.append("too_long")
        scr = PS.screen_text(str(r.get("text") or ""))
        if not scr.get("ok_mechanical"):
            reasons.extend(list(scr.get("reasons") or []))
        if reasons:
            rejected.append({**r, "screen_status": "QUARANTENA", "reasons": reasons})
            continue
        kept.append(
            {
                **r,
                "screen_status": "AMMESSA_MECCANICA",
                "ok_mechanical": True,
                "author": src.get("filter_author") or r.get("author") or "",
                "theme": src.get("theme") or r.get("genre") or "",
                "collection_id": promote_curated_name or source_id,
            }
        )
    _write_jsonl(base / "40_screened" / "kept.jsonl", kept)
    _write_jsonl(base / "40_screened" / "rejected.jsonl", rejected)
    cert_path = base / "50_certified" / "library_ready.jsonl"
    _write_jsonl(cert_path, kept)
    checks = {
        "batch_id": bid,
        "source_id": source_id,
        "sha256": pin.get("sha256"),
        "adapter": adapted.adapter,
        "sniff": sniff,
        "n_raw": len(raw_rows),
        "n_units_after_merge": len(unit_rows),
        "n_kept": len(kept),
        "n_rejected": len(rejected),
        "adapter_skipped": adapted.n_skipped,
        "elapsed_s": round(time.time() - t0, 2),
        "policy": "corpus_ingest_v1_fail_closed",
        "certified_path": str(cert_path.relative_to(ROOT)),
    }
    (base / "00_manifests" / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (base / "00_manifests" / "manifest.json").write_text(
        json.dumps(
            {
                "batch_id": bid,
                "sources": [source_id],
                "zones": list(ZONES),
                "ok": True,
                "n_certified": len(kept),
                "adapter": adapted.adapter,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    cert = certify_batch(bid)
    out: dict[str, Any] = {
        "ok": bool(cert.get("ok")),
        "batch_id": bid,
        "checks": checks,
        "certify": cert,
        "batch_dir": str(base),
    }
    if promote_curated_name and cert.get("ok"):
        dest = ROOT / "studio" / "data" / "sources" / "curated" / f"{promote_curated_name}.jsonl"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in kept)
            + ("\n" if kept else ""),
            encoding="utf-8",
        )
        out["promoted"] = str(dest)
    return out
