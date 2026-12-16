"""Esperimento P1 anello periodico A-B-C-D — riproduzione GPT 100/200 pagine."""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import closed_imp, interpret  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.fix_019_metrics import canonical_core  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

FAM = {
    "A": ["respira", "ascolta", "osserva", "cambia"],
    "B": ["qui", "dentro"],
    "C": ["ora", "ancora", "oggi"],
    "D": ["piano"],
}
ORDER = ["A", "B", "C", "D"]


def build_book(n_pages: int) -> dict:
    pages = []
    occs = []
    oid = 0
    for i in range(n_pages):
        fam = ORDER[i % 4]
        forms = FAM[fam]
        page_occs = []
        for f in forms:
            o = {"occ_id": f"p{i}_o{oid}", "form": f, "page_id": f"p{i}", "family": fam}
            page_occs.append(o)
            occs.append(o)
            oid += 1
        pages.append({"page_id": f"p{i}", "family": fam, "occurrences": page_occs})
    return {"n_pages": n_pages, "pages": pages, "occurrences": occs, "profile": "P1_RING_FIXED_EXPERIMENTAL"}


def neighbors(i: int, n: int, direction: int) -> int:
    return (i + direction) % n


def enumerate_horizon(book: dict, horizon: int = 4) -> dict:
    """Percorsi P1: start page+occ, direzione fissa, niente rivisita immediata pagina."""
    pages = book["pages"]
    n = len(pages)
    gated = editorial_gate(closed_imp, 3)
    paths = 0
    first3 = first4 = fail = 0
    first_surfaces = set()
    cores = set()
    B = 0
    # preindex forms per page
    for start in range(n):
        for direction in (1, -1):
            start_occs = pages[start]["occurrences"]
            for o0 in start_occs:
                # DFS di lunghezza esattamente horizon scelte
                def rec(page_i, used, seq_forms, depth):
                    nonlocal paths, first3, first4, fail, B
                    if depth == horizon:
                        paths += 1
                        # first closure along this path
                        hit = None
                        for k in range(1, horizon + 1):
                            if gated(seq_forms[:k]) == TRUE:
                                hit = k
                                first_surfaces.add(" ".join(seq_forms[:k]))
                                inter = interpret(seq_forms[:k])
                                if inter:
                                    cores.add(canonical_core(inter))
                                break
                        if hit is None:
                            fail += 1
                        else:
                            B = max(B, hit)
                            if hit == 3:
                                first3 += 1
                            elif hit == 4:
                                first4 += 1
                        return
                    nxt = neighbors(page_i, n, direction)
                    for o in pages[nxt]["occurrences"]:
                        if o["occ_id"] in used:
                            continue
                        used.add(o["occ_id"])
                        seq_forms.append(o["form"])
                        rec(nxt, used, seq_forms, depth + 1)
                        seq_forms.pop()
                        used.remove(o["occ_id"])

                used = {o0["occ_id"]}
                rec(start, used, [o0["form"]], 1)

    return {
        "paths": paths,
        "first_close_3": first3,
        "first_close_4": first4,
        "failed": fail,
        "B": B if fail == 0 else None,
        "B_kind": "EXACT" if fail == 0 else "UNKNOWN",
        "first_surfaces_n": len(first_surfaces),
        "first_surfaces": sorted(first_surfaces),
        "sense_cores_n": len(cores),
        "n_occurrences": len(book["occurrences"]),
    }


def prove_local_invariant() -> dict:
    """In ogni finestra di 4 pagine consecutive, entrambe le direzioni: una pagina per famiglia."""
    ok_fwd = ok_bwd = True
    for start in range(4):
        fwd = [ORDER[(start + k) % 4] for k in range(4)]
        bwd = [ORDER[(start - k) % 4] for k in range(4)]
        if sorted(fwd) != sorted(ORDER):
            ok_fwd = False
        if sorted(bwd) != sorted(ORDER):
            ok_bwd = False
    return {
        "claim": "ogni finestra 4 pagine (anello ABCD) contiene esattamente una famiglia A,B,C,D per direzione",
        "forward_ok": ok_fwd,
        "backward_ok": ok_bwd,
        "why_M4_horizon4": (
            "IMP e sempre in famiglia A; se A nelle prime 3 scelte -> R_IMP_2ADV; "
            "se A solo alla 4 -> R_IMP_3ADV con IMP finale"
        ),
        "independent_of_total_pages": True,
        "requires": "anello periodico ABCD compatibile; non disposizione arbitraria",
    }


