"""Feasibility e planning Mix (036 REV.A). Build in mix_engine."""
from __future__ import annotations

import random
import sys
from pathlib import Path
from typing import Any, Callable

from studio.services.mix_allocator import typographic_capacity_estimate
from studio.services.mix_diversity import necessary_bounds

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
# REV.A: nessun DENSITY_MAX artificiale. Limiti derivati da patrimonio/cap/CPU/tipografia.
N_PAGES_MAX = 200
DENSITY_SOFT_WARN = 120  # oltre: warning tipografico, non blocco silenzioso
CancelFn = Callable[[], bool]


def _mix_int(mix: dict, key: str, default: int) -> int:
    """0 e' valore legale: non usare `or default`."""
    if key not in mix or mix[key] is None:
        return int(default)
    return int(mix[key])


def pool_by_role(tokens: list[dict]) -> dict[str, list[dict]]:
    """Pool Mix: ruolo noto + LMP Morph ready (UNKNOWN Morph non e' PASS)."""
    from studio.services.lmp_attach import mix_token_ok

    pools: dict[str, list[dict]] = {"VERB": [], "ADV": [], "ADJ": [], "NOUN": []}
    seen: dict[str, set[str]] = {k: set() for k in pools}
    for t in tokens:
        role, form = t.get("role"), t.get("form")
        if role not in pools or not form:
            continue
        if not mix_token_ok(t, role=str(role)):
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
    if density_raw < 1:
        return {
            "ok": False,
            "possible": False,
            "reason": "density_unsupported",
            "message": f"Densita' {density_raw} non valida (serve >= 1).",
            "density": density_raw,
            "alternatives": [{"density": 1}, {"density": 2}, {"density": 60}],
            **base,
        }
    density = density_raw
    max_occ = max(1, _mix_int(mix, "max_occ", 1))
    typo = typographic_capacity_estimate()
    base["density"] = density
    base["density_effective_target"] = density
    base["max_occ"] = max_occ
    base["typographic_capacity_est"] = typo.get("estimate_words")
    base["density_soft_warn"] = density > DENSITY_SOFT_WARN
    if density > int(typo.get("estimate_words") or density):
        base["typo_vs_density"] = "density_exceeds_typographic_estimate"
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
            bnd = necessary_bounds(len(forms), density, nset, max_occ=max_occ)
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


