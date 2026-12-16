"""Registry pin: impedisce di scaricare una cosa per un'altra."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = ROOT / "studio" / "data" / "corpus" / "REGISTRY.json"
CORPUS_ROOT = ROOT / "studio" / "data" / "corpus"


def load_registry() -> dict[str, Any]:
    if not REGISTRY_PATH.is_file():
        return {"sources": [], "rejected_authors_or_sources": []}
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def get_source(source_id: str) -> dict[str, Any] | None:
    reg = load_registry()
    for s in reg.get("sources") or []:
        if s.get("id") == source_id:
            return dict(s)
    return None


def assert_batch_eligible(source_id: str) -> dict[str, Any]:
    s = get_source(source_id)
    if not s:
        return {"ok": False, "reason": "unknown_source_id", "id": source_id}
    if s.get("policy_status") in {"REJECTED", "REJECTED_GENRE"}:
        return {
            "ok": False,
            "reason": "policy_rejected",
            "id": source_id,
            "detail": s.get("reject_reason") or s.get("policy_status"),
        }
    if not s.get("batch_eligible"):
        return {"ok": False, "reason": "not_batch_eligible", "id": source_id}
    return {"ok": True, "source": s}


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_or_pin_hash(source_id: str, path: Path) -> dict[str, Any]:
    """Se sha256_pin vuoto: calcola e scrive pin. Se pieno: verifica match."""
    gate = assert_batch_eligible(source_id)
    if not gate.get("ok"):
        return gate
    if not path.is_file():
        return {"ok": False, "reason": "file_missing", "path": str(path)}
    digest = file_sha256(path)
    reg = load_registry()
    pinned = ""
    for s in reg.get("sources") or []:
        if s.get("id") == source_id:
            pinned = str(s.get("sha256_pin") or "")
            if not pinned:
                s["sha256_pin"] = digest
                REGISTRY_PATH.write_text(
                    json.dumps(reg, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                return {
                    "ok": True,
                    "pinned_now": True,
                    "sha256": digest,
                    "id": source_id,
                }
            if pinned.lower() != digest.lower():
                return {
                    "ok": False,
                    "reason": "hash_mismatch",
                    "id": source_id,
                    "expected": pinned,
                    "got": digest,
                    "message": (
                        "Il file non corrisponde al pin: "
                        "rifiuto acquisizione (non e' la sorgente attesa)."
                    ),
                }
            return {
                "ok": True,
                "pinned_now": False,
                "sha256": digest,
                "id": source_id,
            }
    return {"ok": False, "reason": "source_not_in_registry"}


def resolve_path(source: dict[str, Any]) -> Path:
    rel = str(source.get("path_rel") or "")
    p = Path(rel)
    if p.is_file():
        return p
    return ROOT / rel
