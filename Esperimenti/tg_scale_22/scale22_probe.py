"""Prova ogni pezzo storico su tutte le porte aperte. Non pubblica e non inventa."""
from __future__ import annotations

import ctypes
import itertools
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from scale22_common import (  # noqa: E402
    BLOCKED_CAUSES, FROZEN, KIND, ROLES, attempt_slots, canon, cause, close, good, load_families, thoughts, words,
)
from studio.services.oracle_porte_verify import judge  # noqa: E402

PACKS = (
    ("P015", HERE.parent / "tg_scale_18/evidence/P015_EXCLUSIONS.json"),
    ("P016", HERE.parent / "tg_scale_19/evidence/P016_EXCLUSIONS.json"),
    ("P017", HERE.parent / "tg_scale_20/evidence/P017_EXCLUSIONS.json"),
    ("P018", HERE.parent / "tg_scale_21/evidence/P018_EXCLUSIONS.json"),
)


def _calm() -> None:
    try:
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
    except AttributeError:
        return


def _origins(raw: list[dict], source: str) -> list[dict]:
    found = []
    for row in raw:
        name = str(row.get("source_file") or "")
        digits = ""
        marker = "TRACEGEN_PACK_"
        if marker in name:
            digits = "".join(ch for ch in name.split(marker, 1)[1] if ch.isdigit())[:3]
        pack = f"P{digits}" if digits else source
        found.append({
            "source_id": row.get("source_id") or row.get("id") or "",
            "cut": row.get("cut") or "",
            "position": row.get("position"),
            "hint": str(row.get("hint") or ""),
            "intent": row.get("intent") or "",
            "theme": row.get("theme") or "",
            "pack": pack,
            "source": source,
        })
    return found


def _load(surfaces: set[str]) -> tuple[list[dict], dict]:
    groups: dict[str, dict] = {}
    inventory = Counter()
    path = HERE / "_incoming" / "POOL_STORICO.jsonl"
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            key = row["canonical"]
            origins = [item for variant in row["variants"] for item in _origins(variant["origins"], "storico")]
            groups[key] = {
                "id": row["id"], "canonical": key, "source": "storico",
                "variants": [variant["text"] for variant in row["variants"]],
                "origins": origins, "printed": key in surfaces,
            }
            inventory["storico"] += 1
            if key in surfaces:
                inventory["gia_stampati"] += 1
                inventory["occorrenze_stampate"] += len(origins)
    for pack, file in PACKS:
        for row in json.loads(file.read_text(encoding="utf-8")):
            if row.get("door") in FROZEN or row.get("cause") in BLOCKED_CAUSES:
                inventory["lotti_bloccati"] += 1
                continue
            key = canon(row["text"])
            origin = {"source_id": row["id"], "cut": "diretto", "position": None, "hint": row.get("hint") or "", "intent": "", "theme": "", "pack": pack, "source": "lotto", "cause": row.get("cause") or ""}
            inventory["lotti_riprovati"] += 1
            if key in groups:
                groups[key]["origins"].append(origin)
                groups[key]["source"] = "entrambi"
            else:
                groups[key] = {"id": row["id"], "canonical": key, "source": "lotto", "variants": [row["text"]], "origins": [origin], "printed": key in surfaces}
    return list(groups.values()), dict(inventory)


