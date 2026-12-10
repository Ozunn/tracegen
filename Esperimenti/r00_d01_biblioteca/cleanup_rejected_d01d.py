"""Bonifica corpus respinti D01-D (Epitteto, Leopardi attivo, Sun Tzu falso, residuali)."""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HIST = ROOT / "Biblioteca" / "Storico_minimo"
QUAR = ROOT / "Biblioteca" / "Quarantena"
REPORT = ROOT / "CORPUS_CLEANUP.md"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(65536), b""):
            h.update(c)
    return h.hexdigest()


def main() -> None:
    HIST.mkdir(parents=True, exist_ok=True)
    removed = []
    freed = 0
    targets = [
        ROOT / ".cache" / "candidates" / "epictetus_enchiridion_long_132.txt",
        ROOT / ".cache" / "snapshots_d01c" / "epitteto_manuale.json",
        ROOT / ".cache" / "snapshots_d01c" / "epitteto_manuale.json.meta.json",
        ROOT / "corpus" / "tatoeba_proverb.jsonl",
        ROOT / "corpus" / "verified.jsonl",
        ROOT / "corpus" / "linguistic.jsonl",
        ROOT / "corpus" / "raw_extracted.jsonl",
        ROOT / "corpus" / "commercial_admissible.jsonl",
    ]
    # snapshot Leopardi: non cancellare interi; spostare indice attivo se presente
    for p in targets:
        if not p.exists():
            continue
        digest = sha(p)
        size = p.stat().st_size
        meta = {
            "path": str(p),
            "sha256": digest,
            "bytes": size,
            "removed_utc": datetime.now(timezone.utc).isoformat(),
            "reason": "REJECTED_EDITORIAL_D01D",
        }
        (HIST / (p.name + ".REMOVED.json")).write_text(json.dumps(meta, indent=2), encoding="utf-8")
        p.unlink()
        removed.append(meta)
        freed += size

    # Quarantena Leopardi: lasciare file ma marcare REJECTED
    note = QUAR / "LEOPARDI_REJECTED.md"
    note.write_text(
        "# Leopardi — REJECTED D01-D\n\n"
        "Decisioni autore+supervisore: REJECTED.\n"
        "Snapshot storici in `.cache/snapshots` conservati solo per riproducibilita tecnica.\n"
        "Non fanno parte della biblioteca attiva.\n",
        encoding="utf-8",
    )

    # aggiorna cleanup report append
    block = [
        "",
        "## D01-D bonifica (respinti)",
        f"Data UTC: {datetime.now(timezone.utc).isoformat()}",
        f"Spazio liberato aggiuntivo: **{freed/1024/1024:.2f} MB** ({freed} bytes).",
        "",
        "### Rimosso",
    ]
    for m in removed:
        block.append(f"- `{m['path']}` ({m['bytes']} bytes) sha256={m['sha256'][:16]}…")
    if not removed:
        block.append("- (nessun file residuo da rimuovere; gia assenti)")
    block += [
        "",
        "### Motivazioni",
        "- Epitteto IT/EN e falso Sun Tzu (#132): REJECTED.",
        "- Leopardi Pensieri: REJECTED (snapshot tecnici conservati).",
        "- Tatoeba/OCR: gia rifiutati; residuali rimossi se presenti.",
        "",
    ]
    prev = REPORT.read_text(encoding="utf-8") if REPORT.exists() else "# CORPUS_CLEANUP\n"
    REPORT.write_text(prev + "\n".join(block), encoding="utf-8")
    print(json.dumps({"freed_bytes": freed, "removed_n": len(removed)}, indent=2))


if __name__ == "__main__":
    main()
