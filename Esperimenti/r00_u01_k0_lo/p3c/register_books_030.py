"""Registra libri GPT window e corregge horizon nei bundle P3C."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT / "book_studio"
BUNDLES = STUDIO / "bundles"
IDX = STUDIO / "catalog_index.json"
PROBE = ROOT / "p3c" / "pilot" / "window_probe_030"
OUT = ROOT / "p3c" / "results"


def fix_horizon(bundle: dict) -> dict:
    cat = bundle.get("active_catalog_L") or []
    max_len = max((len(s) for s in cat), default=0)
    eng = dict(bundle.get("engine") or {})
    h = int(eng.get("horizon") or 8)
    if max_len > h:
        eng["horizon"] = max_len
        eng["horizon_note"] = f"aligned to max formulation length {max_len}"
    bundle["engine"] = eng
    return bundle


def pages_from_gpt(raw) -> list[dict]:
    pages = []
    items = raw if isinstance(raw, list) else raw.get("pages") or []
    occ = 0
    for i, p in enumerate(items):
        if isinstance(p, dict):
            words = p.get("words") or [o["form"] for o in p.get("occurrences") or []]
        else:
            words = list(p)
        occs = []
        pid = f"p{i}"
        for w in words:
            occs.append({"occ_id": f"o{occ}", "form": w, "page_id": pid})
            occ += 1
        pages.append({"page_id": pid, "occurrences": occs, "multiset": words})
    return pages


def load_sentences(cat) -> list[list[str]]:
    """CATALOG.json GPT puo' essere lista di pensieri {forms:[...]} oppure dict."""
    if isinstance(cat, list):
        raw = cat
    else:
        raw = cat.get("sentences") or cat.get("formulations") or cat.get("L") or cat.get("thoughts") or []
    out = []
    for s in raw:
        if isinstance(s, dict):
            fr = s.get("forms") or (s.get("surface") or "").split()
            if fr:
                out.append(list(fr))
        elif isinstance(s, str):
            out.append(s.split())
        else:
            out.append(list(s))
    return out


def make_bundle(bid: str, title: str, pages_raw, catalog: dict, W: int) -> Path:
    pages = pages_from_gpt(pages_raw)
    sentences = load_sentences(catalog)
    dens = len(pages[0]["occurrences"]) if pages else 0
    b = {
        "id": bid,
        "title": title,
        "profile": "P3C_WINDOW",
        "tags": ["p3c", "window", "experimental", "research030"],
        "pages": pages,
        "n_pages": len(pages),
        "n_occ": sum(len(p["occurrences"]) for p in pages),
        "active_catalog_L": sentences,
        "catalog_source": "window_probe_030",
        "engine": {
            "engine_id": "p3c_catalog",
            "navigation_profile": "P3C_WINDOW",
            "horizon": max(8, max((len(s) for s in sentences), default=8)),
            "min_len": 3,
            "catalog_source": "window_probe_030/CATALOG.json",
            "window_W": W,
        },
        "verification": {
            "label": "PROVA SPERIMENTALE — NON P3C STRICT — EDITORIAL PENDING",
            "P3C_STRICT": False,
            "EDITORIAL_PENDING": True,
            "EDITORIALLY_APPROVED": False,
            "window_W": W,
            "words_per_page": dens,
        },
    }
    b = fix_horizon(b)
    path = BUNDLES / f"{bid}.json"
    path.write_text(json.dumps(b, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    BUNDLES.mkdir(parents=True, exist_ok=True)
    # fix horizon on existing product bundles
    for name in ("p3c_rebuilt_d40_100distinct.json", "p3c_original_pilot_200.json", "libro_100_parole40.json"):
        p = BUNDLES / name
        # rebuilt may be named p3c_rebuilt...
        pass
    for p in BUNDLES.glob("p3c_*.json"):
        b = json.loads(p.read_text(encoding="utf-8"))
        b = fix_horizon(b)
        p.write_text(json.dumps(b, ensure_ascii=False) + "\n", encoding="utf-8")

    registered = []
    cat_files = list(PROBE.rglob("CATALOG.json"))
    pages4 = list(PROBE.rglob("PAGES.json"))
    pages5 = list(PROBE.rglob("PAGES_BALANCED.json"))
    if cat_files and pages4:
        cat = json.loads(cat_files[0].read_text(encoding="utf-8"))
        raw4 = json.loads(pages4[0].read_text(encoding="utf-8"))
        make_bundle(
            "GPT_WINDOW4_100_D60",
            "Prova sperimentale — 100 pagine · 60 parole · finestra 4",
            raw4, cat, 4,
        )
        registered.append("GPT_WINDOW4_100_D60")
    if cat_files and pages5:
        cat = json.loads(cat_files[0].read_text(encoding="utf-8"))
        raw5 = json.loads(pages5[0].read_text(encoding="utf-8"))
        make_bundle(
            "GPT_WINDOW5_100_D60",
            "Prova sperimentale — 100 pagine · 60 parole · finestra 5 (bilanciata)",
            raw5, cat, 5,
        )
        registered.append("GPT_WINDOW5_100_D60")

    idx = json.loads(IDX.read_text(encoding="utf-8")) if IDX.exists() else {"configs": []}
    # ensure product default remains; append window configs if registered
    existing = {c.get("id") for c in idx.get("configs") or []}
    extras = []
    if "GPT_WINDOW4_100_D60" in registered and "GPT_WINDOW4_100_D60" not in existing:
        extras.append({
            "id": "GPT_WINDOW4_100_D60",
            "title": "Prova sperimentale — 100×60 · finestra 4 (NON P3C STRICT)",
            "short": "100p · 60 parole · W=4",
            "profile": "P3C_WINDOW",
            "tags": ["p3c", "window", "experimental"],
            "bundle": "bundles/GPT_WINDOW4_100_D60.json",
            "n_pages": 100,
            "n_occ": 6000,
            "words_per_page": 60,
            "user_label": "PROVA SPERIMENTALE — EDITORIAL PENDING",
        })
    if "GPT_WINDOW5_100_D60" in registered and "GPT_WINDOW5_100_D60" not in existing:
        extras.append({
            "id": "GPT_WINDOW5_100_D60",
            "title": "Prova sperimentale — 100×60 · finestra 5 bilanciata (NON P3C STRICT)",
            "short": "100p · 60 parole · W=5",
            "profile": "P3C_WINDOW",
            "tags": ["p3c", "window", "experimental"],
            "bundle": "bundles/GPT_WINDOW5_100_D60.json",
            "n_pages": 100,
            "n_occ": 6000,
            "words_per_page": 60,
            "user_label": "PROVA SPERIMENTALE — EDITORIAL PENDING",
        })
    idx.setdefault("configs", []).extend(extras)
    # keep default product book
    idx["default_id"] = idx.get("default_id") or "libro_100_parole40"
    IDX.write_text(json.dumps(idx, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = {"registered": registered, "extras": [e["id"] for e in extras], "ZIP_missing": not bool(cat_files)}
    (OUT / "REGISTER_BOOKS_030.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
