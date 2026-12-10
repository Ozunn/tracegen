"""Micro-libro italiano reale (piccolo), profili A/B/C, tracce G0-G3."""
from __future__ import annotations

import json
from itertools import permutations, product
from pathlib import Path
from typing import List, Sequence, Tuple

from g1_sequence import g1_check
from g2_g3 import g2_check, g3_check
from morph_it import load_index

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results" / "microlibro"
OUT.mkdir(parents=True, exist_ok=True)

# Derivato da strutture proverbiali / aforistiche (formulazioni originali controllate)
PAGES = [
    {"page": 0, "words": ["il", "la", "ogni"]},  # mista DET (unsafe: il+ogni)
    {"page": 1, "words": ["tempo", "silenzio", "coraggio"]},
    {"page": 2, "words": ["cura", "insegna", "apre"]},
    {"page": 3, "words": ["ferite", "verita", "strade"]},
]

# Variante senza il+ogni nello stesso libro (candidato CEGIS)
PAGES_SAFE = [
    {"page": 0, "words": ["il", "la", "un"]},
    {"page": 1, "words": ["tempo", "silenzio", "coraggio"]},
    {"page": 2, "words": ["cura", "insegna", "apre"]},
    {"page": 3, "words": ["ferite", "verita", "strade"]},
]


def occs(pages):
    out = []
    for p in pages:
        for i, w in enumerate(p["words"]):
            out.append({"occ_id": f"p{p['page']}_i{i}", "page": p["page"], "surface": w})
    return out


def neighbors(page: int, n: int, profile: str) -> List[int]:
    if profile == "C":
        return list(range(n))
    if profile == "A":
        s = set()
        if page - 1 >= 0:
            s.add(page - 1)
        if page + 1 < n:
            s.add(page + 1)
        s.add(page)  # rivisita
        return sorted(s)
    if profile == "B":
        s = set()
        for d in (1, 2):
            if page - d >= 0:
                s.add(page - d)
            if page + d < n:
                s.add(page + d)
        s.add(page)
        return sorted(s)
    return list(range(n))


def enumerate_profile(pages, profile: str, length: int = 4):
    cells = occs(pages)
    n = len(pages)
    # DFS
    results = []

    def rec(path, used, page):
        if len(path) == length:
            results.append(path[:])
            return
        pages_next = range(n) if page is None else neighbors(page, n, profile)
        for p in pages_next:
            for cell in cells:
                if cell["page"] != p or cell["occ_id"] in used:
                    continue
                path.append(cell)
                used.add(cell["occ_id"])
                rec(path, used, p)
                used.remove(cell["occ_id"])
                path.pop()

    rec([], set(), None)
    return results


def evaluate_traces(traces, idx, limit_interesting: int = 120):
    interesting = []
    table = {"PASS": 0, "FAIL": 0, "UNKNOWN": 0, "mixed": 0}
    for tr in traces:
        words = [c["surface"] for c in tr]
        g1 = g1_check(words, idx)
        g2 = g2_check(words)
        g3 = g3_check(words)
        row = {
            "text": " ".join(words),
            "G0": "PASS",
            "G1": g1.verdict,
            "G2": g2["verdict"],
            "G3": g3["verdict"],
            "g1_reason": g1.reason,
            "g2_reason": g2.get("reason"),
        }
        if g1.verdict == "PASS" and g2["verdict"] == "PASS" and g3["verdict"] == "PASS":
            table["PASS"] += 1
            if len(interesting) < limit_interesting:
                interesting.append(row)
        elif "UNKNOWN" in (g1.verdict, g2["verdict"], g3["verdict"]):
            table["UNKNOWN"] += 1
        elif g1.verdict == "FAIL" or g2["verdict"] == "FAIL" or g3["verdict"] == "FAIL":
            table["FAIL"] += 1
        else:
            table["mixed"] += 1
    # unique texts
    uniq = []
    seen = set()
    for r in interesting:
        if r["text"] not in seen:
            seen.add(r["text"])
            uniq.append(r)
    return table, uniq


def main() -> None:
    idx = load_index()
    report = {"pages_unsafe": PAGES, "pages_safe": PAGES_SAFE, "profiles": {}}
    for name, pages in (("unsafe", PAGES), ("safe", PAGES_SAFE)):
        for profile in ("A", "B", "C"):
            traces = enumerate_profile(pages, profile, length=4)
            table, interesting = evaluate_traces(traces, idx)
            report["profiles"][f"{name}_{profile}"] = {
                "n_traces": len(traces),
                "table": table,
                "interesting_unique": len(interesting),
                "examples": interesting[:20],
            }
            (OUT / f"traces_{name}_{profile}.json").write_text(
                json.dumps(interesting, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
    # Controesempi residui sul unsafe C
    ce = []
    for tr in enumerate_profile(PAGES, "C", 4):
        words = tuple(c["surface"] for c in tr)
        if words[:2] == ("il", "ogni"):
            ce.append(" ".join(words))
            if len(ce) >= 5:
                break
    report["counterexamples_unsafe_C"] = ce
    (OUT / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # pagina leggibile
    lines = ["MICRO-LIBRO SAFE (sperimentale, non certificato)", ""]
    for p in PAGES_SAFE:
        lines.append(f"Pagina {p['page']}: " + "  ".join(p["words"]))
    lines.append("")
    best = report["profiles"]["safe_C"]["examples"][:10]
    lines.append("Esempi di tracce (G1+G2+G3 PASS nel modello dichiarato):")
    for e in best:
        lines.append("- " + e["text"])
    (OUT / "pagine.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        k: {
            "n": v["n_traces"],
            "interesting": v["interesting_unique"],
            "table": v["table"],
            "ex": [e["text"] for e in v["examples"][:5]],
        }
        for k, v in report["profiles"].items()
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
