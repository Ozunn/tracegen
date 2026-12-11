"""Motore Mix — invarianti: no ripetizioni in pagina, no pagine duplicate, no clamp silenzioso."""
from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Any, Callable

from studio.services.mix_diversity import (
    audit_pages,
    distinct_combos,
    interleave_pages,
    necessary_bounds,
)
from studio.services.mix_verify import verify_family_product

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
if str(_LAB) not in sys.path:
    sys.path.insert(0, str(_LAB))

FAMILIES = (
    {
        "id": "S0_SUPERVISOR_V2S_ADJFP",
        "key": "A",
        "path": ["square", "triangle", "rhombus", "circle"],
        "roles": {"square": "VERB", "triangle": "ADV", "rhombus": "ADJ", "circle": "NOUN"},
    },
    {
        "id": "S02_ADV_VFUT_ADJ_N",
        "key": "B",
        "path": ["square", "rhombus", "triangle", "circle"],
        "roles": {"square": "ADV", "rhombus": "VERB", "triangle": "ADJ", "circle": "NOUN"},
    },
)
ROLE_BIAS_KEY = {
    "VERB": "verb_bias",
    "ADV": "adv_bias",
    "ADJ": "adj_bias",
    "NOUN": "noun_bias",
}
DENSITY_MAX = 8
N_PAGES_MAX = 200
CancelFn = Callable[[], bool]


def _mix_int(mix: dict, key: str, default: int) -> int:
    """0 e' valore legale: non usare `or default`."""
    if key not in mix or mix[key] is None:
        return int(default)
    return int(mix[key])


def pool_by_role(tokens: list[dict]) -> dict[str, list[dict]]:
    pools: dict[str, list[dict]] = {"VERB": [], "ADV": [], "ADJ": [], "NOUN": []}
    seen: dict[str, set[str]] = {k: set() for k in pools}
    for t in tokens:
        role, form = t.get("role"), t.get("form")
        if role not in pools or not form:
            continue
        key = str(form).lower()
        if key in seen[role]:
            continue
        seen[role].add(key)
        pools[role].append(t)
    return pools


def _filter_lock(forms: list[str], fam_id: str, symbol: str) -> dict[str, Any]:
    """Errore risorsa -> BLOCKED/UNKNOWN, mai fallback positivo."""
    try:
        from symbolic.family_contract import load_family
        from symbolic.morph_lock import connect, lock_word

        loaded = load_family(fam_id)
        if not loaded.get("ok"):
            return {"ok": False, "status": "UNKNOWN", "reason": "family_load", "forms": []}
        lock = (loaded["verify"].get("lock") or {}).get(symbol) or {}
        ok_forms: list[str] = []
        seen: set[str] = set()
        con = connect()
        try:
            for f in forms:
                cand = (f or "").strip().lower()
                if not cand or cand in seen:
                    continue
                r = lock_word(cand, lock, con, symbol=symbol)
                if r.get("status") == "PASS":
                    ok_forms.append(cand)
                    seen.add(cand)
        finally:
            con.close()
        return {"ok": True, "status": "PASS", "forms": ok_forms}
    except Exception as exc:  # noqa: BLE001
        return {
            "ok": False,
            "status": "BLOCKED",
            "reason": "lock_resource_error",
            "message": str(exc)[:200],
            "forms": [],
        }


