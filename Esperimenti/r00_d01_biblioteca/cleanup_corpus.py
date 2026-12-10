"""Bonifica corpus: inventaria, rimuove attivi incompatibili, conserva manifest/hash storici."""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = Path(__file__).resolve().parent
REPORT = LAB / "Biblioteca" / "Manifest" / "CORPUS_CLEANUP.md"
ARCHIVE = LAB / "Biblioteca" / "Storico_minimo"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(65536), b""):
            h.update(c)
    return h.hexdigest()


def size_of(path: Path) -> int:
    if not path.exists():
        return 0
    if path.is_file():
        return path.stat().st_size
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())


def main() -> None:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    inventory = []
    removed = []
    excluded_active = []
    kept = []
    freed = 0

    targets_remove = [
        LAB / "corpus" / "tatoeba_proverb.jsonl",
        LAB / ".cache" / "remote" / "ita_sentences.tsv.bz2",
        LAB / ".cache" / "remote" / "ita_sentences_CC0.tsv.bz2",
        LAB / ".cache" / "remote" / "ita_sentences_CC0.tsv",
        LAB / ".cache" / "remote" / "tags.tar.bz2",
        ROOT / "Esperimenti" / "r00_lingua" / "corpus" / "pilot_records.jsonl",
        ROOT / "Esperimenti" / "r00_lingua" / ".cache" / "raccoltadiprove00giusgoog_djvu.txt",
        ROOT / "Esperimenti" / "r00_lingua" / ".cache" / "bub_gb_PAOZTLWs1v4C_djvu.txt",
        ROOT / "Esperimenti" / "r00_lingua" / ".cache" / "morph-it.tgz",
    ]
    # morph-it.tgz is a dependency archive - DO NOT remove morph extract if needed.
    # Prompt says keep Morph-it! - skip morph-it.tgz removal
    targets_remove = [t for t in targets_remove if "morph-it" not in t.name]

    for p in targets_remove:
        if not p.exists():
            inventory.append({"path": str(p), "status": "already_absent"})
            continue
        info = {"path": str(p), "bytes": size_of(p), "sha256": sha(p) if p.is_file() else None}
        inventory.append(info)
        # keep minimal evidence for tatoeba/ocr: write hash stub
        stub = ARCHIVE / (p.name + ".REMOVED.json")
        stub.write_text(json.dumps({**info, "removed_at": datetime.now(timezone.utc).isoformat()}, indent=2), encoding="utf-8")
        if p.is_file():
            freed += p.stat().st_size
            p.unlink()
        else:
            freed += size_of(p)
            shutil.rmtree(p)
        removed.append(info)

    # Exclude Leopardi from ACTIVE library (move markers, keep snapshots for history)
    active = LAB / "Biblioteca" / "Candidati"
    quarantine = LAB / "Biblioteca" / "Quarantena"
    active.mkdir(parents=True, exist_ok=True)
    quarantine.mkdir(parents=True, exist_ok=True)
    for name in [
        "verified.jsonl",
        "linguistic.jsonl",
        "commercial_admissible.jsonl",
        "raw_extracted.jsonl",
        "biblioteca_d01.sqlite",
    ]:
        src = LAB / "corpus" / name
        if src.exists():
            info = {"path": str(src), "bytes": size_of(src), "sha256": sha(src) if src.is_file() else None}
            inventory.append(info)
            dest = quarantine / f"leopardi_excluded_{name}"
            if not dest.exists():
                shutil.copy2(src, dest)
            # remove from active corpus folder derivatives used as "active"
            if name in {"commercial_admissible.jsonl"}:
                freed += src.stat().st_size
                src.unlink()
                removed.append({**info, "action": "removed_from_active_commercial"})
            else:
                excluded_active.append({**info, "action": "excluded_pending_editorial", "copy": str(dest)})

    # Keep INVALIDATED.md, sample_review, manifests
    for p in [
        ROOT / "Esperimenti" / "r00_lingua" / "corpus" / "INVALIDATED.md",
        ROOT / "Esperimenti" / "r00_lingua" / "corpus" / "manifest.json",
        ROOT / "Esperimenti" / "r00_lingua" / "corpus" / "sample_review.json",
        LAB / ".cache" / "snapshots",
    ]:
        if p.exists():
            kept.append({"path": str(p), "bytes": size_of(p), "why": "storico/riproducibilita"})

    # mark active empty candidate pointer
    (active / "README.md").write_text(
        "Biblioteca attiva vuota dopo bonifica D01-C.\n"
        "I candidati nuovi vanno in questa cartella solo dopo acquisizione conforme alla EDITORIAL_POLICY.\n"
        "Leopardi escluso dall'attivo: vedi Quarantena/ e EDITORIAL_DECISIONS.csv.\n",
        encoding="utf-8",
    )

    report = {
        "when": datetime.now(timezone.utc).isoformat(),
        "freed_bytes": freed,
        "freed_mb": round(freed / (1024 * 1024), 2),
        "removed": removed,
        "excluded_from_active": excluded_active,
        "kept": kept,
        "inventory": inventory,
        "not_removed": [
            "pipeline code",
            "Evergreen/Piani",
            "Morph-it cache if present",
            "GF installs",
            "Leopardi snapshots (history)",
            "test fixtures",
        ],
    }
    (ARCHIVE / "cleanup_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [
        "# CORPUS_CLEANUP — D01-C",
        "",
        f"Data UTC: {report['when']}",
        f"Spazio liberato (file rimossi): **{report['freed_mb']} MB** ({freed} bytes).",
        "",
        "## Rimosso",
    ]
    for r in removed:
        lines.append(f"- `{r['path']}` ({r.get('bytes',0)} bytes)")
    lines += ["", "## Escluso dalla biblioteca attiva (conservato in Quarantena)"]
    for r in excluded_active:
        lines.append(f"- `{r['path']}` → `{r.get('copy')}`")
    lines += ["", "## Conservato"]
    for r in kept:
        lines.append(f"- `{r['path']}` — {r['why']}")
    lines += [
        "",
        "## Motivazioni",
        "- Tatoeba proverbi popolari: direzione editoriale rifiutata dall'autore.",
        "- OCR Giusti invalidato: contaminazione documentale.",
        "- Leopardi: non automaticamente approvato; escluso dall'attivo in attesa di review.",
        "",
        "## Non cancellato",
        "- Codice pipeline, Evergreen, piani, test, Morph-it, GF, risultati storici.",
    ]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # also root-level copy for Must review convenience
    (LAB / "CORPUS_CLEANUP.md").write_text(REPORT.read_text(encoding="utf-8"), encoding="utf-8")
    print(json.dumps({"freed_mb": report["freed_mb"], "removed_n": len(removed), "excluded_n": len(excluded_active)}, indent=2))


if __name__ == "__main__":
    main()
