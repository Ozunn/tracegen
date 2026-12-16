"""ENGINE_PARITY_TEST: motore per-bundle, K0 ×6, replay, UNKNOWN/NOT_EVALUATED."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "results"


def main() -> int:
    from app.adapters import data_access as DA
    from app.services import trace_eval as TE
    from app.services.engine_registry import resolve

    rows = []
    k0 = DA.load_bundle("bundles/k0_s08.json")
    assert k0
    r = resolve(k0)
    rows.append({"id": "k0_engine_id", "ok": r["engine_id"] == "k0_s08_closed_k03", "kind": "ENGINE_PARITY_TEST"})
    forms = ["dentro", "nasce", "quiete"]
    for perm in itertools.permutations(forms):
        st = TE.engine_status(k0, list(perm))
        rows.append({"id": f"k0_perm_{'_'.join(perm)}", "ok": st == "TRUE", "kind": "ENGINE_PARITY_TEST", "engine": st})
    # evaluate CLOSED
    occs = TE.all_occs(k0)
    by = {o["form"]: o for o in occs}
    seq = [by[f] for f in forms]
    used = {o["occ_id"] for o in seq}
    ev = TE.evaluate(k0, used, seq, 1)
    rows.append({"id": "k0_eval_closed", "ok": ev["status"] == "CLOSED" and ev.get("engine_id") == "k0_s08_closed_k03", "kind": "ENGINE_PARITY_TEST"})

    # Expansion N=4 path
    p1 = None
    for c in DA.list_configs():
        if "book_p1_100" in (c.get("id") or ""):
            p1 = DA.load_bundle(c["bundle"])
            break
    rows.append({"id": "p1_loaded", "ok": p1 is not None, "kind": "ENGINE_PARITY_TEST"})
    if p1:
        r1 = resolve(p1)
        rows.append({"id": "p1_engine_019", "ok": r1["engine_id"] == "probe019_closed_imp", "kind": "ENGINE_PARITY_TEST"})
        st4 = TE.engine_status(p1, ["respira", "qui", "ora", "piano"])
        rows.append({"id": "imp_len4", "ok": st4 == "TRUE", "kind": "ENGINE_PARITY_TEST", "engine": st4})
        # all len4 closed_surfaces sample check via engine
        closed = p1.get("closed_surfaces") or []
        ok_all = True
        checked = 0
        for s in closed:
            parts = s.split()
            if len(parts) != 4:
                continue
            if TE.engine_status(p1, parts) != "TRUE":
                ok_all = False
                break
            checked += 1
            if checked >= 40:
                break
        rows.append({"id": "imp_closed_sample40", "ok": ok_all and checked > 0, "kind": "ENGINE_PARITY_TEST", "n": checked})

    # mixed non certified
    mixed = None
    for c in DA.list_configs():
        if "mixed_4" in (c.get("id") or ""):
            mixed = DA.load_bundle(c["bundle"])
            break
    if mixed:
        cex = ["qui", "dentro", "ora", "piano"]
        st = TE.engine_status(mixed, cex)
        rows.append({"id": "mixed_cex_not_true", "ok": st != "TRUE", "kind": "ENGINE_PARITY_TEST", "engine": st})
        evm = TE.evaluate(mixed, set(), [{"occ_id": "x", "form": "qui", "page_id": "p0"}], 1)
        # partial seq may be OPEN/UNKNOWN/DEAD — not CLOSED if engine false
        rows.append({"id": "mixed_engine_id_019", "ok": resolve(mixed)["engine_id"] == "probe019_closed_imp", "kind": "ENGINE_PARITY_TEST"})

    # unknown empty
    ev0 = TE.evaluate(k0, set(), [], 1)
    rows.append({"id": "empty_not_evaluated", "ok": ev0["status"] == "NOT_EVALUATED", "kind": "ENGINE_PARITY_TEST"})

    # bundle without engine → NOT_EVALUATED (no silent fallback)
    fake = {"id": "orphan", "profile": "CUSTOM", "tags": [], "pages": []}
    rows.append({"id": "orphan_not_evaluated", "ok": TE.engine_status(fake, ["a", "b", "c"]) == "NOT_EVALUATED", "kind": "ENGINE_PARITY_TEST"})

    # replay legal K0
    steps = [{"occ_id": by[f]["occ_id"], "form": f, "page_id": by[f]["page_id"]} for f in forms]
    vr = TE.validate_replay(k0, steps, 1)
    rows.append({"id": "replay_k0_ok", "ok": vr.get("ok") is True, "kind": "ENGINE_PARITY_TEST"})
    # illegal: same occ twice
    bad = steps + [steps[0]]
    vr2 = TE.validate_replay(k0, bad, 1)
    rows.append({"id": "replay_reject_reuse", "ok": vr2.get("ok") is False, "kind": "ENGINE_PARITY_TEST"})

    # config switch does not alter navigation contract fields of other bundle
    if p1 and k0:
        rows.append({
            "id": "nav_profile_preserved",
            "ok": k0.get("profile") == "P3" and "P1" in (p1.get("profile") or ""),
            "kind": "ENGINE_PARITY_TEST",
        })

    report = {
        "passed": sum(1 for x in rows if x["ok"]),
        "n": len(rows),
        "rows": rows,
        "kind": "ENGINE_PARITY_TEST",
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "TEST_ENGINE_PARITY_024.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"]}, indent=2))
    for x in rows:
        if not x["ok"]:
            print("FAIL", x)
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
