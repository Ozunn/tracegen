"""Analisi P3 K0.6: M2 prima/dopo chiusura; M3 su stati sicuramente pre-chiusura."""
from __future__ import annotations

import itertools
from collections import Counter, deque
from collections.abc import Callable

from mcheck.independent_enum_v2 import enumerate_p3
from mcheck.m5_metrics import m5_post_closure
from mcheck.three_valued import FALSE, TRUE, UNKNOWN
from mcheck.verifier_v3 import analyze_p3 as analyze_p3_core


def m0_config(occurrences: list[dict], pages: list[dict] | None = None) -> dict:
    ids = [o.get("occ_id") for o in occurrences]
    forms = [o.get("form") for o in occurrences]
    ok, reasons = True, []
    if not ids or any(not i for i in ids):
        ok, reasons = False, reasons + ["missing_occ_id"]
    if len(ids) != len(set(ids)):
        ok, reasons = False, reasons + ["duplicate_occ_id"]
    if any(not isinstance(f, str) or not f for f in forms):
        ok, reasons = False, reasons + ["bad_form"]
    if pages is not None:
        page_ids = [p.get("page_id") for p in pages]
        if any(not x for x in page_ids):
            ok, reasons = False, reasons + ["missing_page_id"]
        if len(page_ids) != len(set(page_ids)):
            ok, reasons = False, reasons + ["duplicate_page_id"]
        seen = {}
        for p in pages:
            for o in p.get("occurrences") or []:
                oid = o.get("occ_id")
                if oid in seen:
                    ok, reasons = False, reasons + ["occ_repeated_across_pages"]
                seen[oid] = o.get("form")
        if set(ids) != set(seen):
            ok, reasons = False, reasons + ["page_occ_mismatch"]
        by_id = {o["occ_id"]: o.get("form") for o in occurrences if o.get("occ_id")}
        for oid, form in seen.items():
            if oid in by_id and by_id[oid] != form:
                ok, reasons = False, reasons + [f"form_mismatch:{oid}"]
    return {"M0": ok, "reasons": reasons}


def editorial_gate(closed_fn: Callable, min_len: int = 3) -> Callable:
    """Sotto min_len nessuna chiusura editoriale (TRUE o UNKNOWN)."""

    def gated(forms: list[str]) -> str:
        if len(forms) < min_len:
            return FALSE
        return closed_fn(forms)

    return gated


def _assignments(target: list[str], occurrences: list[dict]) -> list[list[str]]:
    by_form: dict[str, list[str]] = {}
    for o in occurrences:
        by_form.setdefault(o["form"], []).append(o["occ_id"])
    need = Counter(target)
    have = Counter(o["form"] for o in occurrences)
    for f, n in need.items():
        if have[f] < n:
            return []

    def rec(i: int, used: set[str], acc: list[str], out: list):
        if i == len(target):
            out.append(list(acc))
            return
        form = target[i]
        for oid in by_form.get(form, []):
            if oid in used:
                continue
            acc.append(oid)
            used.add(oid)
            rec(i + 1, used, acc, out)
            used.remove(oid)
            acc.pop()

    out: list[list[str]] = []
    rec(0, set(), [], out)
    return out


def _prefix_closure_status(parts: list[str], closed_fn: Callable, min_len: int) -> dict:
    """Analizza prefissi propri rispetto alla prima chiusura."""
    saw_true = False
    saw_unk = False
    first_true_at = None
    for k in range(1, len(parts)):
        st = closed_fn(parts[:k])
        if st == TRUE and k >= min_len:
            saw_true = True
            if first_true_at is None:
                first_true_at = k
        elif st == UNKNOWN and k >= min_len:
            saw_unk = True
    return {
        "proper_true": saw_true,
        "proper_unknown": saw_unk,
        "first_true_at": first_true_at,
    }


