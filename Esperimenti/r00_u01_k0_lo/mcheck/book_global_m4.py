"""Verificatore BOOK_M4 globale su inventario fisico (P3).

Separato da BLOCK_M4 / PAGE_LOCAL / diversita pagine.
Cerca un percorso legalmente selezionabile senza prima chiusura entro H.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.lex_roles_027 import classify_inventory, is_adv, is_imp  # noqa: E402
from mcheck.theorem_imp_adv_027 import apply_to_counts  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"
BUNDLES = ROOT / "book_studio" / "bundles"


def load_bundle(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def inventory_from_bundle(bundle: dict) -> list[dict]:
    rows = []
    for p in bundle.get("pages") or []:
        for o in p.get("occurrences") or []:
            rows.append({
                "page_id": o.get("page_id") or p.get("page_id"),
                "occ_id": o["occ_id"],
                "form": o["form"],
            })
    return rows


def metrics(inv: list[dict]) -> dict:
    forms = [r["form"] for r in inv]
    c = Counter(forms)
    pages = {r["page_id"] for r in inv}
    page_ms = defaultdict(list)
    for r in inv:
        page_ms[r["page_id"]].append(r["form"])
    distinct_pages = len({tuple(sorted(v)) for v in page_ms.values()})
    excess = sum(max(0, n - 1) for n in c.values())
    cls = classify_inventory(forms)
    return {
        "n_pages": len(pages),
        "n_occ": len(forms),
        "distinct_forms": cls["distinct_n"],
        "form_counts": dict(c.most_common()),
        "copies_excess_first": excess,
        "excess_ratio": round(excess / max(len(forms), 1), 4),
        "density_mean": round(len(forms) / max(len(pages), 1), 3),
        "PAGE_LOCAL_PROPERTY": {
            "distinct_page_multisets": distinct_pages,
            "all_pages_distinct": distinct_pages == len(pages),
        },
        "roles": cls,
    }


def reproduce_gpt_cex(inv: list[dict]) -> list[dict]:
    """Controesempi GPT: due IMP ascolta; sette ADV distinti."""
    by_form: dict[str, list[dict]] = defaultdict(list)
    for r in inv:
        by_form[r["form"]].append(r)
    out = []
    a = by_form.get("ascolta") or []
    if len(a) >= 2:
        path = [a[0], a[1]]
        out.append({
            "id": "gpt_ascolta_ascolta",
            "forms": [x["form"] for x in path],
            "occs": [{"page_id": x["page_id"], "occ_id": x["occ_id"], "form": x["form"]} for x in path],
        })
    adv_order = ["ancora", "dentro", "forse", "lento", "oggi", "sempre", "ora"]
    path7 = []
    for f in adv_order:
        cands = by_form.get(f) or []
        if not cands:
            path7 = []
            break
        path7.append(cands[0])
    if len(path7) == 7:
        out.append({
            "id": "gpt_seven_adv",
            "forms": [x["form"] for x in path7],
            "occs": [{"page_id": x["page_id"], "occ_id": x["occ_id"], "form": x["form"]} for x in path7],
        })
    return out


def eval_path(forms: list[str], gated, min_len: int = 3) -> dict:
    statuses = []
    first = None
    for k in range(1, len(forms) + 1):
        seq = forms[:k]
        st = gated(seq) if k >= min_len else "SHORT"
        if k >= min_len:
            st = gated(seq)
            statuses.append({"k": k, "seq": seq, "closed": st == TRUE, "status": st})
            if st == TRUE and first is None:
                first = k
        else:
            statuses.append({"k": k, "seq": seq, "closed": False, "status": "SHORT"})
    return {"first_closure": first, "prefix_status": statuses, "closed_within_path": first is not None}


def find_cex_bfs(counts: Counter, gated, min_len: int, H: int, max_states: int = 200000) -> dict:
    """Cerca prefisso senza chiusura entro H, consumando molteplicita."""
    alphabet = sorted(counts.keys())
    start = tuple(counts[a] for a in alphabet)
    # stato: (seq_tuple, rem_tuple)
    from collections import deque

    q = deque([((), start)])
    seen = {((), start)}
    states = 0
    while q:
        seq, rem = q.popleft()
        states += 1
        if states > max_states:
            return {"status": "RESOURCE_LIMIT", "states": states, "cex": None}
        if len(seq) >= min_len and gated(list(seq)) == TRUE:
            continue
        if len(seq) >= H:
            return {
                "status": "BOOK_M4_FALSE",
                "states": states,
                "cex": {"forms": list(seq), "reason": "no_closure_within_H"},
            }
        progressed = False
        for i, a in enumerate(alphabet):
            if rem[i] <= 0:
                continue
            progressed = True
            nrem = list(rem)
            nrem[i] -= 1
            nseq = seq + (a,)
            key = (nseq, tuple(nrem))
            # collasso leggero: se gia chiuso non serve; se stessa seq+rem skip
            if key in seen:
                continue
            # potatura: preferisci estensioni che restano non chiuse
            if len(nseq) >= min_len and gated(list(nseq)) == TRUE:
                continue
            seen.add(key)
            q.append((nseq, tuple(nrem)))
        if not progressed:
            closed_now = len(seq) >= min_len and gated(list(seq)) == TRUE
            if not closed_now:
                return {
                    "status": "BOOK_M4_FALSE",
                    "states": states,
                    "cex": {
                        "forms": list(seq),
                        "reason": "exhausted_without_closure",
                    },
                }
    return {"status": "BOOK_M4_TRUE_WITHIN_SEARCH", "states": states, "cex": None}


def attach_occs(forms: list[str], inv: list[dict]) -> list[dict]:
    pools: dict[str, list[dict]] = defaultdict(list)
    for r in inv:
        pools[r["form"]].append(r)
    used = set()
    out = []
    for f in forms:
        hit = next((x for x in pools[f] if x["occ_id"] not in used), None)
        if hit is None:
            out.append({"page_id": None, "occ_id": None, "form": f, "missing": True})
        else:
            used.add(hit["occ_id"])
            out.append({"page_id": hit["page_id"], "occ_id": hit["occ_id"], "form": f})
    return out


def verify_book(bundle: dict, H: int | None = None) -> dict:
    eng = bundle.get("engine") or {}
    min_len = int(eng.get("min_len") or 3)
    H = int(H if H is not None else eng.get("horizon") or 7)
    # se linguaggio ammette len7, horizon 6 e' incompatibile col contratto sperimentale
    horizon_note = None
    if H < 7:
        horizon_note = f"bundle_horizon={H}; analysis_also_at_H7"
    inv = inventory_from_bundle(bundle)
    met = metrics(inv)
    gated = editorial_gate(closed_expand, min_len)
    gpt = reproduce_gpt_cex(inv)
    gpt_eval = []
    for cex in gpt:
        ev = eval_path(cex["forms"], gated, min_len)
        gpt_eval.append({**cex, **ev, "fails_recovery": not ev["closed_within_path"]})

    th = apply_to_counts(met["roles"]["count_IMP"], met["roles"]["count_ADV"], max_len=7)
    counts = Counter(r["form"] for r in inv)

    # falsificatori rapidi
    fast_cex = None
    if th["violates_IMP"]:
        imps = [r for r in inv if is_imp(r["form"])][:2]
        if len(imps) == 2:
            forms = [imps[0]["form"], imps[1]["form"]]
            fast_cex = {
                "id": "theorem_two_IMP",
                "forms": forms,
                "occs": imps,
                **eval_path(forms, gated, min_len),
            }
    if fast_cex is None and th["violates_ADV"]:
        advs = []
        seen_f = set()
        for r in inv:
            if is_adv(r["form"]) and r["form"] not in seen_f:
                advs.append(r)
                seen_f.add(r["form"])
            if len(advs) >= 7:
                break
        if len(advs) >= 7:
            forms = [x["form"] for x in advs[:7]]
            fast_cex = {
                "id": "theorem_seven_ADV",
                "forms": forms,
                "occs": advs[:7],
                **eval_path(forms, gated, min_len),
            }

    bfs = find_cex_bfs(counts, gated, min_len, H=7, max_states=150000)
    if bfs.get("cex"):
        bfs["cex"]["occs"] = attach_occs(bfs["cex"]["forms"], inv)

    gpt_fail = any(x["fails_recovery"] for x in gpt_eval)
    book_m4 = "BOOK_M4_FALSE" if (gpt_fail or fast_cex or bfs["status"] == "BOOK_M4_FALSE") else bfs["status"]

    blocks = bundle.get("blocks_sat") or []
    return {
        "book_id": bundle.get("id"),
        "profile": bundle.get("profile"),
        "min_len": min_len,
        "horizon_bundle": int(eng.get("horizon") or H),
        "horizon_analysis": 7,
        "horizon_note": horizon_note,
        "metrics": met,
        "theorem_imp_adv": th,
        "BLOCK_M4": {
            "declared_blocks_n": len(blocks),
            "note": "appartenenza a blocchi SAT non certifica M4 globale",
        },
        "PAGE_LOCAL_PROPERTY": met["PAGE_LOCAL_PROPERTY"],
        "BOOK_M4_WITHIN_H": book_m4,
        "BOOK_M4_GLOBAL": book_m4 if book_m4 == "BOOK_M4_FALSE" else "UNKNOWN_WITHOUT_FULL_PROOF",
        "P3_BLOCK_SAT_PASS": (bundle.get("verification") or {}).get("P3_BLOCK_SAT_PASS"),
        "P3_BOOK_M4_TRUE": False if book_m4 == "BOOK_M4_FALSE" else None,
        "gpt_counterexamples": gpt_eval,
        "theorem_counterexample": fast_cex,
        "bfs_search": {"status": bfs["status"], "states": bfs.get("states"), "cex": bfs.get("cex")},
        "COVERAGE": "L_SOUND_SUBSET_MODEL_025",
        "EDITORIAL_STATUS": "NOT_APPROVED",
        "composition_error": (
            "Unione di multinsiemi SAT non preserva M4 sul libro intero. "
            "P3_BLOCK_SAT_PASS non implica P3_BOOK_M4_TRUE."
        ),
    }


def main() -> int:
    OUT.mkdir(exist_ok=True)
    reports = {}
    for name in ("feasible_026_book100.json", "feasible_026_book200.json"):
        p = BUNDLES / name
        if not p.exists():
            continue
        reports[name] = verify_book(load_bundle(p))
    path = OUT / "BOOK_GLOBAL_M4_027.json"
    path.write_text(json.dumps(reports, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    summary = {
        k: {
            "BOOK_M4_GLOBAL": v["BOOK_M4_GLOBAL"],
            "P3_BOOK_M4_TRUE": v["P3_BOOK_M4_TRUE"],
            "distinct_forms": v["metrics"]["distinct_forms"],
            "excess": v["metrics"]["copies_excess_first"],
            "gpt_fails": [c["id"] for c in v["gpt_counterexamples"] if c["fails_recovery"]],
        }
        for k, v in reports.items()
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
