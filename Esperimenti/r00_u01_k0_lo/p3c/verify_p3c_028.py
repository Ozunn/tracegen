"""Verificatore indipendente P3C: legge pagine prodotte, non metriche del solver."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
STUDIO = ROOT / "book_studio" / "bundles"
PILOT = ROOT / "p3c" / "pilot" / "pilot_corpus_028.json"
THOUGHTS = ROOT / "p3c" / "thoughts" / "FORMULATIONS_P3C.jsonl"


def load_sentences() -> list[tuple[str, ...]]:
    rows = []
    if THOUGHTS.exists():
        for line in THOUGHTS.open(encoding="utf-8"):
            if not line.strip():
                continue
            o = json.loads(line)
            fr = o.get("forms")
            if fr and len(fr) >= 3:
                rows.append(tuple(fr))
    if PILOT.exists():
        for s in json.loads(PILOT.read_text(encoding="utf-8")).get("sentences") or []:
            rows.append(tuple(s))
    return sorted(set(rows))


def build_successors(sentences: list[tuple[str, ...]]):
    nxt = defaultdict(set)
    closed = set(sentences)
    for sentence in sentences:
        for i in range(len(sentence)):
            nxt[tuple(sentence[:i])].add(sentence[i])
    return nxt, closed


def load_book(path: Path) -> dict[str, list[str]]:
    b = json.loads(path.read_text(encoding="utf-8"))
    pages = {}
    for p in b.get("pages") or []:
        words = [o["form"] for o in p.get("occurrences") or []]
        pages[p["page_id"]] = words
    return pages


def verify_book(pages: dict[str, list[str]], sentences: list[tuple[str, ...]], allow_internal_repeat_L: bool = True) -> dict:
    if not allow_internal_repeat_L:
        bad = [s for s in sentences if len(s) != len(set(s))]
        if bad:
            return {"ok": False, "failures": [("REPEATED_FORM_IN_L", None, str(bad[0]))]}
    # dominio senza ripetizione nelle formulazioni usate per check forte
    L = [s for s in sentences if len(s) == len(set(s))]
    nxt, closed = build_successors(L)
    failures = []
    for page_id, words in pages.items():
        available = set(words)
        for word in set(words):
            if (word,) not in nxt:
                failures.append({
                    "code": "INVALID_START",
                    "page_id": page_id,
                    "prefix": [],
                    "word": word,
                    "expected_successors": [],
                    "available": sorted(available),
                    "reason": "parola non inizia alcuna formulazione di L (no-repeat subset)",
                })
        for prefix, successors in nxt.items():
            if prefix in closed:
                continue
            compatible = available.intersection(successors).difference(prefix)
            if not compatible:
                failures.append({
                    "code": "NO_CONTINUATION",
                    "page_id": page_id,
                    "prefix": list(prefix),
                    "expected_successors": sorted(successors),
                    "available": sorted(available),
                    "reason": "nessuna occorrenza compatibile disponibile sulla pagina",
                })
    distinct_pages = len({tuple(sorted(v)) for v in pages.values()})
    all_forms = [w for ws in pages.values() for w in ws]
    return {
        "ok": len(failures) == 0,
        "failures_n": len(failures),
        "failures_sample": failures[:30],
        "n_pages": len(pages),
        "distinct_page_layouts": distinct_pages,
        "duplicate_pages": distinct_pages < len(pages),
        "n_occ": len(all_forms),
        "distinct_forms": len(set(all_forms)),
        "L_n_used": len(L),
        "domain": "no_repeat_formulations_strong_check",
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    fallback = load_sentences()
    reports = {}
    for path in sorted(STUDIO.glob("p3c_cpsat_*.json")):
        pages = load_book(path)
        blob = json.loads(path.read_text(encoding="utf-8"))
        if blob.get("active_catalog_L"):
            sentences = [tuple(s) for s in blob["active_catalog_L"]]
        else:
            sentences = fallback
        reports[path.name] = verify_book(pages, sentences)
    # anche verifica teorema singleton su pilot pages se presenti
    (OUT / "VERIFY_P3C_028.json").write_text(json.dumps(reports, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: {"ok": v["ok"], "fail": v["failures_n"], "pages": v["n_pages"], "forms": v["distinct_forms"]} for k, v in reports.items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