def m2_targets(
    occurrences: list[dict],
    closed_fn: Callable,
    target_surfaces: list[str] | None = None,
    min_len: int = 3,
    allow_post_closure: bool = False,
) -> dict:
    """M2 con obiettivi espliciti; distingue before/after prima chiusura."""
    if target_surfaces is None:
        return {
            "M2": False,
            "M2_status": "M2_FALSE",
            "M2_BEFORE_FIRST_CLOSURE": False,
            "M2_ALLOW_POST_CLOSURE": False,
            "reason": "explicit_targets_required",
            "targets": [],
            "reached_before": [],
            "reached_post": [],
            "failures": [{"target": None, "reason": "explicit_targets_required"}],
        }
    if len(target_surfaces) == 0:
        return {
            "M2": False,
            "M2_status": "M2_FALSE",
            "M2_BEFORE_FIRST_CLOSURE": False,
            "M2_ALLOW_POST_CLOSURE": False,
            "reason": "empty_targets",
            "targets": [],
            "reached_before": [],
            "reached_post": [],
            "failures": [{"target": None, "reason": "empty_targets"}],
        }

    before_ok, post_ok = [], []
    failures = []
    for t in target_surfaces:
        parts = t.split() if isinstance(t, str) else list(t)
        if len(parts) > len(occurrences):
            failures.append({"target": t, "reason": "longer_than_book"})
            continue
        if not _assignments(parts, occurrences):
            failures.append({"target": t, "reason": "not_physically_realizable"})
            continue
        st = closed_fn(parts)
        if st != TRUE or len(parts) < min_len:
            failures.append({"target": t, "reason": "closure_UNKNOWN" if st == UNKNOWN else "closure_not_TRUE"})
            continue
        pref = _prefix_closure_status(parts, closed_fn, min_len)
        if pref["proper_true"]:
            post_ok.append(t)
            failures.append({"target": t, "reason": "blocked_by_earlier_TRUE_prefix", "first_true_at": pref["first_true_at"]})
        elif pref["proper_unknown"]:
            # non dimostrabile come before; post ancora possibile
            post_ok.append(t)
            failures.append({"target": t, "reason": "uncertain_due_to_UNKNOWN_prefix"})
        else:
            before_ok.append(t)
            post_ok.append(t)

    m2_before = len(before_ok) == len(target_surfaces) and len(target_surfaces) > 0
    m2_post = len(post_ok) == len(target_surfaces) and len(target_surfaces) > 0
    # M2 aggregato: before se non richiesto post; altrimenti before OR (post se allow)
    if allow_post_closure:
        ok = m2_post
    else:
        ok = m2_before
    return {
        "M2": ok,
        "M2_status": "M2_TRUE" if ok else "M2_FALSE",
        "M2_BEFORE_FIRST_CLOSURE": m2_before,
        "M2_ALLOW_POST_CLOSURE": m2_post,
        "targets": list(target_surfaces),
        "reached_before": before_ok,
        "reached_post": post_ok,
        "failures": [f for f in failures if f.get("reason") not in {"blocked_by_earlier_TRUE_prefix", "uncertain_due_to_UNKNOWN_prefix"} or not m2_before],
        "prefix_blocks": [f for f in failures if f.get("reason") in {"blocked_by_earlier_TRUE_prefix", "uncertain_due_to_UNKNOWN_prefix"}],
    }


def _future_closure(seq_ids: list[str], left: list[str], form_of: dict, closed_fn: Callable, min_len: int) -> str:
    q = deque([(list(seq_ids), list(left))])
    seen = set()
    saw_unk = False
    while q:
        s, rem = q.popleft()
        key = (tuple(s), frozenset(rem))
        if key in seen:
            continue
        seen.add(key)
        forms = [form_of[i] for i in s]
        st = closed_fn(forms) if forms else FALSE
        if st == TRUE and len(forms) >= min_len:
            return TRUE
        if st == UNKNOWN and len(forms) >= min_len:
            saw_unk = True
        for oid in rem:
            q.append((s + [oid], [x for x in rem if x != oid]))
    return UNKNOWN if saw_unk else FALSE


def _pre_closure_class(seq: list[str], form_of: dict, closed_fn: Callable, min_len: int) -> str:
    """sure | potential | post — rispetto alla prima chiusura."""
    forms = [form_of[i] for i in seq]
    if forms and closed_fn(forms) == TRUE and len(forms) >= min_len:
        return "post"
    saw_unk = False
    for k in range(1, len(seq)):
        pf = [form_of[i] for i in seq[:k]]
        st = closed_fn(pf)
        if st == TRUE and k >= min_len:
            return "post"
        if st == UNKNOWN and k >= min_len:
            saw_unk = True
    return "potential" if saw_unk else "sure"


