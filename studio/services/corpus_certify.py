"""Certificazione fase batch: checks.json obbligatorio, fail-closed."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studio.services.corpus_registry import CORPUS_ROOT


REQUIRED_CHECK_KEYS = (
    "batch_id",
    "source_id",
    "sha256",
    "n_raw",
    "n_kept",
    "n_rejected",
    "certified_path",
)


def load_checks(batch_id: str) -> dict[str, Any]:
    p = CORPUS_ROOT / "batches" / batch_id / "00_manifests" / "checks.json"
    if not p.is_file():
        return {"ok": False, "reason": "checks_missing", "path": str(p)}
    data = json.loads(p.read_text(encoding="utf-8"))
    return {"ok": True, "checks": data, "path": str(p)}


def certify_batch(batch_id: str, *, min_kept: int = 1) -> dict[str, Any]:
    """Vaglia un batch: chiavi obbligatorie, file certified presente, n_kept>0."""
    loaded = load_checks(batch_id)
    if not loaded.get("ok"):
        return loaded
    c = loaded["checks"]
    missing = [k for k in REQUIRED_CHECK_KEYS if k not in c]
    if missing:
        return {"ok": False, "reason": "checks_incomplete", "missing": missing}
    if not c.get("sha256"):
        return {"ok": False, "reason": "sha256_missing"}
    cert = CORPUS_ROOT / "batches" / batch_id / "50_certified" / "library_ready.jsonl"
    if not cert.is_file():
        return {"ok": False, "reason": "certified_file_missing", "path": str(cert)}
    n_kept = int(c.get("n_kept") or 0)
    if n_kept < min_kept:
        return {"ok": False, "reason": "kept_below_min", "n_kept": n_kept}
    # conta righe file
    lines = [ln for ln in cert.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(lines) != n_kept:
        return {
            "ok": False,
            "reason": "count_mismatch",
            "checks_n": n_kept,
            "file_n": len(lines),
        }
    stamp = {
        "ok": True,
        "batch_id": batch_id,
        "certified": True,
        "n_kept": n_kept,
        "n_rejected": int(c.get("n_rejected") or 0),
        "sha256_source": c.get("sha256"),
        "policy": "corpus_certify_v1",
    }
    out = CORPUS_ROOT / "batches" / batch_id / "00_manifests" / "CERTIFIED.json"
    out.write_text(json.dumps(stamp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return stamp
