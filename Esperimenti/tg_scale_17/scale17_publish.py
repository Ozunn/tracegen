"""Pubblica l'anteprima solo se il rettangolo allargato e' intero."""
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
from studio.services.page_fit import choice_fit, text_fit
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_measures import density

OUT = ROOT / "Esperimenti" / "tg_scale_17"
OLD = ROOT / "Esperimenti" / "tg_scale_16" / "job"
PDF15 = ROOT / "Esperimenti" / "tg_scale_15" / "job" / "Oracolo_TG_SCALE_15.pdf"
PDF14 = ROOT / "Esperimenti" / "tg_scale_14" / "job" / "Oracolo_TG_SCALE_14.pdf"
LIVE = ROOT / "studio" / "data" / "project.json"
ADVICE = {"A", "H", "P", "V", "W"}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    selected = json.loads((OUT / "evidence" / "SELECTED.json").read_text(encoding="utf-8"))
    baseline = json.loads((OUT / "evidence" / "BASELINE_24.json").read_text(encoding="utf-8"))
    families = json.loads((OLD / "families.json").read_text(encoding="utf-8"))
    live, pdf16, pdf15, pdf14 = _sha(LIVE), _sha(OLD / "Oracolo_TG_SCALE_16.pdf"), _sha(PDF15), _sha(PDF14)
    if _sha(OLD / "families.json") != baseline["families_sha256"]:
        raise SystemExit("famiglie cambiate")
    for door in families:
        order = ROLES[KIND[door["letter"]]]
        banks = [[text for text in bank if text] for bank in door["banks"]]
        for index, role in enumerate(order):
            banks[index] += [row["text"] for row in selected if row["door"] == door["letter"] and row["role"] == role]
            if not (text_fit(banks[index]).get("ok") and choice_fit(len(banks[index])).get("ok")):
                raise SystemExit(f"impaginazione {door['letter']} {role}")
        door["banks"] = banks
    digest, doors, _pages = walk(families, baseline["contract"])
    sense_of = {row["door"]: next(iter(row["senses"])) for row in baseline["doors"]}
    bad = [row["door"] for row in doors if row["typed"] != row["total"] or list(row["senses"]) != [sense_of[row["door"]]]]
    if bad or _sha(LIVE) != live:
        print("stop", bad)
        return 1
    made = render(
        OUT / "job", families, "CASELLARIO · 24 porte",
        "Prova TG-SCALE-17. Nessuna approvazione umana. Non e' la versione ufficiale.",
        pdf_name="Oracolo_TG_SCALE_17.pdf", title="L’Oracolo delle tracce — TG-SCALE-17",
    )
    if not made.get("ok") or _sha(OLD / "Oracolo_TG_SCALE_16.pdf") != pdf16 or _sha(PDF15) != pdf15 or _sha(PDF14) != pdf14 or _sha(LIVE) != live:
        print("render", made.get("detail", "")[-400:])
        return 2
    counts = density(families)
    paths = sum(row["total"] for row in doors)
    advice = 0
    fragments = advice_fragments = 0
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
        "schema": "tracegen_tg_scale_17_snapshot_v1", "snapshot_id": hashlib.sha256(sha.encode()).hexdigest()[:32],
        "mode": "TG_SCALE_17", "diagnostic": True, "production_allowed": False, "certified": False,
        "current": False, "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
        "rules_version": baseline["contract"], "input_sha256": "4c510818b9cd6af86ecec87245c14a3c64d06d5a2e6cc2e4a35e5247239c6b26",
        "pdf_sha256": sha, "footer": "Prova TG-SCALE-17. Nessuna approvazione umana. Non e' la versione ufficiale.",
        "measures": measures, "added_pieces": len(selected),
    }
    (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_17.pdf")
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
