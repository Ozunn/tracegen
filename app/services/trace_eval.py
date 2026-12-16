"""Valutazione traccia: motore per-bundle, replay legale, recover entro H.

P3C non usa mai permutazioni sull'inventario (bloccano la GUI).
"""
from __future__ import annotations

import itertools
from collections import Counter

from app.services.engine_registry import resolve
from app.services import symbolic_eval as SE

NOT_EVALUATED = "NOT_EVALUATED"
CLOSED = "CLOSED"
OPEN = "OPEN"
DEAD = "DEAD"
UNKNOWN = "UNKNOWN"
OUT = "OUT_OF_CATALOG"
TRUE = "TRUE"


def page_index(bundle: dict, page_id: str) -> int:
    for i, p in enumerate(bundle.get("pages") or []):
        if p.get("page_id") == page_id:
            return i
    return -1


def all_occs(bundle: dict) -> list[dict]:
    out = []
    for p in bundle.get("pages") or []:
        for o in p.get("occurrences") or []:
            oo = dict(o)
            oo.setdefault("page_id", p["page_id"])
            out.append(oo)
    return out


def is_p3c(bundle: dict) -> bool:
    tags = set(bundle.get("tags") or [])
    profile = bundle.get("profile") or ""
    eng = (bundle.get("engine") or {}).get("engine_id")
    bid = bundle.get("id") or ""
    return (
        eng == "p3c_catalog"
        or "p3c" in tags
        or profile.startswith("P3C")
        or bid.startswith("p3c_")
    )


def is_p3_universal_style(bundle: dict) -> bool:
    """Vecchio P3/P3_STUDY: inventario libero. Non include P3C."""
    if is_p3c(bundle):
        return False
    profile = bundle.get("profile") or ""
    return profile == "P3" or profile.startswith("P3_STUDY") or profile.startswith("P3")


def legal_next(bundle: dict, used: set[str], seq: list[dict], direction: int) -> list[dict]:
    unused = [o for o in all_occs(bundle) if o["occ_id"] not in used]
    profile = bundle.get("profile") or ""
    if SE.is_symbolic(bundle):
        return SE.legal_next_symbolic(bundle, used, seq)
    # P3C e P3: qualsiasi occorrenza inutilizzata e cliccabile (scelta libera / compatibile).
    if is_p3c(bundle) or is_p3_universal_style(bundle):
        return unused
    if "P1" in profile:
        if not seq:
            return unused
        n = len(bundle["pages"])
        cur = page_index(bundle, seq[-1]["page_id"])
        nxt = (cur + direction + n) % n
        pid = bundle["pages"][nxt]["page_id"]
        return [o for o in unused if o["page_id"] == pid]
    return unused


def engine_status(bundle: dict, forms: list[str]) -> str:
    if not forms:
        return NOT_EVALUATED
    r = resolve(bundle)
    if r["status"] != "READY" or r["closed_fn"] is None:
        return NOT_EVALUATED
    return r["closed_fn"](forms)


def _unused_forms(bundle: dict, used: set[str]) -> set[str]:
    return {o["form"] for o in all_occs(bundle) if o["occ_id"] not in used}


def can_recover_p3c(bundle: dict, used: set[str], seq: list[dict]) -> dict:
    """Recupero P3C: O(inventario) tramite continuazioni del catalogo, zero permutazioni."""
    r = resolve(bundle)
    if r["status"] != "READY" or not r.get("interpret"):
        return {"recoverable_within_H": False, "domain": "NOT_EVALUATED", "hmax": None}
    forms = [x["form"] for x in seq]
    info = r["interpret"](forms)
    state = info.get("state")
    if state == "CLOSED_CATALOG":
        return {"recoverable_within_H": True, "domain": "CLOSED_NOW", "hmax": None, "state": state}
    if state == "OPEN_COMPATIBLE":
        cont = set(info.get("continuations") or [])
        avail = _unused_forms(bundle, used)
        hit = sorted(cont.intersection(avail))
        return {
            "recoverable_within_H": bool(hit),
            "domain": "P3C_CATALOG_CONTINUATION",
            "hmax": None,
            "state": state,
            "continuations_on_pages": hit[:20],
        }
    return {
        "recoverable_within_H": False,
        "domain": "P3C_OUT_OR_UNKNOWN",
        "hmax": None,
        "state": state,
    }


