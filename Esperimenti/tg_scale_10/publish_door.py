"""Stampa la porta E solo dopo il cubo pieno sul contratto ormai consolidato."""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import judge
from studio.services.porte_contract import load_contracts
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import place_door
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_10"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato"
PACK = ARCHIVE / "TRACEGEN_PACK_008_CASELLARIO.zip"
PATCH = ARCHIVE / "TRACEGEN_TG_SCALE_10_PATCH_P008_S04.zip"
FAMILIES = ROOT / "Esperimenti" / "tg_scale_08" / "job" / "families.json"
LIVE = ROOT / "studio" / "data" / "project.json"


def _good(row: dict) -> bool:
    return row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS" and row.get("sense_id") == "custodire_ricordo"


def main() -> int:
    live_before = hashlib.sha256(LIVE.read_bytes()).hexdigest()
    with zipfile.ZipFile(PACK) as bundle:
        pack = json.loads(bundle.read("TRACEGEN_PACK_008_CASELLARIO.json"))
    with zipfile.ZipFile(PATCH) as bundle:
        patch = json.loads(bundle.read("PATCH_P008_S04.json"))
    item = next(row for row in pack["banks"]["subject"] if row["id"] == "P008-S04")
    if item["text"] != patch["replacement"]["expected_old_text"]:
        raise SystemExit("pack originale cambiato")
    item["text"] = patch["replacement"]["text"]
    banks = [[row["text"] for row in pack["banks"][role]] for role in ("subject", "predicate", "object")]
    ok = sum(_good(judge(*combo, "N")) for combo in itertools.product(*banks))
    if ok != 1000 or load_contracts()["version"] != "tg-scale-10-1":
        raise SystemExit("cubo non pieno sul contratto consolidato: %s" % ok)
    book = json.loads(FAMILIES.read_text(encoding="utf-8"))
    before = {row["letter"]: row["banks"] for row in book if row["letter"] != "E"}
    place_door(book, "E", banks)
    after = {row["letter"]: row["banks"] for row in book if row["letter"] != "E"}
    if before != after:
        raise SystemExit("porte A-D cambiate")
    cover = "CASELLARIO · 5 porte"
    footer = "Prova TG-SCALE-10. Nessuna approvazione umana. Non e' la versione ufficiale."
    made = render(OUT / "job", book, cover, footer, pdf_name="Oracolo_TG_SCALE_10.pdf", title="L’Oracolo delle tracce — TG-SCALE-10")
    if not made.get("ok"):
        raise SystemExit("anteprima non scritta")
    pdf = Path(made["pdf"])
    pdf_sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    counts = density(book)
    snapshot = {
        "schema": "tracegen_tg_scale_10_snapshot_v1",
        "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
        "mode": "TG_SCALE_10_CASELLARIO",
        "footer": footer,
        "diagnostic": True, "production_allowed": False, "certified": False, "current": False,
        "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
        "rules_version": "tg-scale-10-1",
        "input_sha256": hashlib.sha256(PACK.read_bytes()).hexdigest(),
        "pdf_sha256": pdf_sha, "source_state": "RAW_READ",
        "replaced_door": "E",
        "rectangle": [len(bank) for bank in banks],
    }
    (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_10.pdf")
    report = {
        "promoted": True,
        "door_replaced": True,
        "official_1000": ok,
        "version": "tg-scale-10-1",
        "pdf_sha256": pdf_sha,
        "counts": counts,
        "admitted": 0,
        "live_unchanged": hashlib.sha256(LIVE.read_bytes()).hexdigest() == live_before,
        "previous_pdf": "Esperimenti/tg_scale_08/job/Oracolo_TG_SCALE_08.pdf",
    }
    (OUT / "evidence" / "DOOR_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("official_1000", "pdf_sha256", "counts", "live_unchanged")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