def _fail(text: str, index: int, banks: list[list[str]], kind: str, sense: str, old: set[str], history: set[str]) -> tuple[str, str, bool]:
    """Causa, esempio, e se il primo incrocio reale e' passato."""
    others = [item for item in range(3) if item != index]
    left, right = banks[others[0]], banks[others[1]]

    def one(pair: tuple[str, str]) -> tuple[str, str] | None:
        parts = ["", "", ""]
        parts[index] = text
        parts[others[0]], parts[others[1]] = pair
        sentence = canon(" ".join(parts))
        if sentence in history:
            return "pensiero_intero", sentence[:90]
        if sentence in old:
            return "duplicato_frase", sentence[:90]
        hit = judge(*parts, kind)
        if good(hit, sense, kind):
            return None
        return cause(hit, sense), str(hit.get("sense_id") or hit.get("formal") or "")

    seen = {(left[0], right[0])}
    first = one((left[0], right[0]))
    if first:
        return first[0], first[1], False
    probes = [(left[a], right[b]) for a in {0, len(left) // 2, len(left) - 1} for b in {0, len(right) // 2, len(right) - 1}]
    for pair in probes:
        if pair in seen:
            continue
        seen.add(pair)
        failed = one(pair)
        if failed:
            return failed[0], failed[1], True
    for pair in itertools.product(left, right):
        if pair in seen:
            continue
        failed = one(pair)
        if failed:
            return failed[0], failed[1], True
    return "", "", True


def _near(text: str, role: str, banks_of: dict[str, list[list[str]]]) -> str:
    for letter, banks in banks_of.items():
        order = ROLES[KIND[letter]]
        if role not in order:
            continue
        for old in banks[order.index(role)]:
            if close(text, old):
                return letter
    return ""


def main() -> int:
    _calm()
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    evidence = HERE / "evidence" / ("smoke" if limit else "")
    evidence.mkdir(parents=True, exist_ok=True)
    families = load_families(HERE.parent / "tg_scale_21/job/families.json")
    banks_of = {door["letter"]: [[text for text in bank if text] for bank in door["banks"]] for door in families}
    surfaces = {canon(text) for banks in banks_of.values() for bank in banks for text in bank}
    sense = {letter: judge(banks[0][0], banks[1][0], banks[2][0], KIND[letter]).get("sense_id") or "" for letter, banks in banks_of.items()}
    print("frasi vecchie", flush=True)
    old = {canon(" ".join(combo)) for banks in banks_of.values() for combo in itertools.product(*banks)}
    history = thoughts()
    groups, inventory = _load(surfaces)
    print("gruppi", len(groups), "frasi", len(old), "pensieri", len(history), flush=True)
    eligible, samples = [], []
    causes: Counter[str] = Counter()
    by_column: dict[str, Counter] = defaultdict(Counter)
    prelim_doors: dict[str, set[str]] = defaultdict(set)
    prelim_pairs: Counter[str] = Counter()
    spike: dict[str, dict] = {}
    started = time.perf_counter()
    work = groups[:limit] if limit else groups
    for number, group in enumerate(work, 1):
        if group["printed"]:
            if "duplicato" not in spike:
                spike["duplicato"] = {"id": group["id"], "text": group["variants"][0]}
            continue
        hints = {item["hint"] for item in group["origins"] if item["hint"]}
        positions = {int(item["position"]) for item in group["origins"] if isinstance(item["position"], int)}
        slots = attempt_slots(hints, positions)
        hits = []
        for door, index in slots:
            kind = KIND[door]
            role = ROLES[kind][index]
            banks = banks_of[door]
            kept = ""
            failed = ("non_tipata", "")
            for nth, text in enumerate(group["variants"]):
                name, sample, first_ok = _fail(text, index, banks, kind, sense[door], old, history)
                if nth == 0 and first_ok:
                    prelim_doors[group["canonical"]].add(door)
                    prelim_pairs[group["canonical"]] += 1
                if name:
                    failed = (name, sample)
                    continue
                twin = _near(text, role, banks_of)
                if twin:
                    failed = ("variante", twin)
                    continue
                kept = text
                break
            column = door + ":" + role
            if not kept:
                causes[failed[0]] += 1
                by_column[column][failed[0]] += 1
                if len(samples) < 240 and by_column[column][failed[0]] <= 2:
                    samples.append({"id": group["id"], "door": door, "role": role, "cause": failed[0], "text": group["variants"][0], "sample": failed[1]})
                if failed[0] == "pensiero_intero" and "pensiero" not in spike:
                    spike["pensiero"] = {"id": group["id"], "door": door, "role": role, "text": group["variants"][0], "sample": failed[1]}
                if "incompatibile" not in spike and failed[0] not in {"variante", "pensiero_intero", "duplicato_frase"}:
                    spike["incompatibile"] = {"id": group["id"], "door": door, "role": role, "cause": failed[0], "text": group["variants"][0]}
                continue
            row = {
                "id": f"{group['id']}|{door}|{role}", "group": group["id"], "door": door, "role": role,
                "text": kept, "words": words(kept), "canonical": group["canonical"], "source": group["source"],
                "intents": sorted({item["intent"] for item in group["origins"] if item["intent"]}),
                "themes": sorted({item["theme"] for item in group["origins"] if item["theme"]})[:8],
                "packs": sorted({item["pack"] for item in group["origins"]}),
                "origins": [item["source_id"] for item in group["origins"][:12]],
                "dubbio": role == "adjunct",
            }
            hits.append(row)
            if "compatibile" not in spike:
                others = [item for item in range(3) if item != index]
                parts = ["", "", ""]
                parts[index] = kept
                parts[others[0]], parts[others[1]] = banks[others[0]][0], banks[others[1]][0]
                spike["compatibile"] = {"id": row["id"], "structure": kind, "sense": sense[door], "parts": parts}
        if hits:
            eligible.extend(hits)
        if "NP_V_OBJ" in hints and "hint_np" not in spike:
            spike["hint_np"] = {"id": group["id"], "text": group["variants"][0], "slots": len(slots)}
        if not hints and "hint_vuoto" not in spike:
            spike["hint_vuoto"] = {"id": group["id"], "text": group["variants"][0], "slots": len(slots)}
        if number % 250 == 0:
            print(number, "eleggibili", len(eligible), "secondi", round(time.perf_counter() - started), flush=True)
            (evidence / "PROGRESS.json").write_text(json.dumps({"next": number, "eligible": len(eligible), "seconds": round(time.perf_counter() - started)}, ensure_ascii=False) + "\n", encoding="utf-8")
    multi = sum(1 for key, doors in prelim_doors.items() if len(doors) > 1)
    same = sum(1 for key in prelim_pairs if prelim_pairs[key] > len(prelim_doors[key]))
    for key in prelim_pairs:
        if prelim_pairs[key] > len(prelim_doors[key]) and "multi" not in spike:
            spike["multi"] = {"doors": sorted(prelim_doors[key]), "role_hits": prelim_pairs[key]}
            break
    poor_keys = ("Q:predicate", "P:predicate", "M:predicate", "A:predicate", "C:predicate", "F:predicate", "G:subject")
    census = {
        "complete": not limit, "groups": len(work), "eligible_positions": len(eligible),
        "eligible_surfaces": len({row["canonical"] for row in eligible}),
        "inventory": inventory, "causes": dict(causes),
        "prelim_fragments": len(prelim_doors), "prelim_many_doors": multi, "prelim_same_door_many_roles": same,
        "poor": {key: dict(by_column[key]) for key in poor_keys},
        "poor_kept": {key: sum(1 for row in eligible if f"{row['door']}:{row['role']}" == key) for key in poor_keys},
        "seconds": round(time.perf_counter() - started),
    }
    (evidence / "CENSUS.json").write_text(json.dumps(census, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (evidence / "ELIGIBLE.json").write_text(json.dumps(eligible, ensure_ascii=False) + "\n", encoding="utf-8")
    (evidence / "SAMPLES.json").write_text(json.dumps(samples, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not limit:
        (evidence / "SPIKE.json").write_text(json.dumps(spike, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: census[key] for key in ("eligible_positions", "eligible_surfaces", "seconds", "complete")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
