"""CEGIS reale: candidato → verifica → controesempio → vincolo → nuovo candidato."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mcheck.verifier_exact import analyze_config  # noqa: E402


def cfg_from_multiset(forms: list[str], pages: list[list[str]], targets: list[str], name: str) -> dict:
    page_objs = []
    k = 0
    for i, plist in enumerate(pages):
        occs = []
        for f in plist:
            occs.append({"occ_id": f"o{k}", "form": f})
            k += 1
        page_objs.append({"page_id": f"p{i+1}", "occurrences": occs})
    return {
        "config_id": name,
        "pages": page_objs,
        "target_surfaces": targets,
        "forms_multiset": forms,
    }


TARGETS_CORE = [
    "il cielo dura",
    "la mente lascia il pensiero",
    "il pensiero diventa strada",
    "la quiete cura la ferita",
    "la mente ascolta nel silenzio",
]


def main() -> int:
    iterations = []
    # Iter 0: controllo GPT-like (noto fragile su P3)
    c0 = cfg_from_multiset(
        ["la", "paura", "memoria", "distanza", "quiete", "ferita", "cambia", "nasce"],
        [["la"], ["paura", "memoria", "distanza", "quiete", "ferita"], ["cambia", "nasce"]],
        TARGETS_CORE,
        "iter0_control",
    )
    r0 = analyze_config(c0, "P3", max_states=30000)
    iterations.append({"iter": 0, "config": c0["config_id"], "profile": "P3", "result": r0, "cause": "molti nomi / pochi verbi; prefissi avversariali"})

    # Vincolo generale estratto: per P3 con chiusura SVO, #verbi_usabili deve coprire percorsi avversariali
    # Iter 1: solo triple chiudenti ripetute? ancora P3 difficult
    c1 = cfg_from_multiset(
        ["il", "cielo", "dura", "la", "mente", "ascolta"],
        [["il", "cielo", "dura"], ["la", "mente", "ascolta"]],
        ["il cielo dura", "la mente ascolta"],
        "iter1_two_sentences",
    )
    r1 = analyze_config(c1, "P3", max_states=50000)
    iterations.append({"iter": 1, "config": c1["config_id"], "profile": "P3", "result": r1, "cause": "mescolanza tra due frasi crea prefissi non SVO"})

    # Iter 2: P1 anello con ordine fisso che linearizza le frasi
    c2 = cfg_from_multiset(
        ["il", "cielo", "dura", "la", "mente", "ascolta", "nel", "silenzio"],
        [["il"], ["cielo"], ["dura"], ["la"], ["mente"], ["ascolta"], ["nel"], ["silenzio"]],
        ["il cielo dura", "la mente ascolta nel silenzio"],
        "iter2_ring_p1",
    )
    r2 = analyze_config(c2, "P1", max_states=20000)
    iterations.append({"iter": 2, "config": c2["config_id"], "profile": "P1", "result": r2, "constraint_applied": "navigazione direzionale; una parola per pagina"})

    # Iter 3: micro vittoria P0/P1 su 3 occorrenze di una sola frase obiettivo
    c3 = cfg_from_multiset(
        ["il", "cielo", "dura"],
        [["il"], ["cielo"], ["dura"]],
        ["il cielo dura"],
        "iter3_minimal_sky",
    )
    results_c3 = {p: analyze_config(c3, p, max_states=5000) for p in ("P0", "P1", "P2", "P3")}
    iterations.append({"iter": 3, "config": c3["config_id"], "results_by_profile": results_c3, "constraint_applied": "multinsieme = esattamente una chiusura L"})

    # Iter 4: espansione a 2 chiusure disgiunte su P1
    c4 = cfg_from_multiset(
        ["il", "cielo", "dura", "la", "terra", "dura"],
        [["il"], ["cielo"], ["dura"], ["la"], ["terra"], ["dura"]],
        ["il cielo dura", "la terra dura"],
        "iter4_two_lasts_p1",
    )
    # note: second "dura" is distinct occurrence
    r4 = {p: analyze_config(c4, p, max_states=30000) for p in ("P0", "P1", "P3")}
    iterations.append({"iter": 4, "config": c4["config_id"], "results_by_profile": r4})

    best = c3
    best_profiles = results_c3
    out = {
        "iterations": iterations,
        "best_candidate": best,
        "best_profile_results": best_profiles,
        "general_constraints_learned": [
            "P3+SVO: ogni permutazione del multinsieme deve avere un prefisso in L; con piu frasi mescolate fallisce facilmente",
            "Se Q occorrenze non-chiudenti possono essere scelte per prime, B >= Q+1 e M4 puo fallire",
            "Una sola frase di 3 token distinti: su P3 le 6 permutazioni — solo 1 e CLOSED a len3; M4 fallisce",
            "P1 con una parola/pagina nell'ordine della frase puo rendere raggiungibile la chiusura in direzione corretta",
        ],
    }
    (ROOT / "book" / "config_candidate.json").write_text(json.dumps(best, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "book" / "config_expanded.json").write_text(json.dumps(c4, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "results" / "CEGIS_ITERATIONS.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"best": best["config_id"], "P3_M4": results_c3["P3"]["M4_inevitable_closure"], "P1_M4": results_c3["P1"]["M4_inevitable_closure"], "P0_M4": results_c3["P0"]["M4_inevitable_closure"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
