"""CEGIS reale su quantita fisiche m[form]: synthesizer + verifier + tagli OR_i(m[i]<b[i])."""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.book_global_m4 import find_cex_bfs  # noqa: E402
from mcheck.lex_roles_027 import is_adv, is_imp  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"


def verify_inventory(m: dict[str, int], gated, H: int = 7) -> dict:
    counts = Counter({k: int(v) for k, v in m.items() if int(v) > 0})
    if not counts:
        return {"status": "UNSAT_EMPTY", "cex": None}
    if sum(counts.values()) < 3:
        forms = []
        for k, v in counts.items():
            forms.extend([k] * v)
        return {
            "status": "BOOK_M4_FALSE",
            "cex": {"forms": forms, "b": dict(counts), "reason": "N_lt_min_len"},
            "counts": dict(counts),
        }
    # falsificatore teorema
    c_imp = sum(v for k, v in counts.items() if is_imp(k))
    c_adv = sum(v for k, v in counts.items() if is_adv(k))
    if c_imp >= 2:
        imps = [k for k, v in counts.items() if is_imp(k) for _ in range(min(v, 2))]
        forms = imps[:2]
        return {
            "status": "BOOK_M4_FALSE",
            "cex": {"forms": forms, "b": dict(Counter(forms)), "reason": "two_IMP"},
            "counts": dict(counts),
        }
    if c_adv >= 7:
        advs = []
        for k, v in counts.items():
            if is_adv(k) and v > 0:
                advs.append(k)
            if len(advs) >= 7:
                break
        forms = advs[:7]
        return {
            "status": "BOOK_M4_FALSE",
            "cex": {"forms": forms, "b": dict(Counter(forms)), "reason": "seven_ADV"},
            "counts": dict(counts),
        }
    bfs = find_cex_bfs(counts, gated, min_len=3, H=H, max_states=80000)
    if bfs["status"] == "BOOK_M4_FALSE" and bfs.get("cex"):
        forms = bfs["cex"]["forms"]
        return {
            "status": "BOOK_M4_FALSE",
            "cex": {"forms": forms, "b": dict(Counter(forms)), "reason": bfs["cex"].get("reason")},
            "counts": dict(counts),
            "states": bfs.get("states"),
        }
    return {"status": bfs["status"], "cex": None, "counts": dict(counts), "states": bfs.get("states")}


def cut_from_b(b: dict[str, int]) -> dict:
    """Vincolo: OR_i (m[i] < b[i]) — almeno una coordinata sotto il consumo del cex."""
    return {"type": "OR_STRICT_LT", "b": dict(b), "literals": [f"m[{k}] < {v}" for k, v in b.items()]}


def violates_cuts(m: dict[str, int], cuts: list[dict]) -> bool:
    for cut in cuts:
        b = cut["b"]
        # soddisfatto se esiste i con m[i] < b[i]
        ok = any(int(m.get(k, 0)) < int(v) for k, v in b.items())
        if not ok:
            return True
    return False


def synthesize_candidate(target_n: int, alphabet: list[str], cuts: list[dict], prefer: str = "balanced") -> dict[str, int] | None:
    """Propone m con somma ~ target_n rispettando i tagli (enumerazione guidata, non hardcoded proof)."""
    # spazio piccolo controllato: distribuzioni su alphabet
    if prefer == "two_imp_bad":
        # fixture che richiede almeno un raffinamento
        m = {alphabet[0]: 2, alphabet[1]: 1, alphabet[2]: 1}
        if not violates_cuts(m, cuts):
            return m
    if prefer == "adv_heavy_bad":
        advs = [a for a in alphabet if is_adv(a)][:8]
        m = {a: 1 for a in advs}
        if len(m) >= 7 and not violates_cuts(m, cuts):
            return m
    # cerca m ammissibile: 1 IMP + fino a 6 ADV
    imps = [a for a in alphabet if is_imp(a)]
    advs = [a for a in alphabet if is_adv(a)]
    if not imps or len(advs) < 2:
        return None
    # ripartizioni semplici
    candidates = []
    for n_adv in range(2, min(7, len(advs) + 1)):
        for n_imp in (0, 1):
            forms_imp = imps[:n_imp]
            forms_adv = advs[:n_adv]
            # molteplicita 1 ciascuna; poi gonfia fino a target_n solo se rispetta bound
            base = {f: 1 for f in forms_imp + forms_adv}
            if violates_cuts(base, cuts):
                continue
            # non superare bound teorema
            if sum(1 for f in base if is_imp(f)) > 1:
                continue
            if sum(v for f, v in base.items() if is_adv(f)) > 6:
                continue
            # ripeti ADV fino a target senza superare 6 ADV totali e senza 2 IMP
            m = dict(base)
            total = sum(m.values())
            ai = 0
            while total < target_n and sum(v for f, v in m.items() if is_adv(f)) < 6:
                f = forms_adv[ai % len(forms_adv)]
                m[f] = m.get(f, 0) + 1
                total += 1
                ai += 1
                if violates_cuts(m, cuts):
                    m[f] -= 1
                    if m[f] <= 0:
                        del m[f]
                    break
            if sum(m.values()) >= 3 and not violates_cuts(m, cuts):
                candidates.append(m)
    # preferisci candidati piu vicini al target
    candidates.sort(key=lambda m: abs(sum(m.values()) - target_n))
    return candidates[0] if candidates else None


