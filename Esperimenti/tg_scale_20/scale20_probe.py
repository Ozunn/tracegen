"""Esiti delle prove Q prima di qualsiasi modifica. Non pubblica."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import judge

HERE = Path(__file__).resolve().parent
INCOMING = HERE / "_incoming"


def main() -> int:
    manifest = json.loads((INCOMING / "MANIFEST.json").read_text(encoding="utf-8"))
    bad = []
    for item in manifest["files"]:
        path = INCOMING / item["path"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if path.stat().st_size != item["bytes"] or digest != item["sha256"]:
            bad.append(item["path"])
    probes = json.loads((INCOMING / "PROVE_Q.json").read_text(encoding="utf-8"))
    print("members", bad, flush=True)
    for row in probes["direct_di"]:
        hit = judge(*row["parts"], "NP_V_A_INF")
        print(row["id"], hit.get("formal"), hit.get("semantic"), hit.get("sense_id"), hit.get("formal_reasons"), hit.get("unknown_reasons"), hit.get("agreement"))
    families = json.loads((ROOT / "Esperimenti/tg_scale_19/job/families.json").read_text(encoding="utf-8"))
    hits = []
    for door in families:
        for bank in door["banks"]:
            for text in bank:
                if "consent" in text.casefold():
                    hits.append(door["letter"] + " " + text)
    print("existing", hits)
    return 0 if not bad else 2


if __name__ == "__main__":
    raise SystemExit(main())
