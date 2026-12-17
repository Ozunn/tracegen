"""Pubblica l'anteprima 22 solo se i percorsi vecchi restano e T e Z non cambiano."""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_22"))

from scale17_solve import ROLES
from scale17_walk import KIND, canon, walk, witnesses
from scale22_common import POOR_COLUMNS, thoughts
from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_measures import _tokens, density

OUT = ROOT / "Esperimenti" / "tg_scale_22"
SRC = ROOT / "Esperimenti" / "tg_scale_21" / "job"
KEEP = {
    SRC / "Oracolo_TG_SCALE_21.pdf": "215aa464acaf1a42cf4c056b4e2cf81b783fcdd29b37fdaa54b2317470ae4e79",
    ROOT / "Esperimenti/tg_scale_20/job/Oracolo_TG_SCALE_20.pdf": "42506ee4dfe409eb38b6f9945dc5d72cd418c340efb629522e455c9b0c30b7e9",
    ROOT / "Esperimenti/tg_scale_19/job/Oracolo_TG_SCALE_19.pdf": "af2a2b1023b25628bf5ce9c0ddc94b610915a69c8828d1cc8ac1623efe93d603",
    ROOT / "Esperimenti/tg_scale_18/job/Oracolo_TG_SCALE_18.pdf": "591ab45e21c75c1dddf3303d1aba65e9d75c099fae73679f8fcca73b9996d1bc",
    ROOT / "Esperimenti/tg_scale_17/job/Oracolo_TG_SCALE_17.pdf": "3531fde9aa907320d96c0b7e925d91d5256b4e3032a0f50832a89f527eb4ba13",
    ROOT / "Esperimenti/tg_scale_16/job/Oracolo_TG_SCALE_16.pdf": "54e0d9f91d783f44c42e428a69ccd9542be290026d70938b48e6afa19de14eb3",
    ROOT / "Esperimenti/tg_scale_15/job/Oracolo_TG_SCALE_15.pdf": "69d1f688ba365e8027864705535abea6c567babdeba357d477a9a74d64a94aec",
    ROOT / "Esperimenti/tg_scale_14/job/Oracolo_TG_SCALE_14.pdf": "3c8f98ca7ed14554c501ed89eb99f42f4c420daf6c8cac33574477dd9eefc028",
    ROOT / "studio/data/project.json": "d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd",
}
ADVICE = {"A", "H", "P", "V", "W"}
FOOTER = "Prova TG-SCALE-22. Nessuna approvazione umana. Non e' la versione ufficiale."


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _words(bank: list[str]) -> int:
    return len([tok for text in bank for tok in _tokens(text)])


def _mixing(selected: list[dict]) -> dict:
    """G sui pezzi nuovi, non sulle ancore del contratto Mix. I pezzi vecchi non hanno origine."""
    if not selected:
        return {"scope": "solo_pezzi_nuovi", "G": None, "doors": 0}
    by_door: dict[str, list[str]] = defaultdict(list)
    for row in selected:
        packs = row.get("packs") or ["sconosciuta"]
        by_door[row["door"]].append(packs[0] if len(packs) == 1 else "mista")
    doors = {}
    weighted = 0.0
    total = 0
    for door, packs in by_door.items():
        counts = Counter(packs)
        size = len(packs)
        impurity = 1 - sum((count / size) ** 2 for count in counts.values())
        doors[door] = {"n": size, "G": round(impurity, 4), "packs": dict(counts)}
        weighted += size * impurity
        total += size
    return {"scope": "solo_pezzi_nuovi", "G": round(weighted / total, 4), "doors": doors, "nota": "Non e' la G del contratto Mix: i 6100 non sono ancore e i pezzi gia' stampati hanno origine sconosciuta."}


