"""Prova i 44 centri sulla copia gia' ripulita dai difetti documentati. Non pubblica."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_22"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_23"))

from ortools.sat.python import cp_model
from scale17_walk import KIND
from scale22_common import canon, cause, close, good, thoughts, words
from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit

HERE = Path(__file__).resolve().parent
DOORS = ("P", "Q", "C", "F", "M")
ROLE = 1


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _apply(families: list) -> list:
    removal = _load(HERE / "evidence" / "QUARANTENA_PROPOSTA.json")["items"]
    banned = {(row["door"], row["role_index"], canon(row["text"])) for row in removal}
    copied = json.loads(json.dumps(families))
    for door in copied:
        for index, bank in enumerate(door["banks"]):
            door["banks"][index] = [text for text in bank if (door["letter"], index, canon(text)) not in banned]
    return copied


def _candidates() -> list[dict]:
    rows = []
    for letter in DOORS:
        pack = _load(HERE / "_incoming" / "CASSELLARI" / f"{letter}.json")
        for role, bank in pack["banks"].items():
            if role != "predicate" and bank:
                raise RuntimeError("il pacchetto porta una colonna non prevista: " + letter + " " + role)
            for row in bank:
                rows.append({"id": row["id"], "door": letter, "text": row["text"], "principio": row.get("principio") or ""})
    return rows


def _screen(row: dict, banks: list, sense: str, known: set[str], history: set[str]) -> dict:
    text = row["text"]
    kind = KIND[row["door"]]
    if canon(text) in known:
        return {"ok": False, "cause": "duplicato", "counterexample": [text]}
    near = next((old for old in banks[ROLE] if close(text, old)), "")
    if near:
        return {"ok": False, "cause": "variante", "counterexample": [near, text]}
    left, right = banks[0], banks[2]
    for one in left:
        for two in right:
            parts = [one, text, two]
            hit = judge(*parts, kind)
            sentence = canon(" ".join(parts))
            if sentence in history:
                return {"ok": False, "cause": "ricostruzione_di_un_pensiero_intero", "counterexample": parts}
            if not good(hit, sense, kind):
                return {"ok": False, "cause": cause(hit, sense), "counterexample": parts, "formal": hit.get("formal"), "semantic": hit.get("semantic")}
    return {"ok": True, "cause": "", "counterexample": [], "words": words(text)}


def _fit(existing: list[str], rows: list[dict]) -> list[dict]:
    kept = []
    for row in sorted(rows, key=lambda item: words(item["text"])):
        trial = existing + [item["text"] for item in kept] + [row["text"]]
        if text_fit(trial).get("ok") and choice_fit(len(trial)).get("ok"):
            kept.append(row)
    return kept


def _solve(rows: list[dict]) -> dict:
    model = cp_model.CpModel()
    flags = {row["id"]: model.new_bool_var(row["id"]) for row in rows}
    model.maximize(sum(flags[row["id"]] * words(row["text"]) for row in rows))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10
    status = solver.solve(model)
    name = solver.status_name(status)
    chosen = [row["id"] for row in rows if solver.boolean_value(flags[row["id"]])] if name in {"OPTIMAL", "FEASIBLE"} else []
    return {"status": name, "ids": chosen}


def main() -> int:
    source = _load(ROOT / "Esperimenti/tg_scale_22/job/families.json")
    copied = _apply(source)
    frozen = {door["letter"]: door["banks"] for door in source if door["letter"] in {"T", "Z"}}
    if any(door["banks"] != frozen[door["letter"]] for door in copied if door["letter"] in frozen):
        print("T o Z cambiate")
        return 2
    by = {door["letter"]: door["banks"] for door in copied}
    known = {canon(text) for door in copied for bank in door["banks"] for text in bank}
    senses = {letter: judge(by[letter][0][0], by[letter][1][0], by[letter][2][0], KIND[letter]).get("sense_id") or "" for letter in DOORS}
    history = thoughts()
    results = []
    eligible = []
    for row in _candidates():
        outcome = _screen(row, by[row["door"]], senses[row["door"]], known, history)
        results.append({"id": row["id"], "door": row["door"], "text": row["text"], "words": words(row["text"]), **outcome})
        if outcome["ok"]:
            eligible.append(row)
        print(row["id"], outcome["ok"], outcome["cause"], flush=True)
    greedy = []
    repair = []
    for letter in DOORS:
        door_rows = [row for row in eligible if row["door"] == letter]
        greedy.extend(_fit(by[letter][ROLE], door_rows))
        repair.extend(_fit(by[letter][ROLE], list(reversed(door_rows))))
    solved = _solve(eligible)
    (HERE / "evidence").mkdir(parents=True, exist_ok=True)
    report = {
        "schema": "tracegen_centri_020_esiti_v1", "records": results,
        "greedy": [row["id"] for row in greedy], "repair": [row["id"] for row in repair],
        "cp_sat": solved, "note": "Stesso obiettivo: tenere ogni centro verificato che entra in pagina. Il numero di tessere non e' ottimalita' letteraria.",
    }
    (HERE / "evidence" / "CENTRI_020_ESITI.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    public = [{"id": row["id"], "door": row["door"], "ok": row["ok"], "cause": row["cause"], "words": row["words"]} for row in results]
    (HERE / "evidence" / "CENTRI_020_CAUSE.json").write_text(json.dumps({"records": public, "greedy": report["greedy"], "repair": report["repair"], "cp_sat": solved}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("eligible", len(eligible), "greedy", len(greedy), "repair", len(repair), solved["status"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
