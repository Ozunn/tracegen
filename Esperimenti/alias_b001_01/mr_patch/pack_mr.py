# -*- coding: utf-8 -*-
"""Chiude il Must Review della patch. Non genera un libro."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STAGE = Path(__file__).resolve().parent
DEST = ROOT / "Must review"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review"
IN = ROOT / "Esperimenti/alias_b001_01/patch_incoming"

COPIES = {
    "studio/services/alias_staging_guard.py": "studio/services/alias_staging_guard.py",
    "studio/services/metro_safety.py": "studio/services/metro_safety.py",
    "studio/services/alias_b001_staging.py": "studio/services/alias_b001_staging.py",
    "sources/studio/services/identity_pool.py": "studio/services/identity_pool.py",
    "sources/studio/services/project_store.py": "studio/services/project_store.py",
    "sources/studio/services/split_service.py": "studio/services/split_service.py",
    "sources/studio/services/alias_b001_lot_note.py": "studio/services/alias_b001_lot_note.py",
    "sources/studio/services/library_phrase_view.py": "studio/services/library_phrase_view.py",
    "sources/AGENTS.md": "AGENTS.md",
    "sources/SCHEMA_STORE.md": "Esperimenti/alias_b001_01/mr_patch/SCHEMA_STORE.md",
    "evidence/libreria_candidati.png": "Esperimenti/alias_b001_01/evidence/libreria_candidati.png",
    "evidence/spezza_proposta.png": "Esperimenti/alias_b001_01/evidence/spezza_proposta.png",
    "evidence/AUDIT_PATCH.md": "Esperimenti/alias_b001_01/AUDIT_PATCH.md",
    "evidence/CHECKPOINT_PATCH.md": "Esperimenti/alias_b001_01/CHECKPOINT_PATCH.md",
    "replay/test_patch.py": "Esperimenti/alias_b001_01/patch_incoming/replay/test_patch.py",
    "replay/test_metro_safety.py": "Esperimenti/alias_b001_01/patch_incoming/replay/test_metro_safety.py",
    "replay/TEST_RESULTS.txt": "Esperimenti/alias_b001_01/patch_incoming/replay/TEST_RESULTS.txt",
    "replay/staging.patch": "Esperimenti/alias_b001_01/patch_incoming/staging.patch",
    "replay/baseline/studio/services/metro_clause.py": "Esperimenti/alias_b001_01/patch_incoming/replay/baseline/studio/services/metro_clause.py",
    "replay/baseline/studio/services/oracle_porte_context.py": "Esperimenti/alias_b001_01/patch_incoming/replay/baseline/studio/services/oracle_porte_context.py",
    "replay/baseline/studio/services/oracle_porte_verify.py": "Esperimenti/alias_b001_01/patch_incoming/replay/baseline/studio/services/oracle_porte_verify.py",
    "Esperimenti/alias_b001_01/incoming/alias_output.jsonl": "Esperimenti/alias_b001_01/incoming/alias_output.jsonl",
    "Esperimenti/alias_b001_01/incoming/source_decisions.jsonl": "Esperimenti/alias_b001_01/incoming/source_decisions.jsonl",
    "Esperimenti/alias_b001_01/incoming/source_index.json": "Esperimenti/alias_b001_01/incoming/source_index.json",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    work = STAGE / "_zip"
    if work.exists():
        shutil.rmtree(work)
    for arc, rel in COPIES.items():
        target = work / arc
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, target)
    for name in (
        "00_LEGGIMI.md",
        "01_HANDOVER_TEMP.md",
        "02_MAPPA_PROVE.md",
        "03_AUTORE_COLLAUDO.md",
    ):
        shutil.copy2(STAGE / name, work / name)
    diff = subprocess.run(
        [
            "git", "diff", "--",
            "studio/services/project_store.py",
            "studio/services/split_service.py",
            "studio/qml/stations/SplitPage.qml",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    (work / "replay/diff_tracciati.patch").write_text(diff.stdout or "", encoding="utf-8", newline="\n")
    checks = {
        "schema": "tracegen_checks_v2",
        "phase": "alias_b001_01_patch",
        "status": "PARTIAL",
        "book": False,
        "rows": 122,
        "pool_in": 0,
        "recomposes": 122,
        "contract_verified": 0,
        "needs_review": 122,
        "guard_sha256": sha256(ROOT / "studio/services/alias_staging_guard.py"),
        "metro_safety_sha256": sha256(ROOT / "studio/services/metro_safety.py"),
        "index_sha256": sha256(ROOT / "Esperimenti/alias_b001_01/incoming/source_index.json"),
        "audit": "CONFERMATO",
        "undo_demonstrated": False,
        "semantic": "UNKNOWN",
    }
    (work / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    listed = []
    for path in sorted(work.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            listed.append({"path": path.relative_to(work).as_posix(), "bytes": path.stat().st_size, "sha256": sha256(path)})
    manifest = {
        "schema": "tracegen_must_review_manifest_v2",
        "mandate": "Patch B001.01, ingresso reale nel pool",
        "baseline": "MustReview_ALIAS_B001_01_20261215_185042.zip",
        "status": "PARTIAL",
        "book": False,
        "excluded": ["database frasi completo", "pesi Stanza", "dizionario Morph-it intero", "PDF libro", "replay/baseline da non installare"],
        "files": listed,
    }
    (work / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    name = f"MustReview_B001_01_PATCH_{stamp}.zip"
    zip_path = DEST / name
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(work.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(work).as_posix())
    regular = [item for item in zipfile.ZipFile(zip_path).infolist() if not item.is_dir()]
    digest = sha256(zip_path)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    readme = DEST / "README.md"
    if readme.is_file():
        shutil.copy2(readme, ARCHIVE / f"README_prima_di_{stamp}.md")
    for old in DEST.glob("MustReview_*.zip"):
        if old.resolve() != zip_path.resolve():
            shutil.move(str(old), str(ARCHIVE / old.name))
    loose = DEST / "da smistare"
    if loose.exists():
        shutil.move(str(loose), str(ARCHIVE / f"da_smistare_patch_b001_01_prima_di_{stamp}"))
    readme.write_text(
        "\n".join([
            "# Must Review ufficiale — patch B001.01",
            "",
            f"- ZIP: `{name}`",
            f"- SHA256: `{digest}`",
            f"- File nello ZIP: {len(regular)}",
            "- Stato: PARZIALE. 122 candidati, 0 ingressi nel pool anche con scheda approvata e lucchetto. Tagli che ricompongono: 122. Contratto verificato: 0. Da revisionare: 122.",
            "- Audit indipendente CONFERMATO, dentro lo ZIP.",
            "- Non è il libro. Nessun LOCK, nessun CURRENT, nessun PDF nuovo.",
            "- I sorgenti del pool sono in `sources/studio/services/`. Le prove del plico si rifanno da `replay/`.",
            "- `replay/baseline/` non va installato. L'annullamento del lotto non è stato provato.",
            "- Il pacchetto precedente e il plico della patch sono in `Evergreen/archive_must_review/`.",
            "",
        ]),
        encoding="utf-8",
        newline="\n",
    )
    shutil.rmtree(work)
    print(json.dumps({"zip": name, "sha256": digest, "files": len(regular)}))


if __name__ == "__main__":
    main()
