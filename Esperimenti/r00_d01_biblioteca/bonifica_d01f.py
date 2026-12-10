"""Bonifica: rimuove corpus stranieri e infrastruttura traduzione. Inventario pre/post."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HIST = ROOT / "Storico_essenziale_D01F"
REPORT = ROOT / "results" / "BONIFICA_D01F.json"

# percorsi da rimuovere dall'attivo (file/dir)
REMOVE = [
    "editorial",
    "DISCONTINUED",
    "spike_translate_d01d.py",
    "build_translation_queue.py",
    "build_translation_review.py",
    "REVIEW_TRANSLATIONS.html",
    "REVIEW_TRANSLATIONS.md",
    "Biblioteca/ITALIAN_REFERENCE_LIBRARY",
    "Biblioteca/SOURCE_LIBRARY/CORPUS_APPROVED.jsonl",
    "Biblioteca/SOURCE_LIBRARY/snapshots/dhp_en_sujato_units.jsonl",
    "Biblioteca/Buddhismo",
    "Biblioteca/Zen",
    "Biblioteca/Taoismo",
    "Biblioteca/Poesia_filosofica",
    "Biblioteca/Stoicismo",
    "Biblioteca/Multilingue",
    "Biblioteca/Candidati",
    "Biblioteca/Altre_tradizioni",
    "CORPUS_CANDIDATI.jsonl",
    "results/TRANSLATION_QUEUE.jsonl",
    "results/TRANSLATION_QUEUE_STATS.json",
    "results/CHATGPT_EXPORT_LOT_001.json",
    "results/CHATGPT_EXPORT_LOT_001.jsonl",
    "results/ITALIAN_CORPUS.jsonl",
    "results/REVIEW_ITALIAN_CORPUS.html",
    "results/REVIEW_ITALIAN_CORPUS.md",
    "Tracegen_core/out/TRANSLATION_QUEUE.jsonl",
    "Tracegen_core/out/ITALIAN_CORPUS.jsonl",
    "Tracegen_core/out/REVIEW_ITALIAN_CORPUS.html",
    "Tracegen_core/out/REVIEW_ITALIAN_CORPUS.md",
    "Tracegen_core/fixtures/benchmark_heldout.jsonl",  # moved later; delete old mix-in
]

KEEP_HISTORY_COPY = [
    "results/DECISION_LOG_D01E.md",
    "results/DEPENDENCIES_D01E.md",
    "DISCONTINUED/README.md",
]


def du(path: Path) -> int:
    if path.is_file():
        return path.stat().st_size
    if path.is_dir():
        return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
    return 0


def inventory() -> dict:
    files = [p for p in ROOT.rglob("*") if p.is_file() and "venv" not in p.parts and "__pycache__" not in p.parts]
    return {
        "n_files": len(files),
        "bytes": sum(p.stat().st_size for p in files),
    }


def main() -> int:
    HIST.mkdir(parents=True, exist_ok=True)
    pre = inventory()
    removed = []
    freed = 0
    # preserve minimal historical notes
    for rel in KEEP_HISTORY_COPY:
        src = ROOT / rel
        if src.exists():
            dest = HIST / src.name
            dest.write_bytes(src.read_bytes())

    for rel in REMOVE:
        p = ROOT / rel
        if not p.exists():
            continue
        size = du(p)
        # keep tiny hash note for large removed corpora
        note = HIST / (rel.replace("/", "__") + ".REMOVED.txt")
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(f"removed:{rel}\nbytes:{size}\n", encoding="utf-8")
        if p.is_dir():
            shutil.rmtree(p)
        else:
            p.unlink()
        removed.append({"path": rel, "bytes": size})
        freed += size

    # wipe heavy EN/ZH caches under .cache/candidates if present
    cand = ROOT / ".cache" / "candidates"
    if cand.exists():
        size = du(cand)
        note = HIST / "cache_candidates.REMOVED.txt"
        note.write_text(f"removed:.cache/candidates\nbytes:{size}\n", encoding="utf-8")
        shutil.rmtree(cand)
        removed.append({"path": ".cache/candidates", "bytes": size})
        freed += size

    post = inventory()
    report = {
        "pre": pre,
        "post": post,
        "removed": removed,
        "freed_bytes": freed,
        "freed_MB": round(freed / (1024 * 1024), 2),
        "note": "Storico essenziale in Storico_essenziale_D01F/; Git history untouched",
    }
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
