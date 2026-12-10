"""Enumerazione strutturale indipendente; nessuna NLP o certificazione semantica."""
from itertools import product
import json
from pathlib import Path

A = ["respira rallenta riposa cammina", "ascolta osserva rifletti medita",
     "sorridi sogna spera immagina", "perdonati accettati rispettati fidati",
     "sperimenta esplora improvvisa osa", "ricomincia evolvi cresci riparti"]
B = ["viviamo cambiamo cresciamo camminiamo", "oggi talvolta spesso raramente",
     "sbagliamo impariamo sogniamo esitiamo", "insieme silenziosamente lentamente liberamente",
     "ripartiamo ricominciamo maturiamo resistiamo", "ancora finalmente comunque adesso"]


def enumerate_paths(banks, lengths):
    n = len(banks)
    for k in lengths:
        for start in range(n):
            for d in (1, -1) if k > 1 else (1,):
                ids = tuple((start + d * j) % n for j in range(k))
                for words in product(*(banks[i] for i in ids)):
                    yield ids, words


def run(raw, lengths, alternating=False):
    banks = [p.split() for p in raw]
    seq = set()
    count = errors = 0
    for ids, words in enumerate_paths(banks, lengths):
        count += 1
        seq.add(words)
        if len(set(ids)) != len(ids):
            errors += 1
        if alternating and (len(ids) % 2 or any(a % 2 == b % 2 for a, b in zip(ids, ids[1:]))):
            errors += 1
    expected = sum(len(banks) * (1 if k == 1 else 2) * 4**k for k in lengths)
    missing = sum(tuple(reversed(s)) not in seq for s in seq)
    assert count == expected and not errors and not missing
    return {"paths": count, "unique_word_sequences": len(seq), "missing_reverse": missing,
            "structural_errors": errors, "lengths": list(lengths), "words_per_page": 4,
            "semantic_validation": "NOT TESTED", "banks": banks}


def main():
    result = {"A": run(A, range(1, 7)), "B_even_only": run(B, (2, 4, 6), True),
              "B_strict_single_word_counterexample": "oggi",
              "C_start_center_counterexample": "significa",
              "scope": "Membership, counts, reversal, and page parity only; lexical types assumed."}
    target = Path(__file__).with_name("results.json")
    target.write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps({k: {a:b for a,b in v.items() if a != "banks"} if isinstance(v,dict) else v for k,v in result.items()}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
