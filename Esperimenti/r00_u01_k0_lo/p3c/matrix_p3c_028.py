"""PREFIX_SUCCESSOR_MATRIX + LEXICAL_DIRECTION_PROFILES da catalogo reale."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
PILOT = ROOT / "p3c" / "pilot" / "pilot_corpus_028.json"
THOUGHTS = ROOT / "p3c" / "thoughts" / "FORMULATIONS_P3C.jsonl"


def load_sentences() -> list[tuple[str, ...]]:
    rows: list[tuple[str, ...]] = []
    if THOUGHTS.exists():
        for line in THOUGHTS.open(encoding="utf-8"):
            if not line.strip():
                continue
            o = json.loads(line)
            forms = o.get("forms") or o.get("tokens")
            if forms and len(forms) >= 3:
                rows.append(tuple(forms))
    if PILOT.exists():
        data = json.loads(PILOT.read_text(encoding="utf-8"))
        for s in data.get("sentences") or []:
            rows.append(tuple(s))
    # dedup
    return sorted(set(rows), key=lambda t: (len(t), t))


def compile_automaton(sentences: list[tuple[str, ...]]) -> dict:
    nxt: dict[tuple[str, ...], set[str]] = defaultdict(set)
    closed = set(sentences)
    for s in sentences:
        for i in range(len(s)):
            nxt[tuple(s[:i])].add(s[i])
    # trie stats + residual merge key: frozenset of reachable closed endings signatures
    transitions = []
    for pref, succs in sorted(nxt.items(), key=lambda x: (len(x[0]), x[0])):
        reach = []
        for s in sentences:
            if s[: len(pref)] == pref and len(s) > len(pref):
                reach.append(" ".join(s))
        transitions.append({
            "prefix": list(pref),
            "prefix_key": " ".join(pref) if pref else "<EPS>",
            "successors": sorted(succs),
            "closed": pref in closed,
            "reachable_formulations_n": len(set(reach)),
            "min_to_close": min((len(s) - len(pref) for s in sentences if s[: len(pref)] == pref), default=None),
            "max_to_close": max((len(s) - len(pref) for s in sentences if s[: len(pref)] == pref), default=None),
            "alternatives_n": len(succs),
        })
    # lexical direction profiles
    forms = sorted({w for s in sentences for w in s})
    profiles = []
    for w in forms:
        preds = sorted({p[-1] for p, suc in nxt.items() if p and w in suc})
        succs = sorted(nxt.get((w,), set()))
        starts = sum(1 for s in sentences if s[0] == w)
        closes = sum(1 for s in sentences if s[-1] == w)
        positions = []
        for s in sentences:
            for i, x in enumerate(s):
                if x == w:
                    positions.append(i)
        profiles.append({
            "form": w,
            "predecessors": preds,
            "successors": succs,
            "can_start": starts > 0,
            "can_close": closes > 0,
            "start_n": starts,
            "close_n": closes,
            "positions_hist": dict((i, positions.count(i)) for i in sorted(set(positions))),
            "multiplicity_hint": 1,
        })
    # parity: ogni frase ricostruibile seguendo transizioni
    parity_fail = []
    for s in sentences:
        cur: tuple[str, ...] = ()
        ok = True
        for w in s:
            if w not in nxt.get(cur, set()):
                ok = False
                break
            cur = cur + (w,)
        if not ok or cur not in closed:
            parity_fail.append(list(s))
    return {
        "L_n": len(sentences),
        "forms_n": len(forms),
        "transitions": transitions,
        "transitions_n": len(transitions),
        "profiles": profiles,
        "closed_n": len(closed),
        "parity_failures": parity_fail[:20],
        "parity_ok": len(parity_fail) == 0,
        "exported_transitions": True,
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sentences = load_sentences()
    auto = compile_automaton(sentences)
    # export full transitions file
    (OUT / "PREFIX_SUCCESSOR_MATRIX_028.json").write_text(
        json.dumps({
            "transitions": auto["transitions"],
            "L_n": auto["L_n"],
            "parity_ok": auto["parity_ok"],
        }, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (OUT / "LEXICAL_DIRECTION_PROFILES_028.json").write_text(
        json.dumps({"profiles": auto["profiles"], "forms_n": auto["forms_n"]}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    summary = {
        "L_n": auto["L_n"],
        "forms_n": auto["forms_n"],
        "transitions_n": auto["transitions_n"],
        "parity_ok": auto["parity_ok"],
        "parity_fail_n": len(auto["parity_failures"]),
        "exported_transitions": True,
    }
    (OUT / "MATRIX_SUMMARY_028.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0 if auto["parity_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
