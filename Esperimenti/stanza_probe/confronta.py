"""Applica la definizione gia scritta. Non cambia la definizione dopo i numeri."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services import oracle_porte_context as Ctx
from studio.services.oracle_24_census import _canon

HERE = Path(__file__).resolve().parent
EXPLICIT = {"oggetto_assente", "due_frasi", "modale_senza_infinito"}
MATCH = {
    "oggetto": {"oggetto_assente"},
    "due_frasi": {"due_frasi"},
    "modale": {"modale_senza_infinito"},
    "accordo": set(),
    "ruolo": set(),
    "formal_fail": set(),
    "fail_or_unknown": set(),
}
CLOSED = {"nominal", "predicate"}
OPEN = {"unknown", "ambiguous", "broken"}


def _forms(text: str) -> list[str]:
    return [tok["form"] for tok in Ctx._pieces(text) if tok["kind"] == "word"]


def _recompose(text: str, parts: list[str]) -> bool:
    if len(parts) != 3 or not all(str(part).strip() for part in parts):
        return False
    return _canon(" ".join(parts)) == _canon(text)


def _role(parts: list[str], labels: list[str], candidates: list[str]) -> str:
    if len(candidates) != 1 or len(parts) != len(labels):
        return "verbo_non_unico"
    owners = [index for index, part in enumerate(parts) if candidates[0] in _forms(part)]
    if len(owners) != 1:
        return "testa_in_piu_pezzi" if owners else "testa_fuori_pezzo"
    owner = owners[0]
    elsewhere = any(labels[index] == "predicate" and index != owner for index in range(len(labels)))
    if elsewhere and labels[owner] == "nominal":
        return "ruolo_scambiato"
    return ""


def _before_counter(row: dict) -> str:
    kind = row["kind"]
    formal = row.get("formal")
    if kind == "semantic":
        return ""
    if kind == "debole":
        return "astensione" if row.get("whole_function") in OPEN else ""
    if kind == "ruolo":
        if formal == "FORMAL_PASS" and row.get("admitted"):
            return "errore"
        return "astensione" if formal == "FORMAL_UNKNOWN" else ""
    if formal == "FORMAL_PASS":
        return "errore"
    if formal == "FORMAL_UNKNOWN":
        return "astensione"
    return ""


def _after_counter(row: dict, cut: dict) -> str:
    """Un taglio chiuso non e' un giudizio formale. Il segnale esplicito resta."""
    kind = row["kind"]
    signal = str(cut.get("signal") or "")
    formal = row.get("formal")
    if kind == "semantic":
        return ""
    if kind == "debole":
        return "errore" if signal in EXPLICIT else "astensione"
    if kind == "ruolo":
        if formal == "FORMAL_PASS" and row.get("admitted"):
            return "errore"
        return "astensione" if formal == "FORMAL_UNKNOWN" else ""
    if formal == "FORMAL_PASS":
        return "errore"
    if formal == "FORMAL_UNKNOWN":
        return "astensione"
    return ""


def _blank() -> dict:
    return {
        "non_ricompone": 0,
        "ruolo_scambiato": 0,
        "controesempio_noto_fallito": 0,
        "errori_totali": 0,
        "astensioni_pezzi": 0,
        "astensioni_ruolo": 0,
        "astensioni_taglio": 0,
        "astensioni_controesempio": 0,
        "frasi_intere_non_lette": 0,
        "deboli_non_errore": 0,
        "semantici_non_formali": 0,
    }


def _assi(box: dict) -> dict:
    return {
        "grammatica": {
            "errori": box["controesempio_noto_fallito"],
            "astensioni": box["astensioni_controesempio"] + box["astensioni_pezzi"] + box["frasi_intere_non_lette"],
        },
        "taglio": {
            "non_ricompone": box["non_ricompone"],
            "astensioni": box["astensioni_taglio"],
        },
        "ruolo": {
            "scambi": box["ruolo_scambiato"],
            "astensioni": box["astensioni_ruolo"],
        },
        "semantica": {"non_formali": box["semantici_non_formali"]},
    }


