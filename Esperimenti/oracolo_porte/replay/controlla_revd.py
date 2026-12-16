"""Controllo del pacchetto REV.E. Non usa il database grande."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
for folder in [HERE.parent / "sources", *HERE.parents]:
    if (folder / "studio").is_dir():
        sys.path.insert(0, str(folder))
        break


def main() -> int:
    from studio.services.oracle_porte_select import cover_failures

    banks = []
    for role in ("SQUARE", "TRIANGLE", "CIRCLE"):
        banks.append([
            {"id": role + "1", "text": role + "1"},
            {"id": role + "2", "text": role + "2"},
        ])

    def judge(square: str, triangle: str, circle: str, _letter: str) -> dict:
        fail = square.endswith("1") and triangle.endswith("1") and circle.endswith("1")
        return {"formal": "FORMAL_FAIL" if fail else "FORMAL_PASS"}

    done = cover_failures(banks, judge, "Z")
    kept = {row["id"] for bank in done["banks"] for row in bank}
    if done["fail"] != 0 or done["clean"] is not True or {"SQUARE1", "TRIANGLE1", "CIRCLE1"} <= kept:
        print("selettore", done["fail"], kept)
        return 1
    cards = json.loads((HERE / "schede_minime.json").read_text(encoding="utf-8"))
    patterns = cards["verbs"]["rivelare"]["patterns"]
    if not any(slot["slot"] == "object" for pattern in patterns for slot in pattern["slots"]):
        print("scheda rivelare senza oggetto")
        return 1
    doc = fitz.open(HERE / "Oracolo_Porte_REVE_A5.pdf")
    if doc.page_count != 100:
        print("pagine", doc.page_count)
        return 1
    if "pagina 29" not in doc[4].get_text("text"):
        print("manca il rinvio alla pagina")
        return 1
    manifest = json.loads((HERE / "revd_page_manifest.json").read_text(encoding="utf-8"))
    page = next(row for row in manifest if row.get("page") == 30 and row.get("kind") == "text")
    tokens = len(doc[29].get_text("text").split())
    if page["rows"] != page["offered"] or page["words"] >= tokens:
        print("metrica", page["words"], tokens, page["rows"], page["offered"])
        return 1
    if page["words"] < 300:
        print("pagina 30 sotto le 300 parole dei pezzi", page["words"])
        return 1
    share = json.loads((HERE / "rapporto_porte.json").read_text(encoding="utf-8"))
    if share["exact_80_20"] is not False:
        print("rapporto")
        return 1
    print("selettore pulito, un pezzo del terzetto e uscito")
    print("pagine", doc.page_count)
    print("pagina 30 parole dei pezzi", page["words"], "elementi nel testo", tokens)
    print("consigli sulle frasi controllate", share["advice_percent"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