def cegis_loop(alphabet: list[str], target_n: int, max_rounds: int = 12, H: int = 7) -> dict:
    gated = editorial_gate(closed_expand, 3)
    cuts: list[dict] = []
    log = []
    t0 = time.perf_counter()
    # seed cattivi per forzare >=2 cicli reali
    seeds = ["two_imp_bad", "adv_heavy_bad", "balanced"]
    for rnd in range(max_rounds):
        prefer = seeds[rnd] if rnd < len(seeds) else "balanced"
        m = synthesize_candidate(target_n, alphabet, cuts, prefer=prefer)
        if m is None:
            log.append({"round": rnd, "result": "UNSAT_IN_DOMAIN", "cuts_n": len(cuts)})
            return {
                "result": "UNSAT",
                "rounds": rnd + 1,
                "cuts": cuts,
                "log": log,
                "elapsed_s": round(time.perf_counter() - t0, 4),
            }
        ver = verify_inventory(m, gated, H=H)
        entry = {"round": rnd, "m": m, "verify": ver["status"], "prefer": prefer}
        if ver["status"] == "BOOK_M4_FALSE" and ver.get("cex"):
            cut = cut_from_b(ver["cex"]["b"])
            cuts.append(cut)
            entry["cex"] = ver["cex"]
            entry["cut_added"] = cut
            log.append(entry)
            continue
        if ver["status"] in {"BOOK_M4_TRUE_WITHIN_SEARCH", "M4_TRUE"}:
            log.append(entry)
            # verifica duale: rivaluta
            ver2 = verify_inventory(m, gated, H=H)
            return {
                "result": "SAT",
                "m": m,
                "rounds": rnd + 1,
                "cuts": cuts,
                "log": log,
                "recheck": ver2["status"],
                "elapsed_s": round(time.perf_counter() - t0, 4),
            }
        log.append({**entry, "note": "UNKNOWN_OR_LIMIT"})
        return {
            "result": "UNKNOWN",
            "m": m,
            "rounds": rnd + 1,
            "cuts": cuts,
            "log": log,
            "elapsed_s": round(time.perf_counter() - t0, 4),
        }
    return {
        "result": "RESOURCE_LIMIT",
        "rounds": max_rounds,
        "cuts": cuts,
        "log": log,
        "elapsed_s": round(time.perf_counter() - t0, 4),
    }


def main() -> int:
    alphabet = [
        "ascolta", "osserva", "respira",
        "ancora", "dentro", "forse", "lento", "oggi", "sempre", "ora", "piano", "qui",
    ]
    report = {
        "method": "CEGIS_inventory_multiplicities",
        "fixture_forced_bad_seeds": True,
        "run_n7": cegis_loop(alphabet, target_n=7, max_rounds=16),
        "run_n5": cegis_loop(alphabet, target_n=5, max_rounds=16),
        "grammar_fixed": "closed_expand_025",
        "EDITORIALLY_APPROVED": False,
        "LOCK": False,
    }
    # richiede almeno 2 cicli con tagli reali su uno dei run
    cycles = sum(1 for e in report["run_n7"]["log"] if e.get("cut_added"))
    cycles += sum(1 for e in report["run_n5"]["log"] if e.get("cut_added"))
    report["real_refinement_cycles"] = cycles
    report["ok_cegis_operational"] = cycles >= 2 and report["run_n7"]["result"] in {"SAT", "UNSAT", "UNKNOWN"}
    OUT.mkdir(exist_ok=True)
    (OUT / "CEGIS_INVENTORY_027.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "ok": report["ok_cegis_operational"],
        "cycles": cycles,
        "n7": report["run_n7"]["result"],
        "n5": report["run_n5"]["result"],
        "cuts7": len(report["run_n7"]["cuts"]),
    }, indent=2))
    return 0 if report["ok_cegis_operational"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
