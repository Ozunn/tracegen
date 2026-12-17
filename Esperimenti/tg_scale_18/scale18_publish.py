"""Pubblica l'anteprima 18 solo se i percorsi vecchi restano e i nuovi sono tipati."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale17_solve import ROLES
from scale17_walk import KIND, walk
from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_18"
SRC = ROOT / "Esperimenti" / "tg_scale_17" / "job"
KEEP = {
    SRC / "Oracolo_TG_SCALE_17.pdf": "3531fde9aa907320d96c0b7e925d91d5256b4e3032a0f50832a89f527eb4ba13",
    ROOT / "Esperimenti/tg_scale_16/job/Oracolo_TG_SCALE_16.pdf": "54e0d9f91d783f44c42e428a69ccd9542be290026d70938b48e6afa19de14eb3",
    ROOT / "Esperimenti/tg_scale_15/job/Oracolo_TG_SCALE_15.pdf": "69d1f688ba365e8027864705535abea6c567babdeba357d477a9a74d64a94aec",
    ROOT / "Esperimenti/tg_scale_14/job/Oracolo_TG_SCALE_14.pdf": "3c8f98ca7ed14554c501ed89eb99f42f4c420daf6c8cac33574477dd9eefc028",
    ROOT / "studio/data/project.json": "d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd",
}
ADVICE = {"A", "H", "P", "V", "W"}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    for path, digest in KEEP.items():
        if _sha(path) != digest:
            print("hash", path)
            return 2
    selected = json.loads((OUT / "evidence" / "P015_ELIGIBLE.json").read_text(encoding="utf-8"))
    families = json.loads((SRC / "families.json").read_text(encoding="utf-8"))
    before = {}
    for door in families:
        banks = door["banks"]
        before[door["letter"]] = judge(banks[0][0], banks[1][0], banks[2][0], KIND[door["letter"]]).get("sense_id")
    for door in families:
        order = ROLES[KIND[door["letter"]]]
        banks = [[text for text in bank if text] for bank in door["banks"]]
        for index, role in enumerate(order):
            banks[index] += [row["text"] for row in selected if row["door"] == door["letter"] and row["role"] == role]
            if not (text_fit(banks[index]).get("ok") and choice_fit(len(banks[index])).get("ok")):
                print("impaginazione", door["letter"], role)
                return 3
        door["banks"] = banks
    digest, doors, _pages = walk(families, "tg-scale-16-1")
    bad = [row["door"] for row in doors if row["typed"] != row["total"] or list(row["senses"]) != [before[row["door"]]]]
    if bad or any(_sha(path) != digest_ for path, digest_ in KEEP.items()):
        print("stop", bad)
        return 1
    made = render(
        OUT / "job", families, "CASELLARIO · 24 porte",
        "Prova TG-SCALE-18. Nessuna approvazione umana. Non e' la versione ufficiale.",
        pdf_name="Oracolo_TG_SCALE_18.pdf", title="L’Oracolo delle tracce — TG-SCALE-18",
    )
    if not made.get("ok") or any(_sha(path) != digest_ for path, digest_ in KEEP.items()):
        print("render", made.get("detail", "")[-400:])
        return 4
    counts = density(families)
    paths = sum(row["total"] for row in doors)
    advice = fragments = advice_fragments = 0
    for door in families:
        banks = door["banks"]
        fragments += sum(len(bank) for bank in banks)
        if door["letter"] in ADVICE:
            advice_fragments += sum(len(bank) for bank in banks)
            advice += len(banks[0]) * len(banks[1]) * len(banks[2])
    measures = (
        f"Percorsi tipati {paths} · Frammenti in anteprima {fragments}"
        f" · Porte popolate 24/24 · Parole per pagina di testo {counts['words_per_text_page']}"
        f" · Approvazione definitiva: non avviata (0)"
    )
    pdf = Path(made["pdf"])
    sha = _sha(pdf)
    snapshot = {
        "schema": "tracegen_tg_scale_18_snapshot_v1", "snapshot_id": hashlib.sha256(sha.encode()).hexdigest()[:32],
        "mode": "TG_SCALE_18", "diagnostic": True, "production_allowed": False, "certified": False,
        "current": False, "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
        "rules_version": "tg-scale-16-1",
        "input_sha256": "d9ecdfb21e626ad6e00b1b8d59fb8248dc74f87727507ea12f0c50e40c50543c",
        "pdf_sha256": sha, "footer": "Prova TG-SCALE-18. Nessuna approvazione umana. Non e' la versione ufficiale.",
        "measures": measures, "added_pieces": len(selected),
    }
    (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_18.pdf")
    summary = {
        "fingerprint_sha256": digest, "paths": paths, "words_printed": counts["words_printed"],
        "words_per_text_page": counts["words_per_text_page"], "forms_mean": counts["forms_mean"],
        "forms_median": counts["forms_median"], "forms_min": counts["forms_min"], "forms_max": counts["forms_max"],
        "fragments": fragments, "advice_paths": advice, "advice_path_pct": round(100 * advice / paths, 2),
        "advice_fragment_pct": round(100 * advice_fragments / fragments, 2), "pdf_sha256": sha, "measures": measures,
    }
    (OUT / "evidence" / "PUBLISHED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
