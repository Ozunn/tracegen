"""
Scarica T-PAS solo via HTTPS (Sketch Engine) e ricostruisce il subset S00.

Canale sicuro:
  https://tpas.sketchengine.eu/tpas.cgi/download_archive?corpname=tpas

Non usare http://hltdistributor.fbk.eu/ ne' il bottone 'Invia comunque'.
"""
from __future__ import annotations

import hashlib
import json
import ssl
import sys
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "tpas"
OUT_FRAMES = DATA_DIR / "tpas_s00_frames.json"
SECURE_URL = "https://tpas.sketchengine.eu/tpas.cgi/download_archive?corpname=tpas"
S00_LEMMAS = ("meritare", "desiderare", "cercare")
SURFACE_TO_LEMMA = {
    "meriti": "meritare",
    "desideri": "desiderare",
    "cerchi": "cercare",
}


def _https_get(url: str, dest: Path, timeout: int = 120) -> None:
    if not url.lower().startswith("https://"):
        raise ValueError("solo HTTPS consentito")
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Tracegen-T-PAS-fetch/1.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
        data = resp.read()
    dest.write_bytes(data)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _extract_verbs(db: dict) -> dict:
    want = set(S00_LEMMAS)
    verbs: dict = {}
    for h in db.get("data") or []:
        q = str(h.get("query", "")).lower()
        if q not in want:
            continue
        patterns = []
        for lab in h.get("labels") or []:
            d = lab.get("data") or {}
            patterns.append(
                {
                    "label": lab.get("label"),
                    "pattern_string": d.get("pattern_string"),
                    "verb_form": d.get("verb_form"),
                    "no_object": d.get("no_object"),
                    "subject_semtypes": [
                        s.get("semtype")
                        for s in (d.get("subject") or [])
                        if isinstance(s, dict) and s.get("semtype")
                    ],
                    "object_semtypes": [
                        s.get("semtype")
                        for s in (d.get("object") or [])
                        if isinstance(s, dict) and s.get("semtype")
                    ],
                    "idiom": bool(d.get("idiom")),
                    "phrasal": bool(d.get("phrasal")),
                }
            )
        verbs[q] = {
            "tpas_id": h.get("id"),
            "lemma": q,
            "resource_status": h.get("status"),
            "patterns": patterns,
            "allows_nominal_object": any(
                (p.get("no_object") is False)
                and bool(p.get("object_semtypes"))
                and not p.get("idiom")
                for p in patterns
            ),
        }
    missing = want - set(verbs)
    if missing:
        raise RuntimeError(f"lemmi S00 assenti nell'archivio: {sorted(missing)}")
    return verbs


def build_subset_from_zip(zip_path: Path) -> dict:
    with zipfile.ZipFile(zip_path) as zf:
        names = set(zf.namelist())
        if "datbase.json" not in names:
            raise RuntimeError("archivio senza datbase.json")
        with zf.open("datbase.json") as fh:
            db = json.load(fh)
    verbs = _extract_verbs(db)
    return {
        "meta": {
            "resource": "T-PAS",
            "license_status": "LICENSE_UNKNOWN",
            "license": "LICENSE_UNKNOWN",
            "license_claims": {
                "fbk_download_page": {
                    "url": "https://tpas.fbk.eu/download",
                    "stated": "CC BY 3.0 Unported",
                },
                "unipv_download_page": {
                    "url": "https://tpas.unipv.it/download/",
                    "stated": "CC BY-NC 4.0 (site content / download page)",
                },
                "sketch_engine_archive": {
                    "url": SECURE_URL,
                    "stated": "not stated in archive; FBK claim not assumed",
                },
            },
            "attribution": (
                "FBK / University of Pavia — T-PAS "
                "(Typed Predicate Argument Structures for Italian)"
            ),
            "secure_download_url": SECURE_URL,
            "secure_channel": "HTTPS Sketch Engine SkEma distributor (HSTS)",
            "insecure_avoid": (
                "http://hltdistributor.fbk.eu/ "
                "(form HTTP; non usare Invia comunque)"
            ),
            "acquired_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive_sha256": _sha256(zip_path),
            "archive_bytes": zip_path.stat().st_size,
            "archive_files": sorted(
                n for n in ("examples.json", "semantic_types.json", "datbase.json")
            ),
            "archive_verbs_n": len(db.get("data") or []),
            "subset": "S00 lemmas only",
            "release_or_version": "Sketch Engine corpname=tpas (label non in zip)",
            "extraction_method": "HTTPS zip; datbase.json; filter S00 lemmas",
            "note": (
                "LICENSE_UNKNOWN sull'archivio acquisito; "
                "subset ricerca S00; OD != G_sem PASS."
            ),
        },
        "surface_to_lemma": dict(SURFACE_TO_LEMMA),
        "verbs": verbs,
    }


def fetch_and_write(cache_zip: Path | None = None) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if cache_zip and cache_zip.is_file():
        zip_path = cache_zip
    else:
        zip_path = DATA_DIR / "tpas_secure.zip"
        print(f"HTTPS GET {SECURE_URL}")
        _https_get(SECURE_URL, zip_path)
    payload = build_subset_from_zip(zip_path)
    OUT_FRAMES.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"wrote {OUT_FRAMES}")
    print(f"sha256 archive={payload['meta']['archive_sha256']}")
    return OUT_FRAMES


def main(argv: list[str]) -> int:
    cache = None
    if len(argv) >= 2 and argv[1] == "--from-zip":
        cache = Path(argv[2])
    fetch_and_write(cache)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
