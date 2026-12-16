"""Diagnosi linguistica MODEL_025: non promuovere probe a G0-G3 completo."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import TAGS, closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.prove_scale_025 import build_L  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"

GPT_TRUE = [
    ["respira", "forse", "sempre"],
    ["quiete", "respira", "oggi"],
    ["nasce", "giudizio", "forse"],
    ["puo", "respirare", "oggi"],
    ["lento", "lento", "ascolta"],
    ["piano", "lento", "ora", "ancora", "sempre", "forse", "ascolta"],
]

GPT_CLOSED_ABSENT_L = [
    ["ancora", "ancora", "ascolta"],
    ["sempre", "sempre", "ascolta"],
    ["oggi", "sempre", "ora", "qui", "ascolta"],
]


def why_true(seq: list[str]) -> dict:
    """Motivo strutturale dell'accettazione (regole del predicato), non blacklist."""
    gated = editorial_gate(closed_expand, 3)
    st = gated(seq)
    n = len(seq)
    roles = [TAGS["forms"].get(f, {}).get("roles") for f in seq]
    reason = []
    imps = sum(1 for r in roles if r and "IMP" in r)
    advs = sum(1 for r in roles if r and any(x.startswith("ADV_") for x in r))
    if n == 3 and imps == 1 and advs == 2:
        reason.append("R_IMP_2ADV_or_dup")
    if n >= 5 and imps == 1 and seq and "IMP" in (TAGS["forms"].get(seq[-1], {}).get("roles") or []):
        reason.append("R_IMP_kADV_END_trail")
    if n == 3 and seq[0] == seq[1]:
        reason.append("R_ADV_DUP_IMP_candidate")
    if any("MOD" in (r or []) for r in roles):
        reason.append("R_MOD_INF_ADV_candidate")
    if any("N_ABS" in (r or []) for r in roles) and imps:
        reason.append("R_N_IMP_ADV_or_NOM")
    # ortografia
    ortho = []
    if "puo" in seq:
        ortho.append("surface 'puo' lacks accent; Italian standard 'può'")
    return {
        "seq": seq,
        "status": st,
        "roles": roles,
        "structural_reasons": reason,
        "orthography_notes": ortho,
        "interpret_is_not_G0_G3": True,
    }


def l_completeness() -> dict:
    L, forms = build_L()
    gated = editorial_gate(closed_expand, 3)
    missing = []
    for seq in GPT_CLOSED_ABSENT_L:
        surf = " ".join(seq)
        closed = gated(seq) == TRUE
        in_L = surf in L
        missing.append({"seq": seq, "CLOSED": closed, "in_L": in_L, "gap": closed and not in_L})
    return {
        "L_n": len(L),
        "forms_n": len(forms),
        "status": "L_SOUND_SUBSET",
        "not": ["L_EXACT_WITHIN_H", "L_COMPLETE_PRED"],
        "gaps_closed_absent_L": missing,
        "note": (
            "build_L usa pool mirati: SAT su L e' sound per il modello; "
            "UNSAT su L non prova impossibilita nel predicato completo."
        ),
    }


def property_gaps() -> dict:
    return {
        "ortografia": "FORM 'puo' non 'può' — registro stampabile ridotto, non certificato ortografico",
        "letture": "TAGS.roles != LexDB READINGS/SENSES completi",
        "valenze": "assenti frame valenziali ricchi",
        "accordi": "non modellati",
        "scope_avverbiali": "solo tipi ADV_* distinti, non scope semantico pieno",
        "compatibilita_semantiche": "probe strutturale, non G2",
        "ordine": "regole posizionali parziali",
        "registro": "marcato contemplativo senza giudice editoriale",
        "interpretazione": "closed_expand -> TRUE/FALSE; interpret() non e' G0-G3",
        "G0_G3_FORMALLY_VALIDATED": False,
        "MODEL_VALIDATED": "PARTIAL_PROBE_025",
    }


def main() -> int:
    rows = [why_true(s) for s in GPT_TRUE]
    report = {
        "accepted_sample_reasons": rows,
        "L": l_completeness(),
        "property_gaps": property_gaps(),
        "clique11_note": "Non mantenere artificialmente clique 11; regressione giustificata e' valida",
        "EDITORIALLY_APPROVED": False,
        "LOCK": False,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "LING_DIAGNOSIS_027.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "true_n": len(rows),
        "all_true": all(r["status"] == TRUE for r in rows),
        "L_status": report["L"]["status"],
        "gaps": sum(1 for g in report["L"]["gaps_closed_absent_L"] if g["gap"]),
        "G0_G3": False,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
