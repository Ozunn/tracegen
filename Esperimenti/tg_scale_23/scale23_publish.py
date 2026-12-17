"""Scrive la copia di revisione e il suo PDF. Non sposta il libro attivo."""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_22"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_23"))

from scale17_walk import KIND
from scale22_common import canon, thoughts
from scale23_centers import _apply
from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.scale_diagnostic import render
from studio.services.scale_measures import density

HERE = Path(__file__).resolve().parent
OUT = HERE / "job_review"
ACTIVE = ROOT / "Esperimenti/active_diagnostic.json"
BASE_PDF = ROOT / "Esperimenti/tg_scale_22/job/Oracolo_TG_SCALE_22.pdf"
PROJECT = ROOT / "studio/data/project.json"
TITLE = "TG-SCALE-23 — COPIA DI REVISIONE, NON ATTIVA"
ADVICE = {"A", "H", "P", "V", "W"}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _paths(families: list) -> dict:
    found = {}
    for door in families:
        banks = door["banks"]
        found[door["letter"]] = len(banks[0]) * len(banks[1]) * len(banks[2]) if all(banks) else 0
    return found


def _changed(before: list, after: list) -> set[str]:
    old = {door["letter"]: door["banks"] for door in before}
    return {door["letter"] for door in after if door["banks"] != old[door["letter"]]}


def _walk(families: list, letters: set[str]) -> list[str]:
    bad = []
    for door in families:
        if door["letter"] not in letters:
            continue
        banks = door["banks"]
        kind = KIND[door["letter"]]
        typed = total = 0
        sense = ""
        for combo in itertools.product(*banks):
            row = judge(*combo, kind)
            typed += int(row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS")
            total += 1
            found = row.get("sense_id") or ""
            sense = sense or found
            if found != sense:
                bad.append(door["letter"])
                break
        print(door["letter"], typed, total, sense, flush=True)
        if typed != total or total == 0:
            bad.append(door["letter"])
    return bad


def main() -> int:
    before_active = ACTIVE.read_text(encoding="utf-8")
    before_pdf = _sha(BASE_PDF)
    before_project = _sha(PROJECT)
    source = json.loads((ROOT / "Esperimenti/tg_scale_22/job/families.json").read_text(encoding="utf-8"))
    copied = _apply(source)
    after_removal = _paths(copied)
    report = json.loads((HERE / "evidence" / "CENTRI_020_ESITI.json").read_text(encoding="utf-8"))
    agreed = set(report["greedy"]) & set(report["repair"]) & set(report["cp_sat"]["ids"])
    chosen = [row for row in report["records"] if row["ok"] and row["id"] in agreed]
    for door in copied:
        extra = [row["text"] for row in chosen if row["door"] == door["letter"]]
        if not extra:
            continue
        bank = door["banks"][1] + extra
        if not (text_fit(bank).get("ok") and choice_fit(len(bank)).get("ok")):
            print("non entra", door["letter"])
            return 3
        door["banks"][1] = bank
    if any(not bank for door in copied for bank in door["banks"]):
        print("colonna vuota")
        return 3
    old_paths = _paths(source)
    new_paths = _paths(copied)
    history = thoughts()
    fresh = {canon(row["text"]) for row in chosen}
    hits = dup = 0
    seen = set()
    for door in copied:
        if door["letter"] not in {row["door"] for row in chosen}:
            continue
        for combo in itertools.product(*door["banks"]):
            if not any(canon(part) in fresh for part in combo):
                continue
            key = canon(" ".join(combo))
            hits += int(key in history)
            dup += int(key in seen)
            seen.add(key)
    if hits or dup:
        print("history", hits, "dup", dup)
        return 5
    touched = _changed(source, copied)
    if "T" in touched or "Z" in touched:
        print("congelata")
        return 6
    bad = _walk(copied, touched)
    if bad:
        print("non tipate", bad)
        return 1
    made = render(OUT, copied, "CASELLARIO · 24 porte", TITLE, pdf_name="Oracolo_TG_SCALE_23_REVISIONE.pdf", title=TITLE)
    if not made.get("ok"):
        print(made.get("detail", "")[-400:])
        return 4
    import fitz
    pdf = Path(made["pdf"])
    doc = fitz.open(pdf)
    if doc.page_count != 100:
        print("pages", doc.page_count)
        return 4
    preview = HERE / "evidence" / "pagina_revisione.png"
    doc[8].get_pixmap(matrix=fitz.Matrix(1.2, 1.2)).save(preview)
    counts = density(copied)
    base_counts = density(source)
    advice = sum(new_paths[letter] for letter in ADVICE)
    summary = {
        "schema": "tracegen_tg_scale_23_review_v1", "active_pointer_moved": False,
        "title": TITLE, "pdf": str(pdf.relative_to(ROOT)).replace("\\", "/"),
        "pdf_sha256": _sha(pdf), "pages": doc.page_count,
        "paths_before": sum(old_paths.values()), "paths_after": sum(new_paths.values()),
        "paths_kept_after_removal": sum(after_removal.values()),
        "paths_lost": sum(old_paths.values()) - sum(after_removal.values()),
        "paths_new": sum(new_paths.values()) - sum(after_removal.values()),
        "words_before": base_counts["words_printed"], "words_after": counts["words_printed"],
        "words_per_page_before": base_counts["words_per_text_page"], "words_per_page_after": counts["words_per_text_page"],
        "forms_mean_before": base_counts["forms_mean"], "forms_mean_after": counts["forms_mean"],
        "forms_note": "TARGET_FORMS_TO_CONFIRM_AUTHOR: le forme distinte e le parole stampate restano due misure diverse.",
        "advice_paths_after": advice, "advice_path_pct_after": round(100 * advice / sum(new_paths.values()), 2),
        "centers_kept": [row["id"] for row in chosen], "doors_reread": sorted(touched),
        "baseline_pdf_unchanged": _sha(BASE_PDF) == before_pdf,
        "project_unchanged": _sha(PROJECT) == before_project,
        "active_diagnostic_unchanged": ACTIVE.read_text(encoding="utf-8") == before_active,
        "solver_status": report["cp_sat"]["status"],
        "methods_agree": set(report["greedy"]) == set(report["repair"]) == set(report["cp_sat"]["ids"]),
    }
    (HERE / "evidence" / "CONFRONTO.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in ("paths_before", "paths_after", "words_after", "words_per_page_after", "forms_mean_after", "centers_kept", "active_diagnostic_unchanged")}, ensure_ascii=False), flush=True)
    return 0 if summary["baseline_pdf_unchanged"] and summary["active_diagnostic_unchanged"] and summary["project_unchanged"] else 7


if __name__ == "__main__":
    raise SystemExit(main())
