"""Pipeline verticale U01 — REVIEW_FIXTURE friendly."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from grammar.g1_u01 import enumerate_language, verify_text  # noqa: E402
from semantics.g2_engine import analyze as g2_analyze  # noqa: E402
from mcheck.control_gpt import main as control_main  # noqa: E402
from mcheck.cegis import main as cegis_main  # noqa: E402
from mcheck.verifier_exact import analyze_config  # noqa: E402
from book.build_micro_book import main as book_main  # noqa: E402


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def main() -> int:
    t0 = time.time()
    results = ROOT / "results"
    results.mkdir(exist_ok=True)

    # 1) language enumeration
    L = enumerate_language()
    (results / "LANGUAGE_U01.json").write_text(
        json.dumps({"n": len(L), "sample": L[:40], "sha256": hashlib.sha256("\n".join(L).encode()).hexdigest()}, indent=2)
        + "\n",
        encoding="utf-8",
    )

    # 2) reformulations G1+G2
    refs = []
    for line in (ROOT / "data" / "REFORMULATIONS_U01.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        g1 = verify_text(row["surface"])
        g2 = g2_analyze(g1)
        refs.append({"concept_id": row["concept_id"], "surface": row["surface"], "status_source": row["status"], "g1": g1, "g2": g2})
    (results / "REFORMULATION_CHECK.json").write_text(json.dumps(refs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3) copula gender fixes evidence
    gender_tests = [
        ("la memoria è nuova", "VERIFIED_IN_DOMAIN"),
        ("il tempo è nuova", "REJECTED_IN_DOMAIN"),
        ("il tempo è nuovo", "VERIFIED_IN_DOMAIN"),
        ("la memoria è nuovo", "REJECTED_IN_DOMAIN"),
    ]
    grows = []
    for text, exp in gender_tests:
        got = verify_text(text)["status"]
        grows.append({"text": text, "expected": exp, "got": got, "ok": got == exp})
    (results / "COPULA_GENDER_TESTS.json").write_text(json.dumps(grows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4) control GPT
    control_main()

    # 5) CEGIS
    cegis_main()

    # 6) verify best + expanded
    best = json.loads((ROOT / "book" / "config_candidate.json").read_text(encoding="utf-8"))
    expanded = json.loads((ROOT / "book" / "config_expanded.json").read_text(encoding="utf-8"))
    summary = {
        "best_config_id": best["config_id"],
        "profiles_best": {p: analyze_config(best, p, max_states=10000) for p in ("P0", "P1", "P2", "P3")},
        "profiles_expanded": {p: analyze_config(expanded, p, max_states=30000) for p in ("P0", "P1", "P3")},
        "n_language": len(L),
        "reformulations_verified": sum(1 for r in refs if r["g1"]["status"] == "VERIFIED_IN_DOMAIN"),
        "reformulations_total": len(refs),
        "copula_gender_ok": all(x["ok"] for x in grows),
        "elapsed_s": round(time.time() - t0, 3),
    }
    (results / "VERIFY_SUMMARY.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 7) micro book
    book_main()

    # 8) certificate proposal (NOT locked)
    hashes = {
        "sources": sha_file(ROOT / "data" / "SOURCES_U01.jsonl"),
        "concepts": sha_file(ROOT / "data" / "CONCEPT_LIBRARY_U01.jsonl"),
        "vocabulary": sha_file(ROOT / "data" / "VOCABULARY_U01.jsonl"),
        "reformulations": sha_file(ROOT / "data" / "REFORMULATIONS_U01.jsonl"),
        "g1": sha_file(ROOT / "grammar" / "g1_u01.py"),
        "config": sha_file(ROOT / "book" / "config_candidate.json"),
    }
    props = summary["profiles_best"]
    cert = {
        "universe": "U01",
        "version": "u01.1",
        "status": "PARTIAL",
        "hashes": hashes,
        "navigation_profiles_tested": ["P0", "P1", "P2", "P3"],
        "properties": {
            "M0": True,
            "M1_representable_count": summary["reformulations_verified"],
            "M1_total": summary["reformulations_total"],
            "M2_best_P0": props["P0"]["M2_targets_reachable"],
            "M2_best_P3": props["P3"]["M2_targets_reachable"],
            "M4_best_P0": props["P0"]["M4_inevitable_closure"],
            "M4_best_P1": props["P1"]["M4_inevitable_closure"],
            "M4_best_P3": props["P3"]["M4_inevitable_closure"],
        },
        "lock_eligible": False,
        "reason": "P3 M4 non dimostrata sul candidato; LOCK richiede supervisione GPT + autore",
        "domain": "finite L enumerated from g1_u01 rules; micro-book config_candidate",
    }
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest = {
        "universe": "U01",
        "status": "CANDIDATE",
        "certificate_status": cert["status"],
        "files": {k: v for k, v in hashes.items()},
    }
    (ROOT / "certificate" / "UNIVERSE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "n_L": len(L),
        "refs_ok": summary["reformulations_verified"],
        "copula_ok": summary["copula_gender_ok"],
        "P0_M4": props["P0"]["M4_inevitable_closure"],
        "P3_M4": props["P3"]["M4_inevitable_closure"],
        "elapsed_s": summary["elapsed_s"],
        "status": "PARTIAL",
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
