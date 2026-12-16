"""Importa pilota GPT originale da ZIP (FORMULATIONS.csv), non ricostruisce."""
from __future__ import annotations

import csv
import hashlib
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "p3c" / "pilot"
ZIP_PATH = PILOT / "Tracegen_prova_scelta_compatibile.zip"
ORIG_DIR = PILOT / "original" / "Tracegen_prova_scelta_compatibile"
OUT = ROOT / "p3c" / "results"
STUDIO = ROOT / "book_studio" / "bundles"
EXPECTED_SHA = "d8a03d52f74f9b0c18e3bebb0363adadf8a0b2d74e45ce4010481f2300b10909"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()


def build_successors(sentences: list[tuple[str, ...]]):
    nxt: dict[tuple[str, ...], set[str]] = defaultdict(set)
    closed = set(sentences)
    for s in sentences:
        for i in range(len(s)):
            nxt[tuple(s[:i])].add(s[i])
    return nxt, closed


def verify_pages(pages: list[dict], sentences: list[tuple[str, ...]]) -> dict:
    nxt, closed = build_successors(sentences)
    failures = []
    layouts = []
    for p in pages:
        words = p.get("words") or [o["form"] for o in p.get("occurrences") or []]
        available = set(words)
        layouts.append(tuple(sorted(words)))
        for w in words:
            if (w,) not in nxt:
                failures.append(("INVALID_START", p.get("page"), w))
        for pref, succs in nxt.items():
            if pref in closed:
                continue
            if not available.intersection(succs).difference(pref):
                failures.append(("NO_CONTINUATION", p.get("page"), " ".join(pref)))
    return {
        "failures_n": len(failures),
        "PASS": len(failures) == 0,
        "unique_pages": len(set(layouts)),
        "checks": len(pages) * sum(1 for pref in nxt if pref not in closed),
        "sample": failures[:5],
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if not ZIP_PATH.exists():
        print(json.dumps({"ok": False, "reason": "ZIP_MISSING"}))
        return 1
    digest = sha256(ZIP_PATH)
    if digest != EXPECTED_SHA:
        print(json.dumps({"ok": False, "reason": "SHA_MISMATCH", "got": digest}))
        return 1
    if not ORIG_DIR.exists():
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            zf.extractall(PILOT / "original")

    rows = list(csv.DictReader((ORIG_DIR / "FORMULATIONS.csv").open(encoding="utf-8-sig")))
    sentences = [tuple(r["surface"].split()) for r in rows]
    forms = sorted({w for s in sentences for w in s})
    nxt, closed = build_successors(sentences)
    open_nonempty = [k for k in nxt if k and k not in closed]
    succ_open = {frozenset(nxt[k]) for k in open_nonempty}
    succ_all = {frozenset(v) for v in nxt.values() if v}
    sing = sorted({next(iter(v)) for k, v in nxt.items() if k not in closed and len(v) == 1})

    corpus = {
        "origin": "ORIGINAL_ZIP_GPT",
        "sha256": digest,
        "profiles_n": 32,
        "sentences": [list(s) for s in sentences],
        "formulation_rows": rows,
        "forms": forms,
        "mandatory_continuations": ["aiutare", "cambiare"],
        "NOTE": "Catalogo pilota originale; non patrimonio editoriale definitivo.",
    }
    (PILOT / "pilot_original_029.json").write_text(
        json.dumps(corpus, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # conserva reconstructed come baseline distinta (gia' presente)

    pages = json.loads((ORIG_DIR / "PAGES_200.json").read_text(encoding="utf-8"))
    ver200 = verify_pages(pages, sentences)
    # bundle Book Studio
    STUDIO.mkdir(parents=True, exist_ok=True)
    occ = 0
    bpages = []
    for p in pages:
        words = p["words"]
        occs = []
        pid = f"p{int(p['page']) - 1}"
        for w in words:
            occs.append({"occ_id": f"o{occ}", "form": w, "page_id": pid})
            occ += 1
        bpages.append({"page_id": pid, "occurrences": occs, "multiset": words})
    bundle = {
        "id": "p3c_original_pilot_200",
        "title": "Pilota GPT originale P3C — 200 pagine",
        "profile": "P3C_COMPATIBLE_CHOICE",
        "tags": ["p3c", "original_pilot", "research029"],
        "pages": bpages,
        "n_pages": len(bpages),
        "n_occ": occ,
        "active_catalog_L": [list(s) for s in sentences],
        "engine": {
            "engine_id": "p3c_catalog",
            "navigation_profile": "P3C_COMPATIBLE_CHOICE",
            "horizon": 8,
            "min_len": 3,
            "catalog_source": "pilot/original FORMULATIONS.csv",
        },
        "verification": {
            "independent": ver200,
            "editorial_claim": "NOT_APPROVED",
            "P3_UNIVERSAL": "SUSPENDED",
        },
    }
    (STUDIO / "p3c_original_pilot_200.json").write_text(
        json.dumps(bundle, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    report = {
        "sha256_ok": digest == EXPECTED_SHA,
        "forms_n": len(forms),
        "formulations_n": len(sentences),
        "unique_formulations": len(set(sentences)),
        "open_nonempty_prefixes": len(open_nonempty),
        "successor_sets_nonempty_open": len(succ_open),
        "successor_sets_including_root": len(succ_all),
        "singletons": sing,
        "mandatory": ["aiutare", "cambiare"],
        "pages_200": {
            "n": len(pages),
            "unique": ver200["unique_pages"],
            "words_per_page": len(pages[0]["words"]),
            "checks": ver200["checks"],
            "PASS": ver200["PASS"],
        },
        "expected_match": {
            "forms_32": len(forms) == 32,
            "formulations_390": len(sentences) == 390,
            "open_134": len(open_nonempty) == 134,
            "succ_open_7": len(succ_open) == 7,
            "succ_all_8": len(succ_all) == 8,
            "mandatory_pair": sing == ["aiutare", "cambiare"] or set(sing) == {"aiutare", "cambiare"},
            "pages_200_pass": ver200["PASS"] and ver200["unique_pages"] == 200,
        },
        "reconstructed_baseline_kept": (PILOT / "pilot_corpus_028.json").exists(),
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "IMPORT_ORIGINAL_PILOT_029.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"ok": all(report["expected_match"].values()), **report["expected_match"], "checks": ver200["checks"]}, indent=2))
    return 0 if report["sha256_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
