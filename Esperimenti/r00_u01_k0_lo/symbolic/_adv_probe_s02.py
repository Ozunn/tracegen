"""Probe avversariale S02 (one-shot)."""
from __future__ import annotations

import sqlite3
from itertools import product

from symbolic.coexistence import build_mixed_book
from symbolic.candidate_search import query_role_candidates
from symbolic.expansion_s01 import micro_gate_s01
from symbolic.family_contract import load_family
from symbolic.morph_fixture import FIX_DB
from symbolic.verify_trace import verify_trace


def main() -> None:
    r = micro_gate_s01(cancel_flag=[True])
    assert r["status"] == "CANCELLED", r

    book = build_mixed_book()
    print(
        "mixed",
        book["ok"],
        book["pages_n"],
        "collisions",
        book["id_collisions"],
        "dead",
        book["dead_ends"],
    )

    f2 = load_family("S02_ADV_VFUT_ADJ_N")["verify"]
    n_pass = n_fail = n_part = 0
    for t in product(*[f2["lexica"][s] for s in f2["symbols"]]):
        vr = verify_trace(list(t), list(f2["symbols"]), family=f2)
        o = vr["overall_machine"]
        if o == "PASS_MACHINE":
            n_pass += 1
        elif o == "FAIL":
            n_fail += 1
        else:
            n_part += 1
    print("S02 product", n_pass, n_fail, n_part, "total", n_pass + n_fail + n_part)

    con = sqlite3.connect(f"file:{FIX_DB.as_posix()}?mode=ro", uri=True)
    print("balli", con.execute("SELECT COUNT(*) FROM morph WHERE form='balli'").fetchone())
    con.close()

    # ricerca con role_spec S02 (ADV su square)
    loaded = load_family("S02_ADV_VFUT_ADJ_N")
    fam = loaded["family"]
    q = query_role_candidates(
        "square",
        mode="autonomous",
        max_keep=5,
        role_spec=fam["linguistic_roles"]["square"],
        lock=fam["locks"]["square"],
    )
    print(
        "search_s02_square",
        q.get("role"),
        "n",
        len(q.get("candidates") or []),
        "sample",
        [c.get("form") for c in (q.get("candidates") or [])[:5]],
    )


if __name__ == "__main__":
    main()
