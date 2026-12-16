"""Esperimento di controllo GPT: 8 occorrenze, apertura libera, len=3."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from grammar.g1_u01 import verify_text  # noqa: E402

# Pagina1: la | Pagina2: 5 nomi | Pagina3: 2 verbi
FORMS = ["la", "paura", "memoria", "distanza", "quiete", "ferita", "cambia", "nasce"]
# 10 obiettivi GPT-like (adattati al dominio U01 dove possibile)
TARGETS = [
    "la paura cambia",
    "la memoria nasce",
    "la distanza cambia",
    "la quiete nasce",
    "la ferita cambia",
    "la paura nasce",
    "la memoria cambia",
    "la distanza nasce",
    "la quiete cambia",
    "la ferita nasce",
]


def main() -> int:
    n = 0
    acc = 0
    target_hits = 0
    accepted = []
    deadish = []
    for perm in itertools.permutations(range(len(FORMS)), 3):
        n += 1
        seq = [FORMS[i] for i in perm]
        surf = " ".join(seq)
        r = verify_text(surf)
        if r.get("status") == "VERIFIED_IN_DOMAIN":
            acc += 1
            accepted.append(surf)
            if surf in TARGETS:
                target_hits += 1
        else:
            # prefisso di len3 non chiuso: con P3 puo' essere ancora estendibile
            pass
    # prefissi irrecuperabili: dopo 3 forme, se non chiuso e rimanenti non possono completare a pattern noto
    # esempio: tre nomi → DEAD se nessun verbo resta? qui restano 5 forme
    # Controesempio strutturale: se si consumano entrambi i verbi in posizioni non chiudenti
    # es. cambia nasce la — non chiuso; restano solo nomi+la → difficile chiudere SVO dall'inizio
    cex = []
    for a, b in itertools.permutations(["cambia", "nasce"], 2):
        prefix = [a, b, "la"]
        if verify_text(" ".join(prefix)).get("status") != "VERIFIED_IN_DOMAIN":
            # remaining only nouns — no DET N V starting from prefix
            cex.append({"prefix": prefix, "note": "verbi esauriti in testa; prefisso non CLOSED"})

    report = {
        "forms": FORMS,
        "n_forms": len(FORMS),
        "len3_sequences": n,
        "expected_336": 8 * 7 * 6,
        "len3_accepted_g1_u01": acc,
        "len3_not_accepted": n - acc,
        "target_hits_among_accepted": target_hits,
        "targets": TARGETS,
        "accepted_sample": accepted[:30],
        "structural_counterexamples": cex,
        "note": "Conteggi combinatori: P(8,3)=336. Esiti linguistici dipendono da G1 U01.",
    }
    out = ROOT / "results" / "CONTROL_GPT.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("len3_sequences", "expected_336", "len3_accepted_g1_u01", "target_hits_among_accepted")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
