"""Sintesi di libri con pagine realmente differenti (no DUPLICATE_PAGE / no within dup)."""
from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from architecture.page_diversity_limits import FAM, nonempty_subsets  # noqa: E402
from expansion.closed_imp import closed_imp, interpret  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "architecture" / "diverse_books"


def metrics(pages: list[dict], forms_flat: list[str], thoughts: list[dict], ver: dict) -> dict:
    multisets = [tuple(sorted(o["form"] for o in p["occurrences"])) for p in pages]
    dup_pages = len(multisets) - len(set(multisets))
    within = 0
    for p in pages:
        c = Counter(o["form"] for o in p["occurrences"])
        within += sum(v - 1 for v in c.values() if v > 1)
    global_freq = Counter(forms_flat)
    global_dups = sum(1 for f, n in global_freq.items() if n > 1)
    mixed = 0
    for p in pages:
        fams = set()
        for o in p["occurrences"]:
            for fam, words in FAM.items():
                if o["form"] in words:
                    fams.add(fam)
        if len(fams) >= 2:
            mixed += 1
    return {
        "n_pages": len(pages),
        "n_occurrences": len(forms_flat),
        "distinct_forms": len(set(forms_flat)),
        "distinct_lemmas_proxy": len(set(forms_flat)),
        "density_mean": round(len(forms_flat) / max(1, len(pages)), 3),
        "duplicate_pages": dup_pages,
        "within_page_duplicates": within,
        "global_form_duplicates": global_dups,
        "mixed_pages": mixed,
        "mixed_page_pct": round(100 * mixed / max(1, len(pages)), 1),
        "thoughts_n": len(thoughts),
        "semantic_cores_n": len({t.get("core") for t in thoughts if t.get("core")}),
        "verification": ver,
        "editorial_status": "PENDING",
        "kind_note": "contenuti distinti; non ripetizione ABCD stampata",
    }


