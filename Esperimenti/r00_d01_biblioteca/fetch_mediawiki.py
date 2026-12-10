"""Download riproducibile MediaWiki (ONLINE) o verifica cache (OFFLINE)."""
from __future__ import annotations

import json
import os
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from core.provenance import file_sha256, write_snapshot_meta

ROOT = Path(__file__).resolve().parent
UA = "TracegenR00D01C/0.1 (research; local corpus; contact: altereco-local)"


def api_get(base: str, params: dict, retries: int = 6) -> tuple[dict, bytes]:
    params = dict(params)
    params["format"] = "json"
    params["formatversion"] = "2"
    url = base + "?" + urllib.parse.urlencode(params)
    for i in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                raw = resp.read()
                return json.loads(raw.decode("utf-8")), raw
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = int(e.headers.get("Retry-After") or min(60, 2 ** (i + 1)))
                time.sleep(wait)
                continue
            if e.code >= 500:
                time.sleep(2 ** i)
                continue
            raise
    raise RuntimeError("mediawiki_fetch_failed")


def fetch_page(
    title: str,
    dest: Path,
    oldid: str | None = None,
    base: str | None = None,
    source_id: str = "",
) -> dict:
    """Scarica parse. Conserva revisioni precedenti in file .rev{id}; meta obbligatorio."""
    base = base or "https://it.wikisource.org/w/api.php"
    params = {"action": "parse", "page": title, "prop": "wikitext|revid|text", "redirects": 1}
    if oldid:
        params = {"action": "parse", "oldid": oldid, "prop": "wikitext|revid|text"}
    if os.environ.get("TRACEGEN_OFFLINE") == "1":
        raise RuntimeError("offline_mode_blocks_network")
    data, raw = api_get(base, params)
    dest.parent.mkdir(parents=True, exist_ok=True)
    parse = data.get("parse") or {}
    revid = str(parse.get("revid") or "norev")
    page = parse.get("title") or title
    pageid = parse.get("pageid")
    now = datetime.now(timezone.utc).isoformat()
    new_hash = hashlib_bytes(raw)

    if dest.exists():
        old_hash = file_sha256(dest)
        if old_hash == new_hash:
            write_snapshot_meta(
                dest,
                sha256=old_hash,
                revid=revid,
                page=page,
                pageid=pageid,
                source_id=source_id,
                fetched_utc=now,
            )
            return {"status": "unchanged", "path": str(dest), "sha256": old_hash, "revid": revid}
        # conserva la revisione precedente prima di aggiornare dest
        old_meta = Path(str(dest) + ".meta.json")
        old_revid = "prev"
        if old_meta.exists():
            try:
                old_revid = str(json.loads(old_meta.read_text(encoding="utf-8")).get("revid") or "prev")
            except Exception:
                old_revid = "prev"
        archive = dest.with_name(f"{dest.stem}.rev{old_revid}{dest.suffix}")
        if not archive.exists():
            shutil.copy2(dest, archive)
            if old_meta.exists():
                shutil.copy2(old_meta, Path(str(archive) + ".meta.json"))
        dest.write_bytes(raw)
        write_snapshot_meta(
            dest,
            sha256=new_hash,
            revid=revid,
            page=page,
            pageid=pageid,
            source_id=source_id,
            fetched_utc=now,
        )
        return {
            "status": "revision_tracked",
            "path": str(dest),
            "previous_kept_as": str(archive),
            "sha256": new_hash,
            "revid": revid,
        }

    dest.write_bytes(raw)
    write_snapshot_meta(
        dest,
        sha256=new_hash,
        revid=revid,
        page=page,
        pageid=pageid,
        source_id=source_id,
        fetched_utc=now,
    )
    return {"status": "created", "path": str(dest), "sha256": new_hash, "revid": revid}


def hashlib_bytes(raw: bytes) -> str:
    import hashlib

    return hashlib.sha256(raw).hexdigest()


def offline_verify(path: Path, expected_sha: str | None = None) -> dict:
    if not path.exists():
        return {"ok": False, "reason": "missing_snapshot"}
    digest = file_sha256(path)
    if expected_sha and digest != expected_sha:
        return {"ok": False, "reason": "hash_mismatch", "sha256": digest}
    meta_path = Path(str(path) + ".meta.json")
    if not meta_path.exists():
        return {"ok": False, "reason": "missing_integrity_meta", "sha256": digest}
    return {"ok": True, "sha256": digest, "mode": "OFFLINE"}
