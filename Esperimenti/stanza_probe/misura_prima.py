"""Osserva il sistema attuale. Non importa Stanza e non conta ancora il dopo."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services import oracle_porte_context as Ctx
from studio.services import oracle_porte_revd as Revd
from studio.services import oracle_porte_revf as Revf
from studio.services import oracle_porte_revf_check as RevfCheck
from studio.services import oracle_porte_verify as V

HERE = Path(__file__).resolve().parent
SEEDS = ROOT / "Esperimenti" / "oracolo_24" / "semi_libreria.jsonl"
COUNTER = ROOT / "Esperimenti" / "oracolo_porte" / "staging_revd" / "controesempi.jsonl"
WEAK = (
    "La pazienza richiede una distanza.",
    "Il silenzio richiede una distanza.",
    "La cura richiede una distanza.",
    "L'attenzione richiede una distanza.",
    "Se la scelta pesa, cerca il silenzio.",
    "Prima di rispondere, cerca il silenzio.",
    "Nel bisogno, cerca il silenzio.",
    "Quando il passo è incerto, cerca il silenzio.",
)


def _rows(path: Path) -> list[dict]:
    found = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            found.append(json.loads(line))
    return found


def _kind(reason: str, expected: str) -> str:
    text = reason.casefold()
    if expected == "SEMANTIC_FAIL_OR_REVIEW":
        return "semantic"
    if expected == "FORMAL_FAIL_OR_UNKNOWN":
        return "fail_or_unknown"
    if "accordo" in text:
        return "accordo"
    if "due frasi" in text:
        return "due_frasi"
    if "modale" in text:
        return "modale"
    if "oggetto" in text:
        return "oggetto"
    return "formal_fail"


def _candidates(text: str) -> list[str]:
    """Una lettura di nome non cancella il verbo finito."""
    from studio.services.metro_clause import finite_candidates

    return finite_candidates(text, drop_if_nominal=False)


def _seed(row: dict) -> dict:
    text = str(row.get("text") or "")
    parts = [str(part) for part in row.get("parts") or []]
    return {
        "id": row.get("id"),
        "text": text,
        "parts": parts,
        "functions": [str(Ctx.analyze(part).get("function") or "") for part in parts],
        "whole_function": str(Ctx.analyze(text).get("function") or ""),
        "candidates": _candidates(text),
    }


def _counter() -> list[dict]:
    found = []
    for index, row in enumerate(_rows(COUNTER), start=1):
        parts = [str(part) for part in row["parts"]]
        judged = V.judge(parts[0], parts[1], parts[2], str(row.get("structure") or ""))
        found.append({
            "id": f"jsonl-{index}",
            "kind": _kind(str(row.get("reason") or ""), str(row.get("expected") or "")),
            "expected": row.get("expected"),
            "reason": row.get("reason"),
            "text": " ".join(parts),
            "parts": parts,
            "formal": judged["formal"],
            "reasons": judged["formal_reasons"],
            "admitted": judged["formal"] == "FORMAL_PASS",
            "tpas_patterns": judged["tpas_patterns"],
        })
    silence = Revd.judge_door("Nel silenzio,", "il pensiero", "rivela.", "B")
    found.append({
        "id": "silenzio",
        "kind": "oggetto",
        "expected": "FORMAL_FAIL",
        "reason": "handover REV.D / REV.E: non passa, manca l'oggetto",
        "text": "Nel silenzio, il pensiero rivela.",
        "parts": ["Nel silenzio,", "il pensiero", "rivela."],
        "formal": silence["formal"],
        "reasons": silence.get("formal_reasons"),
        "admitted": silence["formal"] == "FORMAL_PASS",
        "tpas_patterns": silence.get("tpas_patterns"),
    })
    for index, parts in enumerate(RevfCheck._COUNTER):
        judged = Revf.judge_texts(*parts)
        found.append({
            "id": f"revf-{index}",
            "kind": "ruolo",
            "expected": "FORMAL_FAIL",
            "reason": "scambio di ruolo REV.F",
            "text": " ".join(parts),
            "parts": list(parts),
            "formal": judged["formal"],
            "reasons": judged["formal_reasons"],
            "admitted": bool(judged["admitted"]),
            "tpas_patterns": judged.get("tpas_patterns"),
        })
    return found


def _weak() -> list[dict]:
    return [{
        "id": f"debole-{index}",
        "kind": "debole",
        "text": text,
        "whole_function": str(Ctx.analyze(text).get("function") or ""),
    } for index, text in enumerate(WEAK)]


def main() -> None:
    payload = {
        "seeds": [_seed(row) for row in _rows(SEEDS)],
        "counter": _counter(),
        "weak": _weak(),
    }
    out = HERE / "prima.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"semi={len(payload['seeds'])} contro={len(payload['counter'])} deboli={len(payload['weak'])}")


if __name__ == "__main__":
    main()
