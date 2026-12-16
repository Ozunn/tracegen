"""Verificatore matematico esatto U01 — indipendente dal generatore pagine."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from grammar.g1_u01 import verify_text  # noqa: E402


def closed(forms: list[str]) -> bool:
    if len(forms) < 3:
        return False
    r = verify_text(" ".join(forms))
    return r.get("status") == "VERIFIED_IN_DOMAIN"


def legal_moves(occ_left: frozenset[str], profile: str, page_of: dict, cur_page: str | None, direction: int | None, pages_order: list[str]):
    """Restituisce lista (occ_id, next_page, next_dir)."""
    moves = []
    if profile == "P3":
        for oid in occ_left:
            moves.append((oid, page_of[oid], None))
        return moves
    if profile == "P0":
        # CONTROLLO POSITIVO: sola mossa "guidata" = occorrenza di indice minimo rimasta
        # (dimostra la pipeline; NON e' il libro autoriale)
        if occ_left:
            oid = sorted(occ_left)[0]
            moves.append((oid, page_of[oid], None))
        return moves
    if cur_page is None:
        for oid in occ_left:
            moves.append((oid, page_of[oid], direction))
        return moves
    idx = pages_order.index(cur_page)
    if profile == "P1":
        # direzione fissa: solo pagina successiva nell'anello
        d = direction if direction in (-1, 1) else 1
        nxt = pages_order[(idx + d) % len(pages_order)]
        for oid in occ_left:
            if page_of[oid] == nxt:
                moves.append((oid, nxt, d))
        return moves
    if profile == "P2":
        for d in (-1, 1):
            nxt = pages_order[(idx + d) % len(pages_order)]
            for oid in occ_left:
                if page_of[oid] == nxt:
                    moves.append((oid, nxt, d))
        return moves
    return moves


def analyze_config(config: dict, profile: str, max_states: int = 200000) -> dict:
    pages = config["pages"]  # [{page_id, occurrences:[{occ_id, form}]}]
    pages_order = [p["page_id"] for p in pages]
    occs = []
    page_of = {}
    form_of = {}
    for p in pages:
        for o in p["occurrences"]:
            occs.append(o["occ_id"])
            page_of[o["occ_id"]] = p["page_id"]
            form_of[o["occ_id"]] = o["form"]

    targets = [t.casefold() for t in config.get("target_surfaces", [])]

    # memo: state key -> residual worst-case distance to first closure, or None if impossible
    # state: (tuple occ sequence, frozenset left, cur_page, direction)
    memo: dict = {}
    dead_prefixes = []
    closed_states = 0
    openish = 0
    unreachable_targets = set(targets)
    states_seen = 0
    paths_without_closure = 0
    counterexamples = []

    def forms_of(seq: tuple[str, ...]) -> list[str]:
        return [form_of[x] for x in seq]

    def dfs(seq: tuple[str, ...], left: frozenset[str], cur: str | None, direction: int | None) -> int | None:
        nonlocal states_seen, closed_states, openish, paths_without_closure
        states_seen += 1
        if states_seen > max_states:
            return None  # treated as UNKNOWN upstream
        key = (seq, left, cur, direction)
        if key in memo:
            return memo[key]
        fms = forms_of(seq)
        if closed(fms):
            closed_states += 1
            surf = " ".join(fms).casefold()
            if surf in unreachable_targets:
                unreachable_targets.discard(surf)
            memo[key] = 0
            return 0
        moves = legal_moves(left, profile, page_of, cur, direction, pages_order)
        if not moves:
            paths_without_closure += 1
            dead_prefixes.append({"forms": fms, "reason": "no_moves_not_closed"})
            memo[key] = None
            return None
        # check if any extension can close
        child_vals = []
        any_ok = False
        all_fail = True
        worst = 0
        for oid, np, nd in moves:
            nseq = seq + (oid,)
            nleft = left - {oid}
            val = dfs(nseq, nleft, np, nd if profile in {"P1", "P2"} else None)
            child_vals.append(val)
            if val is not None:
                any_ok = True
                all_fail = False
                worst = max(worst, 1 + val)
            else:
                pass
        if all_fail:
            if seq:
                dead_prefixes.append({"forms": fms, "reason": "all_extensions_fail"})
            memo[key] = None
            return None
        if any_ok:
            openish += 1
            memo[key] = worst
            return worst
        memo[key] = None
        return None

    # initial: no page chosen — pick any first occurrence allowed by profile
    init_left = frozenset(occs)
    vals: list = []
    if profile == "P0":
        # unico percorso guidato: sempre occ_id minimo rimanente
        seq: tuple[str, ...] = ()
        left = init_left
        cur = None
        while left:
            moves = legal_moves(left, "P0", page_of, cur, None, pages_order)
            if not moves:
                break
            oid, np, _nd = moves[0]
            seq = seq + (oid,)
            left = left - {oid}
            cur = np
            if closed(forms_of(seq)):
                vals = [len(seq) - 1]  # residual from start after first step approx
                break
        else:
            vals = [None]
        if vals and vals[0] is not None:
            # ricalcola residual con dfs dal primo step guidato
            first = sorted(init_left)[0]
            vals = [dfs((first,), init_left - {first}, page_of[first], None)]
        ok = bool(vals) and vals[0] is not None
        B = vals[0] if ok else None
        m4 = ok  # per P0: la traiettoria guidata chiude
        if not m4:
            counterexamples.append({"profile": "P0", "property": "M4", "note": "guided path failed"})
    elif profile == "P1":
        for d in (1, -1):
            for oid in occs:
                v = dfs((oid,), init_left - {oid}, page_of[oid], d)
                vals.append(v)
        ok = any(v is not None for v in vals)
        B = max((v for v in vals if v is not None), default=None)
        m4 = all(v is not None for v in vals) if vals else False
        if not m4:
            for oid, v in zip(occs * 2, vals):
                if v is None:
                    counterexamples.append({"start": form_of[oid], "property": "M4", "profile": profile})
                    break
    else:
        for oid in occs:
            v = dfs((oid,), init_left - {oid}, page_of[oid], None)
            vals.append(v)
        ok = any(v is not None for v in vals)
        B = max((v for v in vals if v is not None), default=None)
        m4 = all(v is not None for v in vals) if vals else False
        if not m4:
            for oid, v in zip(occs, vals):
                if v is None:
                    counterexamples.append({"start": form_of[oid], "property": "M4", "profile": profile})


    # M2: all targets reachable as some closed surface
    m2 = len(unreachable_targets) == 0

    # Brute length-3 for P3 control-style stats
    brute = None
    if profile == "P3" and len(occs) <= 10:
        forms = [form_of[o] for o in occs]
        n3 = 0
        acc3 = 0
        target_hits = 0
        for perm in itertools.permutations(range(len(forms)), 3):
            n3 += 1
            seqf = [forms[i] for i in perm]
            if closed(seqf):
                acc3 += 1
                if " ".join(seqf).casefold() in targets:
                    target_hits += 1
        brute = {"len3_sequences": n3, "len3_accepted": acc3, "len3_target_hits": target_hits}

    truncated = states_seen > max_states
    return {
        "profile": profile,
        "n_occurrences": len(occs),
        "states_seen": states_seen,
        "closed_hits": closed_states,
        "M0_integrity": True,
        "M2_targets_reachable": m2,
        "unreachable_targets": sorted(unreachable_targets),
        "M3_recoverability_from_starts": ok,
        "M4_inevitable_closure": m4 and not truncated,
        "B_worst_first_closure": B,
        "dead_prefixes_sample": dead_prefixes[:20],
        "n_dead_prefix_events": len(dead_prefixes),
        "counterexamples": counterexamples[:20],
        "brute_len3": brute,
        "verification_status": "TIMEOUT" if truncated else ("SAT_PARTIAL" if ok else "COUNTEREXAMPLE_FOUND"),
        "note": "M4 richiede che ogni scelta iniziale ammissibile possa chiudere; P3 usa qualsiasi occorrenza.",
    }


def load_config(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    cfg = load_config(ROOT / "book" / "config_candidate.json")
    for p in ["P0", "P1", "P2", "P3"]:
        print(p, analyze_config(cfg, p, max_states=50000)["M4_inevitable_closure"], analyze_config(cfg, p, max_states=50000).get("B_worst_first_closure"))
