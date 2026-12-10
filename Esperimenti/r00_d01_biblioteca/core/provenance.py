"""Contratto di provenienza forte (integrita snapshot != paternita storica assoluta)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional, Tuple


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> Optional[dict]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def write_snapshot_meta(
    path: Path,
    *,
    sha256: str,
    revid,
    page: str,
    pageid=None,
    source_id: str = "",
    fetched_utc: str = "",
) -> Path:
    """Scrive la catena di integrita obbligatoria accanto allo snapshot."""
    meta = {
        "sha256": sha256,
        "revid": revid,
        "page": page,
        "pageid": pageid,
        "source_id": source_id,
        "fetched_utc": fetched_utc,
        "path": str(path.name),
    }
    meta_path = Path(str(path) + ".meta.json")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta_path


def verify_mediawiki_unit(
    path: Path,
    *,
    expected_title_prefix: str,
    expected_suffix: str,
    expected_source_id: str,
    meta: Optional[dict] = None,
) -> Tuple[bool, str, dict]:
    """Verifica identita pagina vs adattatore. Fail-closed: meta obbligatorio."""
    data = load_json(path)
    if not data or "parse" not in data:
        return False, "snapshot_unreadable", {}
    parse = data["parse"]
    title = parse.get("title") or ""
    if not title.startswith(expected_title_prefix):
        return False, "title_identity_mismatch", {"title": title}
    suffix = title.split("/")[-1]
    if suffix != expected_suffix:
        return False, "locator_mismatch", {"suffix": suffix, "expected": expected_suffix}
    digest = file_sha256(path)
    info = {
        "title": title,
        "pageid": parse.get("pageid"),
        "revid": parse.get("revid"),
        "snapshot_hash": digest,
        "source_id": expected_source_id,
        "locator": f"{expected_title_prefix}{expected_suffix}",
    }
    if not meta:
        return False, "missing_integrity_meta", info
    if meta.get("sha256") and meta["sha256"] != digest:
        return False, "snapshot_hash_changed", info
    if meta.get("revid") and str(meta["revid"]) != str(parse.get("revid")):
        return False, "revision_mismatch", info
    if meta.get("page") and meta["page"] != title:
        return False, "meta_page_mismatch", info
    if not parse.get("revid") or not parse.get("pageid"):
        return False, "missing_page_identity", info
    return True, "provenance_ok", info