def main() -> int:
    for path, digest in KEEP.items():
        if _sha(path) != digest:
            print("hash", path)
            return 2
    selected = json.loads((OUT / "evidence" / "SELECTED.json").read_text(encoding="utf-8"))
    if any(row["door"] in {"T", "Z"} for row in selected):
        print("congelata nel lotto")
        return 2
    families = json.loads((SRC / "families.json").read_text(encoding="utf-8"))
    frozen = {door["letter"]: copy.deepcopy(door["banks"]) for door in families if door["letter"] in {"T", "Z"}}
    before_words, before_sense, old_sentences = {}, {}, set()
    for door in families:
        banks = [[text for text in bank if text] for bank in door["banks"]]
        before_sense[door["letter"]] = judge(banks[0][0], banks[1][0], banks[2][0], KIND[door["letter"]]).get("sense_id")
        before_words[door["letter"]] = [_words(bank) for bank in banks]
        for combo in itertools.product(*banks):
            old_sentences.add(canon(" ".join(combo)))
    history = thoughts()
    fresh = {}
    for door in families:
        order = ROLES[KIND[door["letter"]]]
        banks = [[text for text in bank if text] for bank in door["banks"]]
        added = {}
        for index, role in enumerate(order):
            extra = [row["text"] for row in selected if row["door"] == door["letter"] and row["role"] == role]
            added[index] = extra
            banks[index] += extra
            if not (text_fit(banks[index]).get("ok") and choice_fit(len(banks[index])).get("ok")):
                print("impaginazione", door["letter"], role)
                return 3
        door["banks"] = banks
        fresh[door["letter"]] = {canon(text) for texts in added.values() for text in texts}
    for door in families:
        if door["letter"] in frozen and door["banks"] != frozen[door["letter"]]:
            print("congelata", door["letter"])
            return 6
    hits = dup = 0
    lengths = []
    seen = set()
    for door in families:
        new = fresh[door["letter"]]
        for combo in itertools.product(*door["banks"]):
            key = canon(" ".join(combo))
            lengths.append(len(_tokens(key)))
            if not any(canon(part) in new for part in combo):
                continue
            if key in old_sentences or key in history:
                hits += 1
            if key in seen:
                dup += 1
            seen.add(key)
    print("history", hits, "dup", dup, flush=True)
    if hits or dup:
        return 5
    missed = witnesses(ROOT / "Esperimenti/tg_scale_06/TRACEGEN_D03_TESTIMONI_GPT.json")
    digest, doors, _pages = walk(families, "tg-scale-16-1")
    bad = [row["door"] for row in doors if row["typed"] != row["total"] or list(row["senses"]) != [before_sense[row["door"]]]]
    worse, rows = [], []
    for door in families:
        now = [_words(bank) for bank in door["banks"]]
        for index, role in enumerate(ROLES[KIND[door["letter"]]]):
            if now[index] < before_words[door["letter"]][index]:
                worse.append(door["letter"] + role)
            rows.append({"door": door["letter"], "role": role, "words_before": before_words[door["letter"]][index], "words": now[index], "fragments": len(door["banks"][index])})
    if bad or worse or missed or any(_sha(path) != digest_ for path, digest_ in KEEP.items()):
        print("stop", bad, worse, missed)
        return 1
    made = render(
        OUT / "job", families, "CASELLARIO · 24 porte", FOOTER,
        pdf_name="Oracolo_TG_SCALE_22.pdf", title="L’Oracolo delle tracce — TG-SCALE-22",
    )
    if not made.get("ok"):
        print("render", made.get("detail", "")[-400:])
        return 4
    import fitz
    pdf = Path(made["pdf"])
    page_count = fitz.open(pdf).page_count
    if page_count != 100 or any(_sha(path) != digest_ for path, digest_ in KEEP.items()):
        print("pages", page_count)
        return 4
    counts = density(families)
    paths = sum(row["total"] for row in doors)
    advice = fragments = advice_fragments = 0
    bands = {25: 0, 50: 0, 80: 0, 100: 0}
    for door in families:
        banks = door["banks"]
        fragments += sum(len(bank) for bank in banks)
        for bank in banks:
            for band in bands:
                bands[band] += int(len(bank) >= band)
        if door["letter"] in ADVICE:
            advice_fragments += sum(len(bank) for bank in banks)
            advice += len(banks[0]) * len(banks[1]) * len(banks[2])
    words = [row["words"] for row in rows]
    measures = (
        f"Percorsi tipati {paths} · Frammenti in anteprima {fragments}"
        f" · Porte popolate 24/24 · Parole per pagina di testo {counts['words_per_text_page']}"
        f" · Approvazione definitiva: non avviata (0)"
    )
    sha = _sha(pdf)
    snapshot = {
        "schema": "tracegen_tg_scale_22_snapshot_v1", "snapshot_id": hashlib.sha256(sha.encode()).hexdigest()[:32],
        "mode": "TG_SCALE_22", "diagnostic": True, "production_allowed": False, "certified": False,
        "current": False, "author": "ASSENTE", "gpt": "ASSENTE", "admitted": 0,
        "rules_version": "tg-scale-16-1",
        "input_sha256": "b0563e1dc8b38ae32cbc5e96d83a5bd5f01ef5d12051e0c1ce9ff21e6c09c519",
        "pdf_sha256": sha, "footer": FOOTER, "measures": measures, "added_pieces": len(selected),
    }
    (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_22.pdf")
    open_words = [row["words"] for row in rows if row["door"] not in {"T", "Z"}]
    summary = {
        "baseline_fingerprint": "e808ef18ec21269b9ede74b6767223682dd7cc393f9f8bead6be120c32cba8d1",
        "fingerprint_sha256": digest, "paths": paths, "paths_added": paths - 809909,
        "words_printed": counts["words_printed"], "words_added": counts["words_printed"] - 12423,
        "words_per_text_page": counts["words_per_text_page"],
        "page_words_min": min(words), "page_words_median": statistics.median(words),
        "page_words_mean": round(statistics.mean(words), 2), "page_words_max": max(words),
        "open_pages": len(open_words), "open_words": sum(open_words),
        "open_words_min": min(open_words), "open_words_mean": round(statistics.mean(open_words), 2),
        "forms_mean": counts["forms_mean"], "forms_median": counts["forms_median"],
        "forms_min": counts["forms_min"], "forms_max": counts["forms_max"],
        "sentence_words_min": min(lengths), "sentence_words_median": statistics.median(lengths),
        "sentence_words_mean": round(statistics.mean(lengths), 2), "sentence_words_max": max(lengths),
        "fragments": fragments, "advice_paths": advice,
        "advice_path_pct": round(100 * advice / paths, 2),
        "advice_fragment_pct": round(100 * advice_fragments / fragments, 2),
        "bands": bands, "band_columns": 72,
        "poor": [row for row in rows if (row["door"], row["role"]) in POOR_COLUMNS],
        "mixing": _mixing(selected),
        "sources": dict(Counter(row.get("source") or "" for row in selected)),
        "pdf_sha256": sha, "pdf_pages": page_count, "measures": measures,
        "history_hits": hits, "duplicate_new_paths": dup, "witnesses": missed,
        "added_pieces": len(selected),
    }
    (OUT / "evidence" / "PUBLISHED.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "evidence" / "PAGE_WORDS.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: summary[key] for key in ("words_printed", "words_per_text_page", "page_words_min", "paths", "added_pieces", "pdf_sha256")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
