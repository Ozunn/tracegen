"""Chiede il materiale che manca. Non inventa le frasi."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_OUT = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "richiesta_mix.jsonl"


def write_mix_request(measured: dict[str, Any], path: Path | None = None) -> dict[str, Any]:
    repeated = str(measured.get("repeated") or "")
    origins = " e ".join(measured.get("origins") or [])
    rows = [
        {
            "porta": measured.get("door") or "",
            "contract_id": "MIX-RIPETIZIONE",
            "requested_quota": 0,
            "quota_meaning": "non serve un'altra copia di questo pezzo",
            "current_admitted": 0,
            "forbidden_nuclei": repeated,
            "negative_examples": [repeated],
            "negative_reason": (
                f"«{repeated}» è già in due pensieri, famiglie {origins}. "
                "Stanno nella stessa porta. Non toglierne nessuno e non copiarlo."
            ),
            "unknown_is_pass": False,
            "artificial": False,
            "approved": False,
        },
        {
            "porta": "",
            "contract_id": "MIX-FORMA",
            "requested_quota": 0,
            "quota_meaning": "servono proprietà dei pezzi, non sinonimi",
            "current_admitted": 0,
            "form_deficit": (
                f"Sconosciuti: {measured.get('unknown', 0)}. "
                f"Spezzati: {measured.get('broken', 0)}. "
                f"Ambigui: {measured.get('ambiguous', 0)}."
            ),
            "alternate_same_text": int(measured.get("usable") or 0),
            "alternate_applied": int(measured.get("applied") or 0),
            "no_verb": int(measured.get("no_verb") or 0),
            "verb_at_end": int(measured.get("verb_at_end") or 0),
            "shared_split_forbidden": int(measured.get("shared_blocked") or 0),
            "negative_examples": ["un sinonimo per far tornare il conto", "una frase nuova al posto di un altro taglio"],
            "negative_reason": (
                "la forma mancante non si sostituisce con una variante. "
                f"{int(measured.get('usable') or 0)} frasi hanno un altro taglio con lo stesso testo: "
                "entrano nella proposta e le schede non si riscrivono. "
                f"{int(measured.get('shared_blocked') or 0)} tagli spezzerebbero il pezzo ripetuto. "
                f"{int(measured.get('verb_at_end') or 0)} hanno il verbo in fondo: non è un buco. "
                f"Senza un verbo riconosciuto: {int(measured.get('no_verb') or 0)}."
                + (
                    f" «{measured.get('verb_object')}» si scrive uguale. {measured.get('noun_spoken')} è il nome. {measured.get('verb_spoken')} è il verbo. Qui si legge {measured.get('verb_spoken')}. "
                    f"«ancora» si scrive uguale. {measured.get('ancora_noun')} è il nome. {measured.get('ancora_adv')} vuol dire di nuovo. Qui si legge {measured.get('ancora_adv')}. Non è un via libera."
                    if measured.get("verb_object") else ""
                )
            ),
            "unknown_is_pass": False,
            "artificial": False,
            "approved": False,
        },
        {
            "porta": "",
            "contract_id": "MIX-DENSITA",
            "requested_quota": 12,
            "quota_meaning": "idee nuove, non parole per arrivare a 300",
            "current_admitted": 0,
            "word_deficit": (
                f"Parole in tutto: {measured.get('words', 0)}. "
                f"Diverse: {measured.get('distinct', 0)}. "
                "L'obiettivo resta circa 300 parole e circa 300 forme a pagina, per 72 pagine."
            ),
            "negative_examples": ["un avverbio o un aggettivo aggiunto per allungare"],
            "negative_reason": "non si riempie la pagina e non si toglie un consiglio per forzare il 20%",
            "mixed_intent_not_counted": measured.get("mixed_intent", 0),
            "advice_kept": measured.get("advice", 0),
            "unknown_is_pass": False,
            "artificial": False,
            "approved": False,
        },
    ]
    target = path or _OUT
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    return {"rows": len(rows), "removed": 0, "artificial": False, "path": str(target)}