def _round4(n: int) -> int:
    if n == 0:
        return 0
    return max(4, 4 * ((n + 3) // 4))


def plan_pages(n_pages: int, balance: int) -> dict[str, Any]:
    bal = int(balance)
    if bal < 0 or bal > 100:
        return {
            "possible": False,
            "reason": "balance_out_of_range",
            "message": "family_balance deve essere 0..100.",
            "alternatives": [{"family_balance": 0}, {"family_balance": 50}, {"family_balance": 100}],
        }
    if n_pages < 4:
        return {
            "possible": False,
            "reason": "n_pages_min_4",
            "message": "Servono almeno 4 pagine (un percorso completo).",
            "alternatives": [{"n_pages": 4}, {"n_pages": 8}],
        }
    if n_pages > N_PAGES_MAX:
        return {
            "possible": False,
            "reason": "n_pages_max",
            "message": f"Massimo {N_PAGES_MAX} pagine in questo Studio.",
            "alternatives": [{"n_pages": N_PAGES_MAX}, {"n_pages": 100}],
        }
    if bal == 0:
        n_a, n_b = 0, n_pages
    elif bal == 100:
        n_a, n_b = n_pages, 0
    else:
        n_a = int(round(n_pages * bal / 100.0))
        n_b = n_pages - n_a
    need_a, need_b = (_round4(n_a) if n_a else 0), (_round4(n_b) if n_b else 0)
    total_need = need_a + need_b
    if total_need != n_pages:
        return {
            "possible": False,
            "reason": "n_pages_not_compatible_with_families",
            "message": (
                f"Con bilanciamento {bal} servono {need_a}+{need_b}={total_need} pagine "
                f"(multipli di 4 per famiglia attiva), non {n_pages}."
            ),
            "requested": n_pages,
            "family_pages": {"A": n_a, "B": n_b},
            "rounded": {"A": need_a, "B": need_b},
            "alternatives": [
                {"n_pages": total_need, "family_balance": bal},
                {"n_pages": 8, "family_balance": 50},
                {"n_pages": 8, "family_balance": 0},
                {"n_pages": 8, "family_balance": 100},
            ],
        }
    return {
        "possible": True,
        "family_pages": {"A": need_a, "B": need_b},
        "sets_a": need_a // 4,
        "sets_b": need_b // 4,
        "balance": bal,
    }


def _eligible_by_symbol(pools: dict, fam: dict) -> dict[str, Any]:
    out: dict[str, list[str]] = {}
    for sym, role in fam["roles"].items():
        raw = [str(t.get("form") or "") for t in pools.get(role) or []]
        fr = _filter_lock(raw, fam["id"], sym)
        if not fr.get("ok"):
            return {
                "ok": False,
                "status": fr.get("status") or "BLOCKED",
                "reason": fr.get("reason"),
                "message": fr.get("message") or f"Lock fallito su {fam['id']}:{sym}",
            }
        out[sym] = list(fr.get("forms") or [])
    return {"ok": True, "eligible": out}


def feasibility(tokens: list[dict], mix: dict) -> dict[str, Any]:
    pools = pool_by_role(tokens)
    n_pages = _mix_int(mix, "n_pages", 12)
    density_raw = _mix_int(mix, "density", 2)
    bal = _mix_int(mix, "family_balance", 50)
    base = {
        "pools": {k: len(v) for k, v in pools.items()},
        "n_pages": n_pages,
        "density_requested": density_raw,
        "family_balance": bal,
    }
    if density_raw < 1 or density_raw > DENSITY_MAX:
        return {
            "ok": False,
            "possible": False,
            "reason": "density_unsupported",
            "message": f"Densita' {density_raw} non supportata (ammesso 1..{DENSITY_MAX}).",
            "density": density_raw,
            "alternatives": [{"density": d} for d in range(1, DENSITY_MAX + 1)],
            **base,
        }
    density = density_raw
    base["density"] = density
    missing = [k for k, v in pools.items() if len(v) < 1]
    if missing:
        return {
            "ok": False,
            "possible": False,
            "reason": "missing_roles:" + ",".join(missing),
            "message": "Mancano forme per: " + ", ".join(missing),
            "alternatives": [{"action": "approvare_piu_alias_e_spezzare"}],
            **base,
        }
    plan = plan_pages(n_pages, bal)
    if not plan.get("possible"):
        return {"ok": False, "possible": False, **base, **plan}

    bottlenecks = []
    for fam in FAMILIES:
        nset = plan["sets_a"] if fam["key"] == "A" else plan["sets_b"]
        if nset <= 0:
            continue
        el = _eligible_by_symbol(pools, fam)
        if not el.get("ok"):
            return {"ok": False, "possible": False, **base, **el, "plan": plan}
        for sym, forms in (el["eligible"] or {}).items():
            bnd = necessary_bounds(len(forms), density, nset, max_occ=1)
            if not bnd["ok"]:
                bottlenecks.append(
                    {
                        "family": fam["id"],
                        "symbol": sym,
                        "role": fam["roles"][sym],
                        **bnd,
                    }
                )
    if bottlenecks:
        return {
            "ok": False,
            "possible": False,
            "reason": "insufficient_distinct_forms",
            "message": bottlenecks[0].get("message"),
            "bottlenecks": bottlenecks,
            "plan": plan,
            "alternatives": [
                {"density": max(1, density - 1)},
                {"n_pages": 4 if bal in (0, 100) else 8, "family_balance": bal},
                {"action": "aggiungere_forme_lock_pass"},
            ],
            **base,
        }
    return {
        "ok": True,
        "possible": True,
        "plan": plan,
        "note": "POS=preferenza editoriale; simboli da famiglia; no ripetizioni",
        **base,
    }


def _weight_role(mix: dict, role: str) -> float:
    return float(_mix_int(mix, ROLE_BIAS_KEY.get(role, ""), 25))


def _order_by_bias(forms: list[str], weight: float, rng: random.Random) -> list[str]:
    xs = list(forms)
    rng.shuffle(xs)
    # peso alto: preferisci inizio lista dopo shuffle; basso: coda
    start = int((1.0 - min(1.0, max(0.0, weight) / 100.0)) * max(0, len(xs) - 1))
    return xs[start:] + xs[:start]


def build_book(
    tokens: list[dict],
    mix: dict,
    *,
    seed: int = 35,
    cancel: CancelFn | None = None,
) -> dict[str, Any]:
    feas = feasibility(tokens, mix)
    if not feas.get("possible"):
        return {"ok": False, "status": "BLOCKED", **feas}
    if cancel and cancel():
        return {"ok": False, "status": "CANCELLED", "cancelled": True}

    density = int(feas["density"])
    plan = feas["plan"]
    pools = pool_by_role(tokens)
    rng = random.Random(int(seed))
    lexica: dict[str, dict[str, list[str]]] = {}
    pages: list[dict] = []
    idx = 0

    for fam in FAMILIES:
        key = fam["key"]
        nset = plan["sets_a"] if key == "A" else plan["sets_b"]
        if nset <= 0:
            continue
        el = _eligible_by_symbol(pools, fam)
        if not el.get("ok"):
            return {"ok": False, "status": el.get("status") or "BLOCKED", **el}
        eligible = el["eligible"]
        path = fam["path"]
        page_forms: dict[str, list[list[str]]] = {}
        lex_union: dict[str, list[str]] = {}
        for sym, role in fam["roles"].items():
            ordered = _order_by_bias(eligible[sym], _weight_role(mix, role), rng)
            combos = distinct_combos(ordered, density, nset)
            if combos is None:
                bnd = necessary_bounds(len(ordered), density, nset, 1)
                return {
                    "ok": False,
                    "status": "BLOCKED",
                    "reason": "insufficient_distinct_combos",
                    "message": bnd.get("message"),
                    "bottleneck": {"family": fam["id"], "symbol": sym, **bnd},
                }
            page_forms[sym] = combos
            union: list[str] = []
            for c in combos:
                for f in c:
                    if f not in union:
                        union.append(f)
            lex_union[sym] = union
        lexica[key] = lex_union
        for s in range(nset):
            for sym in path:
                pages.append(
                    {
                        "page_id": f"pg_{key}_{sym}_{s}_{idx}",
                        "family_id": fam["id"],
                        "symbol": sym,
                        "path": list(path),
                        "forms": list(page_forms[sym][s]),
                        "set_index": s,
                        "occurrence_id": f"occ_{key}_{sym}_{s}",
                        "experimental": True,
                    }
                )
                idx += 1
            if cancel and cancel():
                return {"ok": False, "status": "CANCELLED", "cancelled": True}

    mixed = interleave_pages(pages)
    expected = _mix_int(mix, "n_pages", 0)
    if len(mixed) != expected:
        return {
            "ok": False,
            "status": "FAIL",
            "reason": "page_count_mismatch",
            "got": len(mixed),
            "expected": expected,
        }
    aud = audit_pages(mixed, density=density)
    if not aud.get("ok"):
        return {
            "ok": False,
            "status": "FAIL",
            "reason": "diversity_invariant_violated",
            "audit": aud,
            "message": "Pagine con ripetizioni interne o set lessicali duplicati.",
        }
    checks = []
    integral = True
    for fam in FAMILIES:
        if fam["key"] not in lexica:
            continue
        ch = verify_family_product(
            fam["id"], lexica[fam["key"]], fam["path"], cancel=cancel
        )
        checks.append(ch)
        if ch.get("status") != "PASS" or ch.get("coverage") != "full":
            integral = False
        if cancel and cancel():
            return {"ok": False, "status": "CANCELLED", "cancelled": True}
    return {
        "ok": True,
        "status": "PASS" if integral else "PARTIAL",
        "book_valid": integral,
        "book_machine_integral": integral,
        "pages": mixed,
        "pages_n": len(mixed),
        "lexica": lexica,
        "checks": checks,
        "feasibility": feas,
        "audit": aud,
        "seed": seed,
        "mix": {
            "n_pages": expected,
            "density": density,
            "family_balance": plan.get("balance"),
        },
        "experimental": True,
        "CERTIFIED": False,
        "note": "PASS solo con verifica full senza FAIL; PARTIAL se campione/UNKNOWN",
    }
