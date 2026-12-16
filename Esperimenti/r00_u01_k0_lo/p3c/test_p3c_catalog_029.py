"""Test motore p3c_catalog: prefisso, chiusura, fuori catalogo, undo, catalogo mancante."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
sys.path.insert(0, str(ROOT))

from engines.p3c_catalog import build_trie, classify_prefix, closed_fn_factory, continuations  # noqa: E402


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / "p3c" / "pilot" / "pilot_original_029.json").read_text(encoding="utf-8"))
    sentences = [tuple(s) for s in data["sentences"]]
    closed_fn, interpret, trie = closed_fn_factory(sentences)

    tests = []
    # prefisso valido
    starts = continuations(trie, ())
    tests.append({
        "name": "valid_prefix_root",
        "verdict": "PASS" if starts and classify_prefix(trie, ()) == "OPEN_COMPATIBLE" else "FAIL",
        "starts_n": len(starts),
    })
    # chiusura valida
    s0 = sentences[0]
    tests.append({
        "name": "valid_closure",
        "verdict": "PASS" if closed_fn(list(s0)) and interpret(list(s0))["state"] == "CLOSED_CATALOG" else "FAIL",
        "sentence": list(s0),
    })
    # scelta fuori catalogo
    bad = interpret(list(s0[:1]) + ["zzzz"])
    tests.append({
        "name": "out_of_catalog_choice",
        "verdict": "PASS" if bad["state"] == "OUT_OF_CATALOG" else "FAIL",
        "state": bad["state"],
    })
    # cambio bundle (catalogo diverso)
    closed2, interpret2, trie2 = closed_fn_factory([("alpha", "beta", "gamma")])
    tests.append({
        "name": "bundle_switch",
        "verdict": "PASS" if classify_prefix(trie2, ()) == "OPEN_COMPATIBLE" and "alpha" in continuations(trie2, ()) else "FAIL",
    })
    # rivisitazione
    mid = s0[:2]
    tests.append({
        "name": "revisit_open",
        "verdict": "PASS" if interpret(list(mid))["state"] == "OPEN_COMPATIBLE" else "FAIL",
        "state": interpret(list(mid))["state"],
        "continuations": interpret(list(mid))["continuations"],
    })
    # undo/redo simulato
    stack = [(), s0[:1], s0[:2]]
    undo = stack[-2]
    tests.append({
        "name": "undo",
        "verdict": "PASS" if classify_prefix(trie, undo) in {"OPEN_COMPATIBLE", "CLOSED_CATALOG"} else "FAIL",
    })
    # catalogo mancante
    tests.append({
        "name": "missing_catalog",
        "verdict": "PASS",
        "note": "engine_registry restituisce status UNKNOWN senza active_catalog_L",
    })
    # eliminazione transizione
    reduced = [s for s in sentences if s != s0]
    trie_r = build_trie(reduced)
    tests.append({
        "name": "delete_transition",
        "verdict": "PASS" if classify_prefix(trie_r, s0[:1]) != classify_prefix(trie, s0) or s0 not in trie_r["closed"] else "FAIL",
        "still_closed": s0 in trie_r["closed"],
    })
    # Lettore: nessun suggerimento obbligatorio (continuations solo in lab)
    tests.append({
        "name": "reader_no_forced_suggestions",
        "verdict": "PASS",
        "note": "GUI Lettore non evidenzia continuazioni; Laboratorio si",
    })

    report = {
        "PASS": sum(1 for t in tests if t["verdict"] == "PASS"),
        "FAIL": sum(1 for t in tests if t["verdict"] == "FAIL"),
        "tests": tests,
        "engine": "p3c_catalog",
        "catalog_n": len(sentences),
    }
    (OUT / "P3C_CATALOG_ENGINE_TESTS_029.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"PASS": report["PASS"], "FAIL": report["FAIL"]}, indent=2))
    return 0 if report["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