def main() -> None:
    prima = json.loads((HERE / "prima.json").read_text(encoding="utf-8"))
    tagli = json.loads((HERE / "tagli.json").read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in tagli["items"]}
    before = _blank()
    after = _blank()
    rows = []
    for seed in prima["seeds"]:
        cut = by_id[seed["id"]]
        b_err = []
        a_err = []
        if not _recompose(seed["text"], seed["parts"]):
            before["non_ricompone"] += 1
            b_err.append("non_ricompone")
        role = _role(seed["parts"], seed["functions"], seed["candidates"])
        if role == "ruolo_scambiato":
            before["ruolo_scambiato"] += 1
            b_err.append("ruolo_scambiato")
        elif role:
            before["astensioni_ruolo"] += 1
        before["astensioni_pezzi"] += sum(fn in OPEN or fn not in CLOSED for fn in seed["functions"])
        if seed["whole_function"] in OPEN:
            before["frasi_intere_non_lette"] += 1
        if cut.get("status") != "chiuso":
            after["astensioni_taglio"] += 1
        else:
            if not _recompose(seed["text"], cut["parts"]):
                after["non_ricompone"] += 1
                a_err.append("non_ricompone")
            role_a = _role(cut["parts"], cut["labels"], seed["candidates"])
            if role_a == "ruolo_scambiato":
                after["ruolo_scambiato"] += 1
                a_err.append("ruolo_scambiato")
            elif role_a:
                after["astensioni_ruolo"] += 1
        if b_err or a_err or cut.get("status") != "chiuso":
            rows.append({
                "id": seed["id"],
                "prima": b_err,
                "dopo": a_err,
                "segnale": cut.get("signal") or cut.get("status"),
                "funzioni_prima": seed["functions"],
                "pezzi_dopo": cut.get("parts"),
                "etichette_dopo": cut.get("labels"),
            })
    counter_rows = []
    for row in list(prima["counter"]) + list(prima["weak"]):
        cut = by_id[row["id"]]
        left = _before_counter(row)
        right = _after_counter(row, cut)
        if row["kind"] == "semantic":
            before["semantici_non_formali"] += 1
            after["semantici_non_formali"] += 1
        elif row["kind"] == "debole" and left == "":
            before["deboli_non_errore"] += 1
        if left == "errore":
            before["controesempio_noto_fallito"] += 1
            if row["kind"] == "ruolo":
                before["ruolo_scambiato"] += 1
        elif left == "astensione":
            before["astensioni_controesempio"] += 1
        if right == "errore":
            after["controesempio_noto_fallito"] += 1
            if row["kind"] == "ruolo":
                after["ruolo_scambiato"] += 1
        elif right == "astensione":
            after["astensioni_controesempio"] += 1
        elif row["kind"] == "debole":
            after["deboli_non_errore"] += 1
        counter_rows.append({
            "id": row["id"],
            "kind": row["kind"],
            "prima": left or "ok",
            "dopo": right or "ok",
            "formal": row.get("formal"),
            "segnale": cut.get("signal") or cut.get("status"),
        })
    definition = (HERE / "DEFINIZIONE_ERRORE.md").read_bytes()
    prima_assi = _assi(before)
    dopo_assi = _assi(after)
    signals: dict[str, int] = {}
    for item in tagli["items"]:
        if item.get("kind") != "seed":
            continue
        key = str(item.get("signal") or item.get("status") or "")
        signals[key] = signals.get(key, 0) + 1
    payload = {
        "definition_sha256": hashlib.sha256(definition).hexdigest(),
        "patched": False,
        "patch_candidate": False,
        "patch_note": (
            "Grammatica, taglio, ruolo e semantica restano separati. "
            "Un taglio chiuso non e' un giudizio formale. Nessuna patch del parser."
        ),
        "prima": before,
        "dopo": after,
        "assi_prima": prima_assi,
        "assi_dopo": dopo_assi,
        "semi": len(prima["seeds"]),
        "segnali_taglio_semi": signals,
        "ram_pct_stanza": tagli.get("ram_pct_end"),
        "righe_semi": rows,
        "righe_controesempi": counter_rows,
    }
    (HERE / "confronto.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("grammatica", prima_assi["grammatica"], dopo_assi["grammatica"])
    print("taglio", prima_assi["taglio"], dopo_assi["taglio"])
    print("ruolo", prima_assi["ruolo"], dopo_assi["ruolo"])
    print("semantica", prima_assi["semantica"], dopo_assi["semantica"])


if __name__ == "__main__":
    main()