def export_book(book: dict, stats: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    n = book["n_pages"]
    man = {
        "kind": "EXPERIMENTAL_P1_RING_NOT_PRODUCT",
        "profile": "P1_RING_FIXED_EXPERIMENTAL",
        "n_pages": n,
        "n_occurrences": len(book["occurrences"]),
        "density_occ_per_page": round(len(book["occurrences"]) / n, 3),
        "verification": {k: stats[k] for k in ("paths", "first_close_3", "first_close_4", "failed", "B", "B_kind", "first_surfaces_n", "sense_cores_n")},
        "linguistic_claim": "MODEL_019_PARTIAL_ONLY",
        "editorial_claim": "NOT_APPROVED",
    }
    (out_dir / "BOOK_MANIFEST.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    with (out_dir / "pages.jsonl").open("w", encoding="utf-8") as fh:
        for p in book["pages"]:
            fh.write(json.dumps({"page_id": p["page_id"], "family": p["family"], "n_occ": len(p["occurrences"])}, ensure_ascii=False) + "\n")
    with (out_dir / "occurrences.jsonl").open("w", encoding="utf-8") as fh:
        for o in book["occurrences"]:
            fh.write(json.dumps(o, ensure_ascii=False) + "\n")
    with (out_dir / "reachable_thoughts.jsonl").open("w", encoding="utf-8") as fh:
        for s in stats["first_surfaces"]:
            inter = interpret(s.split())
            fh.write(json.dumps({
                "surface": s,
                "interpretation": None if not inter else inter.get("formula"),
                "evidence_path_exists": True,
                "editorial_status": "PENDING",
            }, ensure_ascii=False) + "\n")
    (out_dir / "verification.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    inv = prove_local_invariant()
    results = {"invariant": inv, "by_pages": {}}
    gpt_ok = True
    for n_pages, expect in (
        (100, {"paths": 4800, "first3": 3600, "first4": 1200, "occ": 250}),
        (200, {"paths": 9600, "first3": 7200, "first4": 2400, "occ": 500}),
    ):
        book = build_book(n_pages)
        stats = enumerate_horizon(book, 4)
        out = ROOT / "architecture" / f"book_p1_{n_pages}"
        export_book(book, stats, out)
        match = (
            stats["paths"] == expect["paths"]
            and stats["first_close_3"] == expect["first3"]
            and stats["first_close_4"] == expect["first4"]
            and stats["failed"] == 0
            and stats["n_occurrences"] == expect["occ"]
            and stats["B"] == 4
        )
        gpt_ok = gpt_ok and match
        results["by_pages"][str(n_pages)] = {
            "match_gpt": match,
            "stats": {k: stats[k] for k in ("paths", "first_close_3", "first_close_4", "failed", "B", "first_surfaces_n", "sense_cores_n", "n_occurrences")},
            "export_dir": str(out.relative_to(ROOT)),
        }
    # surfaces should be 136
    s100 = results["by_pages"]["100"]["stats"]["first_surfaces_n"]
    results["surfaces_136"] = s100 == 136
    results["cores_68"] = results["by_pages"]["100"]["stats"]["sense_cores_n"] == 68
    results["all_gpt_reproduced"] = gpt_ok and results["surfaces_136"] and results["cores_68"]
    (ROOT / "results" / "P1_RING_EXPERIMENT_021.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "all_ok": results["all_gpt_reproduced"],
        "100": results["by_pages"]["100"],
        "200": results["by_pages"]["200"],
        "surfaces": s100,
        "cores": results["by_pages"]["100"]["stats"]["sense_cores_n"],
    }, indent=2))
    return 0 if results["all_gpt_reproduced"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
