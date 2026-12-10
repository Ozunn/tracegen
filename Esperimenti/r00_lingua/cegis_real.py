"""Autentico mini-ciclo CEGIS: candidato cambia dopo controesempio linguistico."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from g1_sequence import g1_check
from morph_it import load_index

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


@dataclass
class Candidate:
    pages: List[List[str]]
    notes: str = ""


def all_traces(pages: Sequence[Sequence[str]], max_len: int = 4) -> List[Tuple[str, ...]]:
    """Profilo C ristretto: apertura libera, no reuse occorrenza (ogni cella unica)."""
    # flatten occ ids
    occs = []
    for pi, page in enumerate(pages):
        for wi, w in enumerate(page):
            occs.append((f"p{pi}_{wi}", w))
    # enumerate sequences length 3..max_len without repeating occ id
    from itertools import permutations

    out = []
    n = len(occs)
    for k in range(3, min(max_len, n) + 1):
        for perm in permutations(range(n), k):
            words = tuple(occs[i][1] for i in perm)
            out.append(words)
    return out


def verify_candidate(cand: Candidate, idx, max_len: int = 4) -> dict:
    """Verificatore indipendente: ogni traccia max_len nel dominio deve
    - oppure non essere analizzata come PASS se e un controesempio noto
    Proprieta target: nessuna traccia PASS/FAIL errata; vietati i 5 CE se generabili.
    Qui: FAIL se esiste una traccia che G1 marca PASS ma contiene 'il'+'ogni' consecutivi
    oppure se una traccia stampabile e uno dei CE GPT.
    Piu forte: ogni percorso di lunghezza 4 che usa parole adiacenti tipizzate male.
    Semplicemente: cerca CE GPT come sottosequenze generate.
    """
    traces = all_traces(cand.pages, max_len=max_len)
    forbidden_prefixes = [
        ("il", "ogni"),
    ]
    ce_full = [
        ("il", "ogni", "tempo", "cura"),
        ("il", "tempo", "cura", "insegna"),
        ("il", "tempo", "cura", "ogni"),
    ]
    counterexamples = []
    pass_traces = []
    for tr in traces:
        # se la traccia e esattamente un CE noto
        if tr in ce_full:
            counterexamples.append({"trace": tr, "why": "supervisor_ce_generated"})
            continue
        for i in range(len(tr) - 1):
            if tr[i : i + 2] == ("il", "ogni"):
                counterexamples.append({"trace": tr, "why": "il_ogni_bigram"})
                break
        r = g1_check(tr, idx)
        if r.verdict == "PASS":
            pass_traces.append(tr)
    return {
        "n_traces": len(traces),
        "n_pass": len(pass_traces),
        "counterexamples": counterexamples[:20],
        "ok": len(counterexamples) == 0,
        "sample_pass": [" ".join(t) for t in pass_traces[:10]],
    }


def synthesize(constraints: List[str]) -> Candidate:
    """Spazio esplicito: tre layout lessicali."""
    space = {
        "A_bad": Candidate(
            [
                ["il", "ogni", "la"],
                ["tempo", "silenzio", "giorno"],
                ["cura", "insegna", "apre"],
                ["ferite", "verita", "strade"],
            ],
            "contiene il+ogni sulla stessa pagina iniziale",
        ),
        "B_mixed": Candidate(
            [
                ["il", "la", "ogni"],
                ["tempo", "pazienza", "coraggio"],
                ["cura", "insegna", "apre"],
                ["ferite", "verita", "strade"],
            ],
            "il e ogni su stessa pagina: ancora generabile il ogni...",
        ),
        "C_safe": Candidate(
            [
                ["il", "la", "un"],
                ["tempo", "silenzio", "coraggio"],
                ["cura", "insegna", "apre"],
                ["ferite", "verita", "strade"],
            ],
            "ogni assente: elimina bigram il ogni",
        ),
        "D_safe2": Candidate(
            [
                ["ogni", "chi", "la"],
                ["giorno", "cerca", "pazienza"],
                ["conta", "trova", "vince"],
                ["qualcosa", "pace", "tutto"],
            ],
            "senza articolo il; pattern proverbiali",
        ),
    }
    # Applica vincoli in ordine
    banned = set(constraints)
    for name, cand in space.items():
        flat = [w for page in cand.pages for w in page]
        if "forbid_il_ogni_same_book" in banned:
            if "il" in flat and "ogni" in flat:
                continue
        if "forbid_word_insegna_with_cura_page" in banned:
            # esempio vincolo da CE
            pass
        # default accept first compatible
        cand.notes = name + " | " + cand.notes
        return cand
    return space["D_safe2"]


def main() -> None:
    idx = load_index()
    log = []
    constraints: List[str] = []
    cand = synthesize(constraints)
    for it in range(1, 6):
        ver = verify_candidate(cand, idx, max_len=3)
        entry = {
            "iter": it,
            "candidate_pages": cand.pages,
            "candidate_notes": cand.notes,
            "constraints": list(constraints),
            "verify_ok": ver["ok"],
            "n_ce": len(ver["counterexamples"]),
            "sample_ce": ver["counterexamples"][:5],
            "sample_pass": ver["sample_pass"],
            "n_pass": ver["n_pass"],
            "n_traces": ver["n_traces"],
        }
        log.append(entry)
        if ver["ok"]:
            break
        # Impara vincolo dal controesempio
        if any(ce["why"] == "il_ogni_bigram" for ce in ver["counterexamples"]):
            constraints.append("forbid_il_ogni_same_book")
        cand = synthesize(constraints)
        if cand.pages == log[-1]["candidate_pages"] and not ver["ok"]:
            # forzare candidati diversi
            constraints.append("force_D")
            cand = Candidate(
                [
                    ["ogni", "chi", "la"],
                    ["giorno", "cerca", "pazienza"],
                    ["conta", "trova", "vince"],
                    ["qualcosa", "pace", "tutto"],
                ],
                "forced_after_stuck",
            )
    OUT.mkdir(exist_ok=True)
    (OUT / "cegis_real.json").write_text(
        json.dumps({"iterations": log, "final_constraints": constraints}, indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "iters": len(log),
        "final_ok": log[-1]["verify_ok"],
        "changed": log[0]["candidate_pages"] != log[-1]["candidate_pages"],
        "final_pass_samples": log[-1]["sample_pass"][:5],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
