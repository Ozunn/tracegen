"""Ponte diagnostico B001.01. Non approva, non scrive il progetto, non chiude il libro."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

LOT = "alias_b001_01"
_ROOT = Path(__file__).resolve().parents[2]
PACK = _ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva"
PILOT = PACK / "data" / "pilot.json"
INCOMING = PACK / "replay" / "incoming" / "alias_output.jsonl"
EVIDENCE = PACK / "evidence"
_CACHE: dict[str, Any] = {"pilot": None, "ids": None}


def pilot() -> dict[str, Any]:
    if _CACHE["pilot"] is None:
        _CACHE["pilot"] = json.loads(PILOT.read_text(encoding="utf-8"))
    return _CACHE["pilot"]


def original_ids() -> set[str]:
    if _CACHE["ids"] is None:
        _CACHE["ids"] = {str(row.get("id") or "") for row in pilot().get("originals") or []}
    return set(_CACHE["ids"])


def _families() -> dict[str, list[list[str]]]:
    found = {}
    for family in pilot().get("families") or []:
        found[str(family.get("letter") or "")] = family.get("banks") or [[], [], []]
    return found


def _pieces(row: dict[str, Any]) -> tuple[str, str, str]:
    banks = _families()[str(row.get("door") or "")]
    coords = [int(n) for n in (row.get("coordinates") or [1, 1, 1])]
    return tuple(str(banks[i][coords[i] - 1]) for i in range(3))  # type: ignore[return-value]


def compare_originals() -> list[dict[str, Any]]:
    """Sola lettura: id, testo e impronta contro staging vivo e jsonl del plico."""
    from studio.services.project_store import load_project

    source = {}
    for line in INCOMING.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            source[str(row.get("id") or "")] = row
    staged = {}
    proj = load_project()
    for row in proj.get("phrases") or []:
        if isinstance(row, dict) and row.get("staging_lot") == LOT:
            staged[str(row.get("external_id") or "")] = row
    bad = []
    for row in pilot().get("originals") or []:
        ident = str(row.get("id") or "")
        problems = []
        inc = source.get(ident)
        live = staged.get(ident)
        if inc is None:
            problems.append("manca nel jsonl")
        else:
            if row.get("text") != inc.get("text"):
                problems.append("testo diverso dal jsonl")
            if row.get("text_sha256") != inc.get("text_sha256"):
                problems.append("impronta diversa dal jsonl")
        if live is None:
            problems.append("manca nello staging vivo")
        else:
            if row.get("text") != live.get("text"):
                problems.append("testo diverso dallo staging")
            if row.get("text_sha256") != live.get("text_sha256"):
                problems.append("impronta diversa dallo staging")
            if live.get("id") != row.get("phrase_id"):
                problems.append("id diverso nello staging")
        if problems:
            bad.append({"id": ident, "problemi": problems})
    return bad


def _sense(circle: str) -> str:
    from studio.services.oracle_porte_verify import _infinitive

    if _infinitive(circle):
        return "Il senso resta sconosciuto: nel complemento c'è un verbo non finito."
    return (
        "Il senso resta sconosciuto: la parola che chiude il complemento "
        "non ha un tipo nel lessico del giudice."
    )


def explain(verdict: dict[str, Any], pieces: tuple[str, str, str]) -> str:
    formal = str(verdict.get("formal") or "")
    semantic = str(verdict.get("semantic") or "")
    reasons = [str(item) for item in (verdict.get("formal_reasons") or [])]
    unknown = [str(item) for item in (verdict.get("unknown_reasons") or [])]
    lemma = str(verdict.get("lemma") or "")
    _square, triangle, circle = pieces
    parts: list[str] = []
    if formal == "FORMAL_FAIL":
        if "reggenza" in reasons:
            name = f"«{lemma}»" if lemma else "centrale"
            parts.append(f"FAIL: il verbo {name} non regge questo complemento.")
        else:
            parts.append("FAIL: " + ", ".join(reasons or ["forma rifiutata"]) + ".")
    elif formal == "FORMAL_UNKNOWN":
        if "verbo" in unknown:
            parts.append(
                f"UNKNOWN: il pezzo centrale «{triangle}» non è un verbo finito, "
                "quindi la struttura soggetto-verbo-complemento non copre il caso."
            )
        elif "scheda" in unknown:
            name = f"«{lemma}»" if lemma else "di questo verbo"
            parts.append(f"UNKNOWN: manca la scheda del verbo {name}.")
        elif "accordo" in unknown:
            parts.append("UNKNOWN: non si sa se soggetto e verbo concordano.")
        else:
            parts.append("UNKNOWN: " + ", ".join(unknown or ["caso non coperto"]) + ".")
    else:
        parts.append("La forma soggetto-verbo-complemento è accettata.")
    if semantic == "SEMANTIC_UNKNOWN":
        parts.append(_sense(circle))
    elif semantic == "SEMANTIC_FAIL":
        parts.append("Il senso è rifiutato.")
    elif semantic != "SEMANTIC_PASS":
        parts.append("Il senso non è un PASS.")
    parts.append("Non entra nel libro.")
    return " ".join(parts)


def judgments() -> list[dict[str, Any]]:
    from studio.services.oracle_porte_verify import judge
    from studio.services.porte_contract_evidence import audit

    evidence = json.loads((PACK / "data" / "contract_evidence.json").read_text(encoding="utf-8"))
    reviewed = audit(pilot(), evidence)["rows"]
    rows = []
    for item in reviewed:
        pieces = _pieces({"door": item["porta"], "coordinates": item["coordinate"]})
        if item["contract_frame"] == "NP_V_OBJ":
            verdict = judge(*pieces, "N")
        else:
            # The legacy machine judge has no suitable frame; never force N.
            verdict = {"formal": "FORMAL_UNKNOWN", "semantic": "SEMANTIC_UNKNOWN",
                       "unknown_reasons": ["frame_non_coperto_dal_motore"]}
        rows.append({**item, "formal": verdict.get("formal", "FORMAL_UNKNOWN"),
                     "semantic": "SEMANTIC_UNKNOWN", "semantic_modeled": verdict.get("semantic"),
                     "reasons": verdict.get("formal_reasons", []),
                     "unknown": verdict.get("unknown_reasons", []),
                     "struttura": item["contract_frame"], "lemma": verdict.get("lemma", ""),
                     "spiegazione": ("Motore: " + verdict.get("formal", "FORMAL_UNKNOWN")
                                     + " | Contratto annotato: " + item["contract_evidence"]
                                     + " | Revisione GPT: " + item["editorial_recommendation"]
                                     + " | " + item["review_reason"]
                                     + " | Decisione autore e diritti separati. Non ammessa."),
                     "printable": False, "production_allowed": False})
    return rows


def mark_library_row(row: dict[str, Any], source: dict[str, Any]) -> None:
    if str(source.get("external_id") or "") not in original_ids():
        return
    row["diagnostic_preview"] = True
    row["exclusion_plain"] = "in attesa, fuori dal libro. Anteprima diagnostica, non ammessa."
    row["human_approved"] = False
    row["productive"] = False


def library_banner(rows: list[dict[str, Any]]) -> str:
    marked = [row for row in rows if row.get("diagnostic_preview")]
    if not marked:
        return ""
    return (
        f"I {len(marked)} originali del pilota restano in attesa. "
        "C'è un'anteprima diagnostica. Ammesse: 0."
    )


def split_bank_rows(query: str) -> list[dict[str, Any]]:
    needle = (query or "").casefold()
    if "alias_b001" not in needle and "diagnos" not in needle:
        return []
    roles = ("prima traccia", "seconda traccia", "ultima traccia")
    out = []
    for family in pilot().get("families") or []:
        banks = family.get("banks") or [[], [], []]
        if not any(banks):
            continue
        letter = str(family.get("letter") or "")
        tokens = []
        for pos, (role, bank) in enumerate(zip(roles, banks)):
            shown = " | ".join(str(part) for part in bank) or "(vuota)"
            tokens.append({"form": f"{role}: {shown}", "role": "proposta", "pos": pos})
        out.append({
            "id": "diag-" + letter,
            "n": letter,
            "alias": f"Porta {letter} · taglio proposto, non verificato",
            "original": "",
            "alias_status": "candidato",
            "tokens": tokens,
            "staging_note": (
                "Taglio proposto delle tre banche. "
                "Non è un taglio verificato e non entra nel pool del libro."
            ),
            "review_label": "Proposta diagnostica, non verificata",
            "proposal_complete": False,
            "contract_verified": False,
            "needs_review": True,
            "preview_state": "candidato",
            "proposal_ok": False,
            "production_allowed": False,
        })
    return out


def _coord_text(letter: str) -> str:
    found = []
    for row in pilot().get("tuples") or []:
        if row.get("door") != letter:
            continue
        coords = "-".join(str(n) for n in (row.get("coordinates") or []))
        found.append(coords)
    return ", ".join(found)


def mix_view() -> dict[str, Any]:
    doors = []
    empty = []
    lines = [
        "Anteprima diagnostica. Mescola non è stato premuto. Ammesse: 0.",
    ]
    for family in pilot().get("families") or []:
        letter = str(family.get("letter") or "")
        banks = family.get("banks") or [[], [], []]
        populated = any(banks)
        doors.append({
            "letter": letter,
            "counts": [len(bank) for bank in banks],
            "coordinates": _coord_text(letter) if populated else "",
            "empty": not populated,
            "state": "diagnostica" if populated else "diagnostica vuota",
            "production_allowed": False,
        })
        if populated:
            lines.append(f"Porta {letter}: coordinate {_coord_text(letter)}. Diagnostica.")
        else:
            empty.append(letter)
    lines.append("Porte vuote, diagnostiche: " + ", ".join(empty) + ".")
    return {
        "ok": True,
        "production_allowed": False,
        "admitted": 0,
        "populated": 5,
        "empty": len(empty),
        "doors": doors,
        "plain": "\n".join(lines),
    }


def quality_view() -> dict[str, Any]:
    from studio.services.alias_b001_quality_layers import present

    return present(judgments())


def formal_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    counts = {"FORMAL_PASS": 0, "FORMAL_FAIL": 0, "FORMAL_UNKNOWN": 0}
    for row in rows:
        key = str(row.get("formal") or "")
        counts[key] = counts.get(key, 0) + 1
    return counts