def m3_recoverability(occurrences: list[dict], closed_fn: Callable, min_len: int = 3) -> dict:
    """M3 solo su stati sicuramente raggiungibili prima della prima chiusura."""
    ids = [o["occ_id"] for o in occurrences]
    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    fail, unknown = False, False
    dead, potential = [], []
    for r in range(0, len(ids) + 1):
        for seq_t in itertools.permutations(ids, r):
            seq = list(seq_t)
            klass = _pre_closure_class(seq, form_of, closed_fn, min_len)
            if klass == "post":
                continue
            left = [i for i in ids if i not in seq]
            fut = _future_closure(seq, left, form_of, closed_fn, min_len)
            if klass == "potential":
                # non dimostrare DEAD: chiusura precedente UNKNOWN
                potential.append([form_of[i] for i in seq])
                if fut == UNKNOWN:
                    unknown = True
                continue
            # sure pre-closure
            if fut == TRUE:
                continue
            if fut == UNKNOWN:
                unknown = True
            else:
                fail = True
                dead.append([form_of[i] for i in seq])

    if fail:
        return {"M3": False, "M3_status": "M3_FALSE", "dead_prefixes": dead[:20], "potential_prefixes": potential[:20]}
    if unknown:
        return {"M3": False, "M3_status": "M3_UNKNOWN", "dead_prefixes": [], "potential_prefixes": potential[:20]}
    return {"M3": True, "M3_status": "M3_TRUE", "dead_prefixes": [], "potential_prefixes": []}


def analyze_config(
    occurrences: list[dict],
    closed_fn: Callable[[list[str]], str],
    pages: list[dict] | None = None,
    min_len: int = 3,
    max_states: int = 200000,
    target_surfaces: list[str] | None = None,
    allow_post_closure: bool = False,
) -> dict:
    m0 = m0_config(occurrences, pages)
    if not m0["M0"]:
        return {
            "M0": False,
            "M0_detail": m0,
            "M1": "NOT_EVALUATED",
            "M2": False,
            "M2_status": "M2_FALSE",
            "M3": False,
            "M3_status": "M3_FALSE",
            "M4": False,
            "M4_status": "M4_FALSE",
            "EXISTS_CLOSE": FALSE,
            "ALL_PATHS_CLOSE": FALSE,
            "B": None,
            "B_kind": "UNKNOWN",
            "verification_status": "FAIL",
        }

    gated = editorial_gate(closed_fn, min_len)
    v = analyze_p3_core(occurrences, gated, max_states=max_states)
    e = enumerate_p3(occurrences, gated, min_len=min_len)

    if v.get("verification_status") == "TIMEOUT":
        v["verification_status"] = "RESOURCE_LIMIT"
        if v.get("M4_status") == "TIMEOUT":
            v["M4_status"] = "RESOURCE_LIMIT"

    if e["M4_status"] == "M4_FALSE" and v.get("M4_status") != "M4_FALSE":
        v["M4_status"] = "M4_FALSE"
        v["M4"] = False
        v["ALL_PATHS_CLOSE"] = FALSE

    exists_declared = e.get("EXISTS_CLOSE")
    B = e.get("B") if v.get("M4_status") == "M4_TRUE" else None
    if v.get("M4_status") == "M4_TRUE":
        vb = v.get("B")
        if vb is not None:
            B = vb if B is None else max(float(B), float(vb))
    b_kind = e.get("B_kind", "UNKNOWN")
    if v.get("M4_status") != "M4_TRUE":
        B, b_kind = None, "UNKNOWN"

    m2 = m2_targets(occurrences, gated, target_surfaces, min_len=min_len, allow_post_closure=allow_post_closure)
    m3 = m3_recoverability(occurrences, gated, min_len=min_len)
    m5 = m5_post_closure(occurrences, gated, min_len=min_len)

    return {
        **v,
        "M0": True,
        "M0_detail": m0,
        "M1": "SEE_SOURCE_RECORD",
        "M2": m2["M2"],
        "M2_status": m2["M2_status"],
        "M2_BEFORE_FIRST_CLOSURE": m2["M2_BEFORE_FIRST_CLOSURE"],
        "M2_ALLOW_POST_CLOSURE": m2["M2_ALLOW_POST_CLOSURE"],
        "M2_detail": m2,
        "M3": m3["M3"],
        "M3_status": m3["M3_status"],
        "M3_detail": m3,
        "M5": m5["M5_EXISTS_FURTHER_CLOSURE"],
        "M5_status": m5["M5_status"],
        "M5_EXISTS_FURTHER_CLOSURE": m5["M5_EXISTS_FURTHER_CLOSURE"],
        "M5_ALL_CONTINUATIONS_RECOVERABLE": m5["M5_ALL_CONTINUATIONS_RECOVERABLE"],
        "M5_INEVITABLE_FURTHER_CLOSURE": m5["M5_INEVITABLE_FURTHER_CLOSURE"],
        "M5_detail": m5,
        "EXISTS_CLOSE": exists_declared,
        "B": B,
        "B_kind": b_kind,
        "enum": e,
        "min_len": min_len,
        "NO_POST_CLOSURE_MOVES": len(occurrences) <= min_len and v.get("M4_status") == "M4_TRUE",
    }
