"""Conta i pensieri e i tagli espliciti. Non giudica e non pubblica."""
from __future__ import annotations

import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INCOMING = Path(__file__).resolve().parent / "_incoming"
CORPUS = ROOT / "Evergreen/archive_must_review/ingresso_smistato/TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"


def main() -> int:
    manifest = json.loads((INCOMING / "MANIFEST.json").read_text(encoding="utf-8"))
    bad = []
    for item in manifest["files"]:
        path = INCOMING / item["path"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if path.stat().st_size != item["bytes"] or digest != item["sha256"]:
            bad.append(item["path"])
    index = json.loads((INCOMING / "INDEX.json").read_text(encoding="utf-8"))
    tiles = sum(item["fragments"] for item in index["doors"])
    words = sum(item["words"] for item in index["doors"])
    letters = [item["door"] for item in index["doors"]]
    print("members", bad, "tiles", tiles, "words", words, "doors", "".join(letters), flush=True)
    thoughts = primary = alt = 0
    rights = Counter()
    intents = Counter()
    keys = Counter()
    sample = None
    with zipfile.ZipFile(CORPUS) as bundle:
        names = [name for name in bundle.namelist() if name.startswith("TRACEGEN_PACK_") and name.endswith(".json")]
        for name in names:
            for row in json.loads(bundle.read(name))["candidates"]:
                thoughts += 1
                rights[str(row.get("rights_state") or "ASSENTE")] += 1
                intents[str(row.get("intent") or "ASSENTE")] += 1
                for key in row:
                    keys[key] += 1
                parts = row.get("parts") or row.get("parts_proposal")
                text = " ".join(str(row.get("text") or "").split())
                if isinstance(parts, list) and len(parts) == 3 and " ".join(str(part) for part in parts) == text:
                    primary += 1
                alts = row.get("alternative_cuts") or []
                if isinstance(alts, list):
                    alt += len(alts)
                if sample is None and alts:
                    sample = {"id": row.get("id"), "alts": alts[:1], "parts": parts}
    print("thoughts", thoughts, "primary", primary, "alt_rows", alt)
    print("rights", dict(rights))
    print("intents", dict(intents))
    print("keys", dict(keys))
    print("sample", json.dumps(sample, ensure_ascii=False)[:800])
    return 0 if not bad else 2


if __name__ == "__main__":
    raise SystemExit(main())