def can_recover(bundle: dict, used: set[str], seq: list[dict], direction: int, hmax: int | None = None) -> dict:
    """Recuperabilita entro H (non prova globale)."""
    if is_p3c(bundle):
        return can_recover_p3c(bundle, used, seq)

    r = resolve(bundle)
    if r["status"] != "READY":
        return {"recoverable_within_H": False, "domain": "NOT_EVALUATED", "hmax": None}
    hmax = hmax if hmax is not None else int((r["meta"] or {}).get("horizon") or 4)
    forms = [x["form"] for x in seq]
    if engine_status(bundle, forms) == TRUE:
        return {"recoverable_within_H": True, "domain": "CLOSED_NOW", "hmax": hmax}

    depth_left = hmax - len(forms)
    if depth_left <= 0:
        return {"recoverable_within_H": False, "domain": "H_EXHAUSTED", "hmax": hmax}

    # Vecchio P3: solo se inventario piccolo; altrimenti niente esplosione combinatoria.
    if is_p3_universal_style(bundle):
        rem = [o for o in all_occs(bundle) if o["occ_id"] not in used]
        inv = Counter(o["form"] for o in rem)
        pool: list[str] = []
        for f, n in inv.items():
            pool.extend([f] * min(n, 2))
        if len(pool) > 24 or depth_left > 3:
            return {
                "recoverable_within_H": False,
                "domain": "P3_SEARCH_SKIPPED_TOO_LARGE",
                "hmax": hmax,
                "note": "inventario troppo grande per enumerazione sicura in GUI",
            }
        seen = set()
        for rlen in range(1, depth_left + 1):
            if rlen > len(pool):
                break
            for comb in itertools.permutations(pool, rlen):
                if comb in seen:
                    continue
                seen.add(comb)
                if len(seen) > 5000:
                    return {
                        "recoverable_within_H": False,
                        "domain": "P3_SEARCH_BUDGET",
                        "hmax": hmax,
                    }
                if engine_status(bundle, forms + list(comb)) == TRUE:
                    return {
                        "recoverable_within_H": True,
                        "domain": "P3_MULTISET_WITHIN_H",
                        "hmax": hmax,
                    }
        return {"recoverable_within_H": False, "domain": "P3_MULTISET_WITHIN_H", "hmax": hmax}

    stack = [(set(used), list(seq))]
    seen_p: set[tuple] = set()
    steps = 0
    while stack:
        u, s = stack.pop()
        steps += 1
        if steps > 8000:
            return {"recoverable_within_H": False, "domain": "SEARCH_BUDGET", "hmax": hmax}
        key = tuple(x["occ_id"] for x in s)
        if key in seen_p:
            continue
        seen_p.add(key)
        if engine_status(bundle, [x["form"] for x in s]) == TRUE:
            return {"recoverable_within_H": True, "domain": "LEGAL_MOVES_WITHIN_H", "hmax": hmax}
        if len(s) >= hmax:
            continue
        for o in legal_next(bundle, u, s, direction):
            nu = set(u)
            nu.add(o["occ_id"])
            stack.append((nu, s + [o]))
    return {"recoverable_within_H": False, "domain": "LEGAL_MOVES_WITHIN_H", "hmax": hmax}


def evaluate_p3c(bundle: dict, used: set[str], seq: list[dict]) -> dict:
    forms = [x["form"] for x in seq]
    r = resolve(bundle)
    meta = r.get("meta")
    if not forms:
        return {
            "status": NOT_EVALUATED,
            "first_close": False,
            "interpretation": None,
            "engine": None,
            "engine_id": r.get("engine_id"),
            "meta": meta,
        }
    if r["status"] != "READY" or not r.get("interpret"):
        return {
            "status": UNKNOWN,
            "first_close": False,
            "interpretation": None,
            "engine": r.get("status"),
            "engine_id": r.get("engine_id"),
            "meta": meta,
            "note": r.get("note") or "motore/catalogo non pronto",
        }
    info = r["interpret"](forms)
    state = info.get("state")
    if state == "CLOSED_CATALOG":
        return {
            "status": CLOSED,
            "first_close": True,
            "interpretation": info,
            "engine": TRUE,
            "engine_id": r["engine_id"],
            "meta": meta,
            "recoverable": True,
            "recover_info": {"recoverable_within_H": True, "domain": "CLOSED_NOW", "state": state},
        }
    if state == "OPEN_COMPATIBLE":
        rec = can_recover_p3c(bundle, used, seq)
        return {
            "status": OPEN if rec.get("recoverable_within_H") else DEAD,
            "first_close": False,
            "interpretation": info,
            "engine": state,
            "engine_id": r["engine_id"],
            "meta": meta,
            "recoverable": bool(rec.get("recoverable_within_H")),
            "recover_info": rec,
        }
    if state == "OUT_OF_CATALOG":
        return {
            "status": OUT,
            "first_close": False,
            "interpretation": info,
            "engine": state,
            "engine_id": r["engine_id"],
            "meta": meta,
            "recoverable": False,
            "recover_info": {"recoverable_within_H": False, "domain": OUT, "state": state},
        }
    return {
        "status": UNKNOWN,
        "first_close": False,
        "interpretation": info,
        "engine": state,
        "engine_id": r["engine_id"],
        "meta": meta,
        "recoverable": False,
        "recover_info": {"recoverable_within_H": False, "domain": state},
    }


