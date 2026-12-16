"""Contratto sperimentale P3C_WINDOW: copertura su finestre contigue (non anello)."""
from __future__ import annotations

import json
from pathlib import Path

from p3c_core_030 import build_successors, open_prefixes

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"


def verify_window_book(
    pages: list[list[str]],
    sentences: list[tuple[str, ...]],
    W: int,
    require_valid_starts: bool = True,
) -> dict:
    """
    SINGLE_PAGE_COVERAGE: ogni pagina copre tutti i prefissi aperti.
    WINDOW_COVERAGE: ogni finestra contigua di ampiezza W copre.
    GLOBAL_COVERAGE: unione di tutte le pagine copre.
    Nessun wrap ultima->prima.

    require_valid_starts (esperimento): la traccia deve poter INIZIARE da una forma
    presente in starts; NON impone che ogni parola stampata sia un inizio (non e' all-start).
    """
    nxt, closed = build_successors(sentences)
    opens = open_prefixes(nxt, closed)
    starts = nxt.get((), set())
    n = len(pages)
    page_sets = [set(p) for p in pages]
    failures = []
    # unicita / densita / dups
    layouts = [tuple(sorted(p)) for p in pages]
    dens = {len(p) for p in pages}
    pages_without_start = 0
    for i, p in enumerate(pages):
        if len(p) != len(set(p)):
            failures.append({"code": "INTERNAL_DUP", "page": i})
        if require_valid_starts and not set(p).intersection(starts):
            pages_without_start += 1
            failures.append({"code": "PAGE_WITHOUT_VALID_START", "page": i})

    def covers(avail: set[str], used_forms: set[str] | None = None) -> list[dict]:
        # used_forms: forme gia usate nella traccia (opzionale); qui verifica strutturale senza traccia
        bad = []
        for pref in opens:
            succs = nxt[pref]
            # occorrenze gia usate: se successore e' nel prefisso stesso, ancora deve stare sulla pagina
            if not avail.intersection(succs).difference(pref):
                # differenza pref come in prova originale
                if not (avail & succs) - set(pref):
                    bad.append({"prefix": list(pref), "expected": sorted(succs)})
        return bad

    single_fail = 0
    for i, avail in enumerate(page_sets):
        bad = covers(avail)
        if bad:
            single_fail += 1
            if len(failures) < 30:
                failures.append({"code": "SINGLE_PAGE_MISS", "page": i, "n": len(bad)})

    window_checks = 0
    window_fail = 0
    if W < 1:
        return {"ok": False, "reason": "W<1"}
    n_windows = max(0, n - W + 1)
    for i in range(n_windows):
        union = set()
        for j in range(i, i + W):
            union |= page_sets[j]
        bad = covers(union)
        window_checks += len(opens)  # un controllo per prefisso
        if bad:
            window_fail += 1
            if len(failures) < 40:
                failures.append({"code": "WINDOW_MISS", "start_page": i, "W": W, "sample": bad[:2]})

    global_union = set().union(*page_sets) if page_sets else set()
    global_bad = covers(global_union)

    start_ok = pages_without_start == 0 if require_valid_starts else True
    return {
        "ok": window_fail == 0 and start_ok and not any(f["code"] == "INTERNAL_DUP" for f in failures),
        "profile": "P3C_WINDOW",
        "P3C_STRICT": False,
        "EDITORIAL_PENDING": True,
        "W": W,
        "n_pages": n,
        "n_windows": n_windows,
        "open_prefixes_n": len(opens),
        "window_prefix_checks": window_checks,
        "window_failures_n": window_fail,
        "SINGLE_PAGE_COVERAGE": single_fail == 0,
        "WINDOW_COVERAGE": window_fail == 0,
        "GLOBAL_COVERAGE": len(global_bad) == 0,
        "pages_with_valid_start": n - pages_without_start,
        "distinct_layouts": len(set(layouts)),
        "densities": sorted(dens),
        "no_ring": True,
        "failures_sample": failures[:25],
        "require_valid_starts": require_valid_starts,
        "NOTE": "compromesso sperimentale; non all-start; non sostituisce P3C rigoroso",
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    # se esistono pagine GPT importate, verificale; altrimenti solo contratto documentato
    probe = ROOT / "p3c" / "pilot" / "window_probe_030"
    pages_path = None
    for cand in probe.rglob("PAGES.json"):
        pages_path = cand
        break
    catalog_path = None
    for cand in probe.rglob("CATALOG.json"):
        catalog_path = cand
        break
    report = {"contract": "P3C_WINDOW", "implemented": True, "runs": []}
    if pages_path and catalog_path:
        cat = json.loads(catalog_path.read_text(encoding="utf-8"))
        sentences = []
        items = cat if isinstance(cat, list) else (cat.get("sentences") or cat.get("formulations") or cat.get("thoughts") or [])
        for s in items:
            if isinstance(s, dict):
                fr = s.get("forms") or (s.get("surface") or "").split()
                if fr:
                    sentences.append(tuple(fr))
            elif isinstance(s, str):
                sentences.append(tuple(s.split()))
            else:
                sentences.append(tuple(s))
        raw = json.loads(pages_path.read_text(encoding="utf-8"))
        pages = []
        for p in raw if isinstance(raw, list) else raw.get("pages") or []:
            if isinstance(p, dict):
                words = p.get("words") or [o["form"] for o in p.get("occurrences") or []]
            else:
                words = list(p)
            pages.append(words)
        for W in (4, 5):
            report["runs"].append(verify_window_book(pages, sentences, W))
        bal = None
        for cand in probe.rglob("PAGES_BALANCED.json"):
            bal = cand
            break
        if bal:
            rawb = json.loads(bal.read_text(encoding="utf-8"))
            pages_b = []
            for p in rawb if isinstance(rawb, list) else rawb.get("pages") or []:
                words = p.get("words") if isinstance(p, dict) else list(p)
                if isinstance(p, dict) and not words:
                    words = [o["form"] for o in p.get("occurrences") or []]
                pages_b.append(words)
            report["runs"].append({"balanced": True, **verify_window_book(pages_b, sentences, 5)})
    else:
        report["ZIP_OR_PAGES_MISSING"] = True
        report["NOTE"] = "Contratto pronto; eseguire dopo import ZIP GPT"
    (OUT / "WINDOW_CONTRACT_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "runs": len(report["runs"]),
        "missing": report.get("ZIP_OR_PAGES_MISSING", False),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
