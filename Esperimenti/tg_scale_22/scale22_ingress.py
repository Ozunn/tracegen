"""Verifica che l'indice storico sia lo stesso archivio, senza pubblicarlo."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INCOMING = HERE / "_incoming"
CORPUS = ROOT / "Evergreen/archive_must_review/ingresso_smistato/TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
POOL_SHA = "06376e14c6a649d71ba98cbcd0ece2ab80b1a93ae8b92fb59a30a7e75f671263"
CORPUS_SHA = "90d7ed4db56619b824c6914992a36871a3958ee4295b26ac5aad671c7ca5ae19"


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    manifest = json.loads((INCOMING / "MANIFEST.json").read_text(encoding="utf-8"))
    for row in manifest["files"]:
        path = INCOMING / row["path"]
        if path.stat().st_size != row["bytes"] or _sha(path) != row["sha256"]:
            print("manifesto", row["path"])
            return 2
    if _sha(CORPUS) != CORPUS_SHA:
        print("corpus")
        return 3
    out = HERE / "staging" / "rebuild"
    out.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(
        [sys.executable, str(INCOMING / "build_index.py"), str(CORPUS), str(out)],
        check=False, capture_output=True, text=True,
    )
    print(done.stdout)
    if done.returncode != 0:
        print(done.stderr[-500:])
        return 4
    rebuilt = (out / "POOL_STORICO.jsonl").read_bytes().replace(b"\r\n", b"\n")
    digest = hashlib.sha256(rebuilt).hexdigest()
    print("pool_logical", digest, "bytes", len(rebuilt))
    return 0 if digest == POOL_SHA else 5


if __name__ == "__main__":
    raise SystemExit(main())