def evaluate(bundle: dict, used: set[str], seq: list[dict], direction: int = 1) -> dict:
    if SE.is_symbolic(bundle):
        return SE.evaluate_symbolic(bundle, used, seq)
    if is_p3c(bundle):
        return evaluate_p3c(bundle, used, seq)

    forms = [x["form"] for x in seq]
    r = resolve(bundle)
    meta = r.get("meta")
    if not forms:
        return {
            "status": NOT_EVALUATED,
            "first_close": False,
            "interpretation": None,
            "engine": None,
            "engine_id": r.get("engine_id"),
            "meta": meta,
        }
    if r["status"] != "READY":
        return {
            "status": NOT_EVALUATED,
            "first_close": False,
            "interpretation": None,
            "engine": NOT_EVALUATED,
            "engine_id": r.get("engine_id"),
            "meta": meta,
        }
    eng = engine_status(bundle, forms)
    inter = None
    if eng == TRUE and r.get("interpret"):
        inter = r["interpret"](forms)
    if eng == TRUE:
        return {
            "status": CLOSED,
            "first_close": True,
            "interpretation": inter,
            "engine": eng,
            "engine_id": r["engine_id"],
            "meta": meta,
            "recoverable": True,
            "recover_info": {"recoverable_within_H": True, "domain": "CLOSED_NOW"},
        }
    nxt = legal_next(bundle, used, seq, direction)
    if not nxt:
        return {
            "status": DEAD,
            "first_close": False,
            "interpretation": None,
            "engine": eng,
            "engine_id": r["engine_id"],
            "meta": meta,
            "recoverable": False,
            "recover_info": {"recoverable_within_H": False, "domain": "NO_LEGAL_MOVES"},
        }
    info = can_recover(bundle, used, seq, direction)
    if info["recoverable_within_H"]:
        return {
            "status": OPEN,
            "first_close": False,
            "interpretation": None,
            "engine": eng,
            "engine_id": r["engine_id"],
            "meta": meta,
            "recoverable": True,
            "recover_info": info,
        }
    return {
        "status": UNKNOWN,
        "first_close": False,
        "interpretation": None,
        "engine": eng,
        "engine_id": r["engine_id"],
        "meta": meta,
        "recoverable": False,
        "recover_info": info,
    }


def validate_move(bundle: dict, used: set[str], seq: list[dict], occ: dict, direction: int) -> bool:
    if occ["occ_id"] in used:
        return False
    return any(o["occ_id"] == occ["occ_id"] for o in legal_next(bundle, used, seq, direction))


def validate_replay(bundle: dict, steps: list[dict], direction: int = 1) -> dict:
    """Replay legale passo-passo; rifiuta scorciatoie."""
    by_id = {o["occ_id"]: o for o in all_occs(bundle)}
    used: set[str] = set()
    seq: list[dict] = []
    for i, step in enumerate(steps):
        oid = step.get("occ_id")
        if oid not in by_id:
            return {"ok": False, "at": i, "reason": "unknown_occ_id", "seq": seq}
        real = by_id[oid]
        if step.get("form") and step["form"] != real["form"]:
            return {"ok": False, "at": i, "reason": "form_mismatch", "seq": seq}
        if step.get("page_id") and step["page_id"] != real["page_id"]:
            return {"ok": False, "at": i, "reason": "page_mismatch", "seq": seq}
        if not validate_move(bundle, used, seq, real, direction):
            return {"ok": False, "at": i, "reason": "illegal_transition", "seq": seq}
        used.add(oid)
        seq.append(real)
    return {"ok": True, "seq": seq, "used": used}
