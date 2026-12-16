"""Quattro letture del pilota, tenute separate. Non crea decisioni e non ammette."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[2]
_OLD = _ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva" / "evidence" / "giudizi.json"
_BASE = _ROOT / "Esperimenti" / "alias_b001_02" / "evidence" / "formal_prima.json"


def freeze_baseline() -> None:
    """Conserva i giudizi di prima, una volta sola, prima che il file venga riscritto."""
    if _BASE.is_file() or not _OLD.is_file():
        return
    rows = json.loads(_OLD.read_text(encoding="utf-8"))
    if not rows or "contract_evidence" in rows[0]:
        return
    slim = [
        {"porta": row["porta"], "coordinate": row["coordinate"], "formal": row["formal"]}
        for row in rows
    ]
    _BASE.parent.mkdir(parents=True, exist_ok=True)
    _BASE.write_text(json.dumps(slim, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _baseline() -> dict[tuple, str]:
    freeze_baseline()
    if not _BASE.is_file():
        return {}
    found = {}
    for row in json.loads(_BASE.read_text(encoding="utf-8")):
        found[(row["porta"], tuple(row["coordinate"]))] = row["formal"]
    return found


def shifts(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    previous = _baseline()
    groups = {"fail_to_unknown": [], "pass_to_unknown": [], "fail_to_pass": []}
    for row in rows:
        key = (row["porta"], tuple(row["coordinate"]))
        before = previous.get(key)
        now = row.get("formal")
        item = {"porta": row["porta"], "coordinate": list(row["coordinate"]), "prima": before, "ora": now}
        if before == "FORMAL_FAIL" and now == "FORMAL_UNKNOWN":
            groups["fail_to_unknown"].append(item)
        elif before == "FORMAL_PASS" and now == "FORMAL_UNKNOWN":
            groups["pass_to_unknown"].append(item)
        elif before == "FORMAL_FAIL" and now == "FORMAL_PASS":
            groups["fail_to_pass"].append(item)
    return groups


def _coord(row: dict[str, Any]) -> str:
    return "-".join(str(n) for n in row["coordinate"])


def present(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Testo della diagnostica gia' in Qualita'. Quattro cose, nessuna e' un permesso."""
    machine = Counter(str(row.get("formal") or "") for row in rows)
    contract = Counter(str(row.get("contract_evidence") or "") for row in rows)
    gpt = Counter(str(row.get("editorial_recommendation") or "") for row in rows)
    door_d = [row for row in rows if row.get("porta") == "D"]
    moved = shifts(rows)
    lines = [
        "Quattro letture, tenute separate. Ammesse nel libro: 0.",
        "1. Risultato della macchina: "
        + f"{machine.get('FORMAL_PASS', 0)} forma accettata, "
        + f"{machine.get('FORMAL_FAIL', 0)} rifiuti, "
        + f"{machine.get('FORMAL_UNKNOWN', 0)} casi non decisi.",
        "2. Contratto annotato: "
        + f"{contract.get('ANNOTATED_CONTRACT_PASS', 0)} passaggi annotati. "
        + "Un passaggio annotato non diventa da solo un via libera della macchina.",
        "3. Valutazione GPT: "
        + f"{gpt.get('ACCEPT_PROPOSED', 0)} proposte di accettazione, "
        + f"{gpt.get('REVISE', 0)} proposte di revisione. "
        + "Sono raccomandazioni, non approvazioni umane.",
        "4. Decisione dell'autore: assente. Non e' stata inventata.",
        "La porta D e' da rivedere su tutte e quattro le combinazioni. "
        + "E' una proposta di GPT, non una scelta dell'autore.",
        "Le porte A, B, C ed E sono raccomandazioni di GPT, non approvazioni umane.",
        "Le 16 proposte di accettazione e le 4 revisioni riguardano le 20 combinazioni. "
        + "Sono tutte raccomandazioni di GPT, non la regola del libro e non un'approvazione.",
    ]
    if moved["fail_to_unknown"]:
        lines.append(
            "Segnalazione, non un successo: un vecchio rifiuto e' diventato un caso non deciso. "
            + ", ".join(f"{item['porta']} {_coord(item)}" for item in moved["fail_to_unknown"])
            + "."
        )
    else:
        lines.append("Nessun vecchio rifiuto e' diventato un caso non deciso. Non e' un successo del libro.")
    if moved["pass_to_unknown"]:
        lines.append(
            "Segnalazione, non un successo: la macchina non decide piu' su "
            + ", ".join(f"{item['porta']} {_coord(item)}" for item in moved["pass_to_unknown"])
            + ". La parola cura e' insieme nome e verbo, quindi non e' un errore dimostrato."
        )
    if moved["fail_to_pass"]:
        names = ", ".join(f"{item['porta']} {_coord(item)}" for item in moved["fail_to_pass"])
        lines.append(
            f"{len(moved['fail_to_pass'])} rifiuti di prima ora hanno solo la forma accettata, "
            "perche' il complemento e' riconosciuto come nome: "
            + names
            + ". Il senso resta sconosciuto. Non entrano nel libro."
        )
    for row in rows:
        gpt_label = str(row.get("editorial_recommendation") or "UNKNOWN")
        if gpt_label == "REVISE":
            gpt_label += " (proposta GPT, non approvazione)"
        elif gpt_label == "ACCEPT_PROPOSED":
            gpt_label += " (raccomandazione GPT, non approvazione)"
        lines.append(
            f"{row['porta']} {_coord(row)} · Macchina: {row.get('formal')} · "
            f"Contratto annotato: {row.get('contract_evidence')} · "
            f"Valutazione GPT: {gpt_label} · Decisione autore: assente"
        )
    d_revise = sum(1 for row in door_d if row.get("editorial_recommendation") == "REVISE")
    return {
        "ok": True,
        "production_allowed": False,
        "admitted": 0,
        "counts": {
            "FORMAL_PASS": machine.get("FORMAL_PASS", 0),
            "FORMAL_FAIL": machine.get("FORMAL_FAIL", 0),
            "FORMAL_UNKNOWN": machine.get("FORMAL_UNKNOWN", 0),
        },
        "contract_counts": dict(contract),
        "gpt_counts": dict(gpt),
        "author_decision": "assente",
        "door_d_revise": d_revise,
        "door_d_tuples": len(door_d),
        "shifts": moved,
        "rows": rows,
        "plain": "\n".join(lines),
    }
