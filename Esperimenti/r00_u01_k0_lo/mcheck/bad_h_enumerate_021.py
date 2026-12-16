"""Enumerazione integrale BAD_H H=4 su alfabeto 019 (10^4)."""
from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import TAGS, closed_imp  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import TRUE, UNKNOWN  # noqa: E402


def count_vector(seq, alphabet):
    c = Counter(seq)
    return tuple(c.get(a, 0) for a in alphabet)


def main() -> int:
    alphabet = sorted(TAGS["forms"].keys())
    assert len(alphabet) == 10
    H = 4
    gated = editorial_gate(closed_imp, 3)
    bad = []
    unk = 0
    for seq in itertools.product(alphabet, repeat=H):
        seq = list(seq)
        saw_unk = False
        closed = False
        for k in range(1, H + 1):
            st = gated(seq[:k])
            if st == TRUE:
                closed = True
                break
            if st == UNKNOWN:
                saw_unk = True
        if closed:
            continue
        if saw_unk:
            unk += 1
        else:
            bad.append(count_vector(seq, alphabet))
    bad_vecs = set(bad)
    # N=4 multisets vs bad vectors
    from mcheck.fix_019_metrics import multisets, occs
    ms = multisets(alphabet, 4)
    sat = 0
    nonsat = 0
    for m in ms:
        forms = list(m)
        e = enumerate_p3(occs(forms), gated, 3)
        if e["M4_status"] == "M4_TRUE":
            sat += 1
        else:
            nonsat += 1
            # must be blocked: vector realizable as some BAD
    report = {
        "alphabet_n": 10,
        "sequences_H4": 10 ** 4,
        "BAD_H": len(bad),
        "distinct_bad_vectors": len(bad_vecs),
        "UNKNOWN": unk,
        "multisets_N4": len(ms),
        "sat_N4": sat,
        "nonsat_N4": nonsat,
        "gpt_match": (
            len(bad) == 7216
            and len(bad_vecs) == 691
            and unk == 0
            and len(ms) == 715
            and sat == 24
            and nonsat == 691
        ),
        "note": "nonsat_N4 == distinct_bad_vectors (GPT)",
    }
    # save vectors for constraints
    (ROOT / "results" / "BAD_H_VECTORS_021.json").write_text(
        json.dumps({"alphabet": alphabet, "vectors": [list(v) for v in sorted(bad_vecs)]}, indent=2) + "\n",
        encoding="utf-8",
    )
    (ROOT / "results" / "BAD_H_ENUM_021.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["gpt_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
