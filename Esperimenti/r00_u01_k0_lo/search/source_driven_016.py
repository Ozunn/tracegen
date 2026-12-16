"""Ricerca source-driven K0: concetti autenticabili, non permutazioni forzate."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import closed_fn_for, evaluate_forms  # noqa: E402
from compose.engine_k03 import analyze_sequence, compile_L  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.analyze_k03 import analyze_config  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402


def perms_status(db, forms: list[str]) -> dict:
    out = {}
    for p in itertools.permutations(forms):
        r = analyze_sequence(db, list(p))
        out[" ".join(p)] = {
            "status": r.get("status"),
            "mark": r.get("mark"),
            "formula": r.get("formula"),
            "reason": r.get("reason"),
            "construction": r.get("construction"),
        }
    return out


def main() -> int:
    db = load_db()
    sources = [json.loads(l) for l in (ROOT / "fixtures" / "SOURCES_U01.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    s08 = next(s for s in sources if s["source_id"] == "U01-S08")

    concepts = [
        {
            "concept_id": "K0-C-S08-QUIET-ARISE",
            "SOURCE": "U01-S08",
            "source_text": s08["text_it"],
            "span": s08["text_it"],
            "locator": s08.get("locator"),
            "INTERPRETATION": "Emergere della quiete interiore (stabilizzazione della mente)",
            "kind": "SOURCE_CONCEPT_EXTRACT",
            "FORMAL_CONCEPT": "AT(INSIDE, ARISE(QUIET))",
            "preserved": ["interiorita", "emergere", "quiete_come_stato"],
            "excluded": ["si_placa_clitico", "si_stabilizza", "si_raccoglie", "si_concentra", "mente_esplicita_come_NP"],
            "autonomy_reason": "La fonte elenca processi di quiete interiore; l'emergere della quiete e' una relazione autonoma ispezionabile, non l'intera catena verbale riflessiva.",
            "LEXICAL_REQUIREMENTS": ["dentro:LOC_ADV", "nasce:V1_unaccusative", "quiete:N_bare_subject"],
            "candidate_multiset": ["dentro", "nasce", "quiete"],
            "NOT_FULL_SOURCE_INTERPRETATION": True,
        },
        {
            "concept_id": "K0-C-S08-SILENCE",
            "SOURCE": "U01-S08",
            "kind": "PARTIAL_THEME_ONLY",
            "FORMAL_CONCEPT": "AT(INSIDE, ARISE(SILENCE))",
            "candidate_multiset": ["dentro", "nasce", "silenzio"],
            "note": "tema affine, non sinonimo di quiete mentale",
        },
        {
            "concept_id": "K0-C-HISTORIC",
            "SOURCE": "U01-S06",
            "kind": "DIFFERENT_CONCEPT",
            "FORMAL_CONCEPT": "AT(TODAY, CHANGE(EVERYTHING))",
            "candidate_multiset": ["tutto", "cambia", "oggi"],
            "status": "MATHEMATICAL_KERNEL_ONLY",
            "note": "regressione storica; non fedele a S06",
        },
    ]

    results = []
    best = None
    for c in concepts:
        forms = c["candidate_multiset"]
        occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]
        pages = [{"page_id": f"p{i}", "occurrences": [o]} for i, o in enumerate(occ)]
        live = analyze_config(occ, closed_fn_for(db), pages=pages)
        perm = perms_status(db, forms)
        n_pass = sum(1 for v in perm.values() if v["status"] == "PASS_IN_DOMAIN")
        row = {
            **c,
            "perm": perm,
            "n_pass": n_pass,
            "n_perm": len(perm),
            "M4_status": live["M4_status"],
            "B": live["B"],
            "B_kind": live["B_kind"],
            "paths": live["enum"]["paths"],
            "paths_with": live["enum"]["paths_with_closure"],
        }
        results.append(row)
        if c["concept_id"] == "K0-C-S08-QUIET-ARISE" and live["M4_status"] == "M4_TRUE" and n_pass == 6:
            best = row

    # historic regression still M4 under current rules
    hist = next(r for r in results if r["concept_id"] == "K0-C-HISTORIC")

    L = compile_L(db)
    decision = {
        "best_nucleus": best["concept_id"] if best else None,
        "LEVEL_C_candidate": bool(best),
        "LEVEL_C_claim": False,  # extract not full source; needs GPT editorial
        "LEVEL_C_kind_if_any": "SOURCE_CONCEPT_EXTRACT" if best else None,
        "historic_kernel_M4": hist["M4_status"],
        "note": "Se best esiste: pipeline source-extract → L → M4; non equivalenza integrale U01-S08.",
    }

    report = {"concepts": results, "decision": decision, "L_closed_n": L["n_closed"], "L_closed_sample": L["L_CLOSED"][:20]}
    (ROOT / "results" / "SOURCE_DRIVEN_016.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # update SOURCE_K0.json
    src = {
        "version": "k0.3",
        "historic_kernel": {"forms": ["tutto", "cambia", "oggi"], "status": "MATHEMATICAL_KERNEL_ONLY"},
        "authentic_attempt": best,
        "decision": decision,
        "all": results,
    }
    (ROOT / "results" / "SOURCE_K0.json").write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md = ["# SOURCE_TO_BOOK K0.3", "", f"Best: `{decision['best_nucleus']}`", f"LEVEL_C_claim: {decision['LEVEL_C_claim']}", ""]
    if best:
        md += [
            f"Fonte: {best['SOURCE']}",
            f"Span: {best.get('span')}",
            f"Kind: {best.get('kind')}",
            f"Formula: `{best.get('FORMAL_CONCEPT')}`",
            f"Multinsieme: {best['candidate_multiset']}",
            f"M4: {best['M4_status']} B={best['B']} ({best['B_kind']})",
            f"Preservati: {best.get('preserved')}",
            f"Esclusi: {best.get('excluded')}",
            "",
        ]
    (ROOT / "results" / "SOURCE_TO_BOOK_REPORT.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"best": decision["best_nucleus"], "M4": best and best["M4_status"], "B": best and best["B"], "historic": hist["M4_status"], "L": L["n_closed"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