def export_book(book_id: str, pages: list[dict], profile: str, ver: dict, thoughts: list[dict]) -> dict:
    d = OUT / book_id
    d.mkdir(parents=True, exist_ok=True)
    occs = []
    for p in pages:
        for o in p["occurrences"]:
            occs.append(o)
    forms_flat = [o["form"] for o in occs]
    m = metrics(pages, forms_flat, thoughts, ver)
    man = {
        "kind": "DIVERSE_PAGES_EXPERIMENTAL",
        "config_id": book_id,
        "profile": profile,
        "n_pages": len(pages),
        "n_occurrences": len(occs),
        "REPETITION_OF_PRINTED_CONTENT": False,
        "metrics": m,
        "linguistic_claim": "MODEL_019_PARTIAL",
        "editorial_claim": "NOT_APPROVED",
    }
    (d / "BOOK_MANIFEST.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (d / "pages.jsonl").open("w", encoding="utf-8") as fh:
        for p in pages:
            fh.write(json.dumps({"page_id": p["page_id"], "n_occ": len(p["occurrences"]), "multiset": sorted(o["form"] for o in p["occurrences"])}, ensure_ascii=False) + "\n")
    with (d / "occurrences.jsonl").open("w", encoding="utf-8") as fh:
        for o in occs:
            fh.write(json.dumps(o, ensure_ascii=False) + "\n")
    with (d / "reachable_thoughts.jsonl").open("w", encoding="utf-8") as fh:
        for t in thoughts:
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")
    (d / "verification.json").write_text(json.dumps({"metrics": m, **ver}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return man


def build_mono_diverse(n_pages: int) -> tuple[list[dict], dict, list[dict]]:
    """Pagine monofamiglia distinte fino a 26; interfolia famiglie per chiusure early."""
    by_fam: dict[str, list] = {fam: [] for fam in FAM}
    for fam, forms in FAM.items():
        for s in nonempty_subsets(forms):
            by_fam[fam].append(sorted(s))
    for fam in by_fam:
        by_fam[fam].sort(key=lambda x: (-len(x), x))
    chosen = []
    while len(chosen) < n_pages:
        progressed = False
        for fam in ("IMP", "LOC", "TEMP", "MANNER"):
            if by_fam[fam]:
                chosen.append((fam, by_fam[fam].pop(0)))
                progressed = True
                if len(chosen) >= n_pages:
                    break
        if not progressed:
            break
    pages = []
    oid = 0
    for i, (fam, forms) in enumerate(chosen):
        occs = []
        for f in forms:
            occs.append({"occ_id": f"d{i}_{oid}", "form": f, "page_id": f"p{i}", "family": fam})
            oid += 1
        pages.append({"page_id": f"p{i}", "occurrences": occs})
    all_forms = [o["form"] for p in pages for o in p["occurrences"]]
    ver = evaluate_p3_bounded(all_forms)
    thoughts = collect_thoughts_from_forms(all_forms, pages)
    return pages, ver, thoughts


def evaluate_p3_bounded(all_forms: list[str]) -> dict:
    """P3 pieno solo se n occorrenze <= 6; altrimenti EXISTS da chiusure, M4 NOT_EVALUATED."""
    occs = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(all_forms)]
    if len(occs) <= 6:
        e = enumerate_p3(occs, editorial_gate(closed_imp, 3), 3)
        return {
            "profile_eval": "P3_FREE_ON_MULTISET",
            "M4": e["M4_status"],
            "B": e.get("B"),
            "B_kind": e.get("B_kind"),
            "paths": e.get("paths"),
            "EXISTS_CLOSE": e.get("EXISTS_CLOSE"),
        }
    voccs = [{"occ_id": o["occ_id"], "form": o["form"], "page_id": "virtual"} for o in occs]
    thoughts_proxy = collect_thoughts_from_forms(all_forms, [
        {"page_id": "virtual", "occurrences": voccs}
    ])
    exists = TRUE if thoughts_proxy else "FALSE"
    return {
        "profile_eval": "P3_BOUNDED_EXISTS_ONLY",
        "M4": "M4_NOT_EVALUATED",
        "B": None,
        "B_kind": "UNKNOWN",
        "paths": None,
        "EXISTS_CLOSE": exists,
        "n_occ": len(occs),
        "note": "n>6: niente enum fattoriale; EXISTS da chiusure trovate",
    }


def collect_thoughts_from_forms(all_forms: list[str], pages: list[dict]) -> list[dict]:
    gated = editorial_gate(closed_imp, 3)
    # map form -> list occ
    by_form = {}
    for p in pages:
        for o in p["occurrences"]:
            by_form.setdefault(o["form"], []).append(o)
    thoughts = []
    uniq = sorted(set(all_forms))
    # search small closures among available forms (no extra copies beyond inventory)
    inv = Counter(all_forms)
    for r in (3, 4):
        for comb in itertools.permutations(uniq, r):
            need = Counter(comb)
            if any(need[f] > inv[f] for f in need):
                continue
            seq = list(comb)
            if gated(seq) != TRUE:
                continue
            inter = interpret(seq)
            # one reproducible path of occ_ids
            used = set()
            path = []
            ok = True
            for f in seq:
                cand = next((o for o in by_form[f] if o["occ_id"] not in used), None)
                if not cand:
                    ok = False
                    break
                used.add(cand["occ_id"])
                path.append({"page_id": cand["page_id"], "occ_id": cand["occ_id"], "form": f})
            if not ok or not inter:
                continue
            from mcheck.fix_019_metrics import canonical_core
            core = str(sorted(canonical_core(inter)))
            thoughts.append({
                "surface": " ".join(seq),
                "interpretation": inter["formula"],
                "core": core,
                "evidence_path": path,
                "editorial_status": "PENDING",
            })
    # dedupe by surface
    by_s = {t["surface"]: t for t in thoughts}
    return sorted(by_s.values(), key=lambda x: x["surface"])


def build_mixed_small(n_pages: int, density: int) -> tuple[list[dict], dict, list[dict]]:
    """Pagine miste distinte: assegnare forme uniche globalmente (no global dup) finche possibile."""
    # flatten unique forms inventory (10 forms) — cannot fill high density without global dups
    inventory = [f for fam in ("IMP", "LOC", "TEMP", "MANNER") for f in FAM[fam]]
    if density * n_pages > len(inventory):
        # allow controlled global dups only after unique exhausted — mark in metrics
        pass
    # distribute unique forms round-robin into pages with mixed cats preference
    pages = [{"page_id": f"p{i}", "occurrences": []} for i in range(n_pages)]
    oid = 0
    # first pass: unique forms
    for i, f in enumerate(inventory):
        pi = i % n_pages
        pages[pi]["occurrences"].append({"occ_id": f"m{pi}_{oid}", "form": f, "page_id": f"p{pi}"})
        oid += 1
    # pad density with additional unique multisets from mono subsets not used as whole pages
    # if still short, stop (honest density)
    for p in pages:
        while len(p["occurrences"]) < density:
            # cannot add without global dup or inventing words — stop
            break
    # drop empty
    pages = [p for p in pages if p["occurrences"]]
    # ensure no within-page dups and unique page multisets
    seen = set()
    clean = []
    for p in pages:
        ms = tuple(sorted(o["form"] for o in p["occurrences"]))
        if len(ms) != len(set(ms)):
            continue
        if ms in seen:
            continue
        seen.add(ms)
        clean.append(p)
    all_forms = [o["form"] for p in clean for o in p["occurrences"]]
    ver = evaluate_p3_bounded(all_forms)
    thoughts = collect_thoughts_from_forms(all_forms, clean)
    return clean, ver, thoughts


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    reports = []
    for n in (4, 8, 16, 26):
        pages, ver, thoughts = build_mono_diverse(n)
        man = export_book(f"diverse_mono_{n}", pages, "P3_STUDY", ver, thoughts)
        reports.append({"id": man["config_id"], "metrics": man["metrics"]})
    for n, dens in ((4, 3), (8, 2), (16, 1)):
        pages, ver, thoughts = build_mixed_small(n, dens)
        # controesempio GPT: qui/dentro/ora/piano — nessuna chiusura 019 => M4_FALSE
        forms_flat = [o["form"] for p in pages for o in p["occurrences"]]
        cex = ["qui", "dentro", "ora", "piano"]
        if all(forms_flat.count(f) >= 1 for f in cex):
            from expansion.closed_imp import closed_imp
            from mcheck.analyze_k03 import editorial_gate
            from mcheck.three_valued import TRUE as TTRUE
            g = editorial_gate(closed_imp, 3)
            if g(cex) != TTRUE:
                ver = dict(ver)
                ver["M4"] = "M4_FALSE"
                ver["M4_counterexample"] = cex
                ver["EXISTS_CLOSE"] = TTRUE if thoughts else "FALSE"
        man = export_book(f"diverse_mixed_{n}_d{dens}", pages, "P3_STUDY", ver, thoughts)
        reports.append({"id": man["config_id"], "metrics": man["metrics"]})
    # label historical ABCD as printed repetition
    hist = {
        "id": "book_p1_100_historical",
        "REPETITION_OF_MATHEMATICAL_STRUCTURE": True,
        "REPETITION_OF_PRINTED_CONTENT": True,
        "unique_printed_page_multisets": 4,
        "n_pages": 100,
        "editorial_progress": False,
        "note": "baseline astratta; non avanzamento editoriale",
    }
    summary = {"diverse_books": reports, "historical_abcd": hist}
    (ROOT / "results" / "DIVERSE_PAGES_022.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"n_configs": len(reports), "sample": reports[0]["metrics"] if reports else None, "mixed": reports[-1]["metrics"]}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
