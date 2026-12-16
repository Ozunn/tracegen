"""Record fonte U01-S08 con span minimo e ponte interpretativo."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    full = "La sua mente si placa internamente, si stabilizza, si raccoglie, e si concentra."
    core_span = "La sua mente si placa internamente"
    start = full.find(core_span)
    end = start + len(core_span)
    record = {
        "source_id": "U01-S08",
        "locator": "mn20:3.3",
        "text_full": full,
        "span_min": core_span,
        "span_offsets": {"start": start, "end": end},
        "context": full,
        "kind": "SOURCE_CONCEPT_EXTRACT",
        "SOURCE_CORE": {
            "natural": "La mente passa verso uno stato di quiete interiore.",
            "formal": "BECOME_CALM(MIND) & INTERIOR(MIND)",
        },
        "EDITORIAL_REFORMULATION": {
            "natural": "L'emergere della quiete interiore.",
            "formal": "AT(INSIDE, ARISE(QUIET))",
            "bridge": {
                "type": "METAPHORIC_TRANSPOSITION",
                "not": "LOGICAL_EQUIVALENCE",
                "preserved": [
                    "passaggio_a_stato_di_quiete",
                    "carattere_interiore",
                ],
                "perspective_shift": "da_processo_della_mente_a_emergere_della_quiete_come_stato",
                "implicit": ["mente_come_luogo_della_quiete"],
                "excluded": [
                    "si_placa_clitico",
                    "si_stabilizza",
                    "si_raccoglie",
                    "si_concentra",
                    "catena_completa_dei_quattro_verbi",
                ],
                "inside_constraint": "INSIDE solo con loc_domain=mental_interior (non spazio fisico generico)",
            },
        },
        "editorial_status": "PENDING_GPT",
        "hypothesis_supervisor": "Emergere della quiete interiore — pertinente, non ancora approvazione di tutte le formulazioni",
    }
    (ROOT / "results" / "SOURCE_SPAN_S08.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # merge into SOURCE_K0
    sk = {
        "version": "k0.4",
        "historic_kernel": {"forms": ["tutto", "cambia", "oggi"], "status": "MATHEMATICAL_KERNEL_ONLY"},
        "authentic": record,
        "LEVEL_C_policy": "SOURCE_CONCEPT_EXTRACT ammissibile se autonomo, fedele, documentato e approvato; != PARTIAL_THEME_ONLY",
    }
    (ROOT / "results" / "SOURCE_K0.json").write_text(json.dumps(sk, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "results" / "SOURCE_TO_BOOK_REPORT.md").write_text(
        f"# SOURCE_TO_BOOK K0.4\n\nSpan minimo: `{core_span}` [{start}:{end}]\n\n"
        f"SOURCE_CORE: {record['SOURCE_CORE']['formal']}\n\n"
        f"REFORMULATION: {record['EDITORIAL_REFORMULATION']['formal']}\n\n"
        f"Ponte: {record['EDITORIAL_REFORMULATION']['bridge']['type']} (non equivalenza logica)\n\n"
        f"Stato editoriale: PENDING_GPT\n",
        encoding="utf-8",
    )
    print(json.dumps({"span": core_span, "offsets": [start, end], "bridge": "METAPHORIC_TRANSPOSITION"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
