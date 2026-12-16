"""Controllo astratto N=4: chiusure lunghezze variabili (non nel motore produttivo)."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.analyze_k03 import analyze_config, editorial_gate  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import FALSE, TRUE  # noqa: E402


def abstract_closed(forms: list[str]) -> str:
    """Regola1: len3 con V + 2 modificatori. Regola2: len4 tutti e V ultimo."""
    if len(forms) == 3:
        if "V" in forms and forms.count("V") == 1:
            mods = [x for x in forms if x != "V"]
            if len(mods) == 2 and set(mods) <= {"A", "B", "C"}:
                return TRUE
        return FALSE
    if len(forms) == 4:
        if set(forms) == {"V", "A", "B", "C"} and forms[-1] == "V":
            return TRUE
        return FALSE
    return FALSE


def frontier_check(occs, closed_fn, min_len=3) -> dict:
    ids = [o["occ_id"] for o in occs]
    form_of = {o["occ_id"]: o["form"] for o in occs}
    n = len(ids)
    first_closures = []
    for perm in itertools.permutations(ids):
        forms = [form_of[i] for i in perm]
        for k in range(1, n + 1):
            if closed_fn(forms[:k]) == TRUE and k >= min_len:
                first_closures.append({"ids": list(perm[:k]), "forms": forms[:k], "k": k})
                break
    # prefix-free on physical ids
    id_tuples = [tuple(x["ids"]) for x in first_closures]
    prefix_free = True
    for a, b in itertools.combinations(id_tuples, 2):
        if len(a) < len(b) and b[: len(a)] == a:
            prefix_free = False
        if len(b) < len(a) and a[: len(b)] == b:
            prefix_free = False
    # coverage: each first closure of len k covers (n-k)! complete paths
    from collections import Counter
    by_k = Counter(x["k"] for x in first_closures)
    # unique first closures by id tuple
    uniq = {}
    for x in first_closures:
        uniq[tuple(x["ids"])] = x["k"]
    coverage = sum(math_factorial(n - k) for k in uniq.values())
    return {
        "n_paths": len(first_closures),
        "by_k_paths": dict(by_k),
        "unique_first": len(uniq),
        "prefix_free": prefix_free,
        "coverage_sum": coverage,
        "n_factorial": math_factorial(n),
        "coverage_eq_nfact": coverage == math_factorial(n),
    }


def math_factorial(n: int) -> int:
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def main() -> int:
    occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(["V", "A", "B", "C"])]
    gated = editorial_gate(abstract_closed, 3)
    e = enumerate_p3(occ, gated, 3)
    # explicit targets: all first-closure surfaces
    targets = []
    for perm in itertools.permutations(["V", "A", "B", "C"]):
        for k in (3, 4):
            seq = list(perm[:k])
            if abstract_closed(seq) == TRUE:
                targets.append(" ".join(seq))
    targets = sorted(set(targets))
    live = analyze_config(occ, abstract_closed, target_surfaces=targets, allow_post_closure=False)
    fr = frontier_check(occ, gated, 3)

    # expected GPT: 24 paths, 18 at 3, 6 at 4, M4_TRUE B=4 EXACT
    ok = (
        e["paths"] == 24
        and e["paths_with_closure"] == 24
        and e["M4_status"] == "M4_TRUE"
        and e["B"] == 4
        and e["B_kind"] == "EXACT"
        and fr["by_k_paths"].get(3) == 18
        and fr["by_k_paths"].get(4) == 6
        and fr["coverage_eq_nfact"]
        and fr["prefix_free"]
        and live["M3_status"] == "M3_TRUE"
        and live["M2_BEFORE_FIRST_CLOSURE"] is True
    )
    report = {
        "kind": "MATH_CONTROL",
        "claim": "MATH_CONTROL_PASS" if ok else "MATH_CONTROL_FAIL",
        "enum": {k: e[k] for k in ("paths", "paths_with_closure", "M4_status", "B", "B_kind", "EXISTS_CLOSE")},
        "by_k_paths": fr["by_k_paths"],
        "frontier": fr,
        "M2_BEFORE": live.get("M2_BEFORE_FIRST_CLOSURE"),
        "M3": live.get("M3_status"),
        "M4": live.get("M4_status"),
        "M5": live.get("M5_status"),
        "M5_note": "non automatica; con chiusura a 3 resta 1 token",
        "targets_n": len(targets),
        "ok": ok,
    }
    (ROOT / "results" / "ABSTRACT_N4_019.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"ok": ok, "M4": e["M4_status"], "B": e["B"], "by_k": fr["by_k_paths"], "M5": live.get("M5_status")}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
