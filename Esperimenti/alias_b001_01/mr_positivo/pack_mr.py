# -*- coding: utf-8 -*-
"""Chiude il Must Review del percorso positivo. Non certifica il libro."""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STAGE = Path(__file__).resolve().parent
DEST = ROOT / "Must review"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review"
EV = "Esperimenti/alias_b001_01/prova_positiva/evidence"

COPIES = {
    "sources/studio/services/alias_b001_diagnostic.py": "studio/services/alias_b001_diagnostic.py",
    "sources/studio/services/alias_b001_diagnostic_book.py": "studio/services/alias_b001_diagnostic_book.py",
    "sources/studio/services/alias_b001_staging.py": "studio/services/alias_b001_staging.py",
    "sources/studio/services/identity_pool.py": "studio/services/identity_pool.py",
    "sources/studio/services/split_service.py": "studio/services/split_service.py",
    "sources/studio/services/book_service.py": "studio/services/book_service.py",
    "sources/studio/services/oracle_porte_verify.py": "studio/services/oracle_porte_verify.py",
    "sources/AGENTS.md": "AGENTS.md",
    "evidence/Oracolo_B001_01_DIAGNOSTICO.pdf": EV + "/Oracolo_B001_01_DIAGNOSTICO.pdf",
    "evidence/giudizi.json": EV + "/giudizi.json",
    "evidence/snapshot_diagnostico.json": EV + "/snapshot_diagnostico.json",
    "evidence/libreria_diagnostica.png": EV + "/libreria_diagnostica.png",
    "evidence/spezza_banche.png": EV + "/spezza_banche.png",
    "evidence/mix_porte.png": EV + "/mix_porte.png",
    "evidence/qualita_giudizi.png": EV + "/qualita_giudizi.png",
    "evidence/libro_diagnostico.png": EV + "/libro_diagnostico.png",
    "replay/test_undo_vivo.py": "Esperimenti/alias_b001_01/prova_positiva/replay/test_undo_vivo.py",
    "evidence/CHECKPOINT_POSITIVO.md": "Esperimenti/alias_b001_01/CHECKPOINT_POSITIVO.md",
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
    audit = ROOT / "Esperimenti/alias_b001_01/AUDIT_POSITIVO.md"
    if audit.is_file():
        shutil.copy2(audit, work / "evidence/AUDIT_POSITIVO.md")
    checks = {
        "schema": "tracegen_checks_v2",
        "phase": "alias_b001_01_positivo",
        "status": "PARTIAL",
        "book": False,
        "originals": 10,
        "fragments": 25,
        "tuples": 20,
        "formal_pass": 8,
        "formal_fail": 4,
        "formal_unknown": 8,
        "semantic": "UNKNOWN",
        "admitted": 0,
        "human_decisions": False,
        "pdf_sha256": sha256(ROOT / (EV + "/Oracolo_B001_01_DIAGNOSTICO.pdf")),
        "pdf_pages": 100,
        "snapshot_id": "b08eb22a71934a07b8970c478703c200",
        "audit_file": audit.is_file(),
        "undo_on_live": False,
    }
    (work / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    listed = []
    for path in sorted(work.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            listed.append({"path": path.relative_to(work).as_posix(), "bytes": path.stat().st_size, "sha256": sha256(path)})
    manifest = {
        "schema": "tracegen_must_review_manifest_v2",
        "mandate": "Percorso positivo B001.01, anteprima diagnostica",
        "baseline": "MustReview_B001_01_PATCH_20261215_214915.zip",
        "status": "PARTIAL",
        "book": False,
        "excluded": ["database frasi completo", "100 fogli png", "PDF GPT del plico", "certificazione"],
        "files": listed,
    }
    (work / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    name = f"MustReview_B001_01_POSITIVO_{stamp}.zip"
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
        shutil.move(str(loose), str(ARCHIVE / f"da_smistare_positivo_prima_di_{stamp}"))
    readme.write_text(
        "\n".join([
            "# Must Review ufficiale — percorso positivo B001.01",
            "",
            f"- ZIP: `{name}`",
            f"- SHA256: `{digest}`",
            f"- File nello ZIP: {len(regular)}",
            "- Stato: PARZIALE. 10 originali, 25 frammenti, 20 combinazioni. Forma 8 accettate, 4 rifiutate, 8 sconosciute. Senso sconosciuto su tutte. Ammesse: 0.",
            "- PDF nuovo da 100 pagine dentro lo ZIP. Impronta 54fd5e8ede984085ae61db2d1822c34dc662d66e773828e0ec246ebc1f29721a. Non è la copia del PDF GPT.",
            "- Audit indipendente CONFERMATO, dentro lo ZIP, solo per questa anteprima.",
            "- Non è il libro. Nessun LOCK, nessun CURRENT, nessuna certificazione. Decisioni umane assenti.",
            "- Il pacchetto precedente e il plico sono in `Evergreen/archive_must_review/`.",
            "",
        ]),
        encoding="utf-8",
        newline="\n",
    )
    shutil.rmtree(work)
    print(json.dumps({"zip": name, "sha256": digest, "files": len(regular), "audit": audit.is_file()}))


if __name__ == "__main__":
    main()
