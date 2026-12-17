"""Sceglie il lotto 018 gia' misurato. Le porte T e Z non ricevono nulla. Non pubblica."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from scale17_solve import ROLES, _fit_cap, conflicts, exact, greedy, repair
from scale17_walk import KIND
from studio.services.scale_measures import _tokens

HERE = Path(__file__).resolve().parent


def main() -> int:
    eligible = json.loads((HERE / "evidence" / "P018_ELIGIBLE.json").read_text(encoding="utf-8"))
    families = json.loads((ROOT / "Esperimenti/tg_scale_20/job/families.json").read_text(encoding="utf-8"))
    banks_of = {door["letter"]: [[text for text in bank if text] for bank in door["banks"]] for door in families}
    notes, chosen = [], []
    for letter, banks in banks_of.items():
        if letter in {"T", "Z"}:
            continue
        rows = [row for row in eligible if row["door"] == letter]
        if not rows:
            continue
        kind = KIND[letter]
        order = ROLES[kind]
        groups = {role: [row for row in rows if row["role"] == role] for role in order}
        sense = json.loads((HERE / "_incoming" / "CASSELLARI" / f"{letter}.json").read_text(encoding="utf-8"))["sense_id"]
        pairs, triples, judged = conflicts(kind, sense, order, banks, groups)
        banned = {(min(a, b), max(a, b)) for a, b in pairs}
        gaps, caps = {}, {}
        for index, role in enumerate(order):
            words = len([tok for text in banks[index] for tok in _tokens(text)])
            gaps[role] = max(0, 300 - words)
            caps[role] = _fit_cap(banks[index], groups[role]) if groups[role] else 0
        first = greedy(rows, banned, set(triples), gaps, caps)
        second = repair(rows, list(first), banned, set(triples), gaps, caps)
        third, status = exact(rows, pairs, triples, gaps, caps)
        sets = [{row["id"] for row in group} for group in (first, second, third)]
        notes.append({"door": letter, "eligible": len(rows), "pairs": len(pairs), "triples": len(triples), "judged": judged, "status": status, "same_set": sets[0] == sets[1] == sets[2], "sizes": [len(group) for group in (first, second, third)]})
        chosen.extend(third if status == "OPTIMAL" else first)
        print(letter, status, len(pairs), len(triples), [len(group) for group in (first, second, third)], flush=True)
    payload = {
        "method": "cp-sat" if notes and all(row["status"] == "OPTIMAL" and row["same_set"] for row in notes) else "mixed",
        "selected": len(chosen), "words": sum(row["words"] for row in chosen), "frozen": ["T", "Z"],
        "q_center": "P018-Q-V001 non entra: tregua non e' una reggenza dimostrata. Nessuna modifica grammaticale.",
        "history_screen": json.loads((HERE / "evidence" / "STORICO_SCHERMO.json").read_text(encoding="utf-8")),
        "history_note": "6100 inventariati. 1000 con struttura dichiarata provati su un solo incrocio. 5100 senza struttura non assegnati: sarebbe forzare la testa lessicale. Nessun taglio storico entra in questa anteprima.",
        "doors": notes,
    }
    (HERE / "evidence" / "SOLVER_NOTE.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (HERE / "evidence" / "SELECTED.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"selected": len(chosen), "words": payload["words"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
