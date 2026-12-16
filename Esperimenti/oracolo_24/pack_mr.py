"""Chiude lo ZIP diagnostico. Non certifica il libro."""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "Esperimenti" / "oracolo_24" / "mr_stage"
EVID = ROOT / "Esperimenti" / "oracolo_24" / "evidence"
PDF = ROOT / "Esperimenti" / "oracolo_24" / "Oracolo_diagnostico_A5.pdf"
DEFICIT = ROOT / "Esperimenti" / "oracolo_24" / "deficit.jsonl"
REVIEW = ROOT / "Must review"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review"
SHOTS = (
    "libro_copertina.png",
    "libro_richiesta.png",
    "libro_porte.png",
    "mix_candidati.png",
    "qualita_simili.png",
    "libreria_semi.png",
)


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def main() -> None:
    evidence = STAGE / "evidence"
    replay = STAGE / "replay"
    evidence.mkdir(parents=True, exist_ok=True)
    replay.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(PDF, replay / PDF.name)
    shutil.copyfile(DEFICIT, replay / DEFICIT.name)
    request = ROOT / "Esperimenti" / "oracolo_24" / "richiesta_mix.jsonl"
    if request.is_file():
        shutil.copyfile(request, replay / request.name)
    for name in SHOTS:
        shutil.copyfile(EVID / name, evidence / name)
    files = sorted(
        path for path in STAGE.rglob("*")
        if path.is_file() and path.name != "manifest.json"
    )
    manifest = {
        "schema": "must-review-v2",
        "mandate": "ventiquattro_porte_2026-12-15",
        "status": "PARTIAL",
        "approved": False,
        "certified": False,
        "current": False,
        "lock": False,
        "files": [
            {
                "path": path.relative_to(STAGE).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": _sha(path),
            }
            for path in files
        ],
        "excluded": [
            "schede T-PAS",
            "font",
            "serbatoio 6700",
            "PDF modello del supervisore",
        ],
    }
    (STAGE / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"MustReview_ORACOLO_24_PORTE_{stamp}_DIAGNOSTICO.zip"
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    old = list(REVIEW.glob("MustReview_*.zip"))
    for path in old:
        shutil.move(str(path), str(ARCHIVE / path.name))
    readme_old = REVIEW / "README.md"
    if readme_old.is_file():
        shutil.copyfile(readme_old, ARCHIVE / f"README_prima_di_{stamp}.md")
    out = REVIEW / name
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(p for p in STAGE.rglob("*") if p.is_file()):
            archive.write(path, path.relative_to(STAGE).as_posix())
    regular = [info for info in zipfile.ZipFile(out).infolist() if not info.is_dir()]
    readme = (
        "# Must Review ufficiale — Ventiquattro porte, diagnostico\n\n"
        f"- ZIP: `{name}`\n"
        f"- SHA256: `{_sha(out)}`\n"
        f"- File nello ZIP: {len(regular)}\n"
        "- Il foglio è dentro lo ZIP: `replay/Oracolo_diagnostico_A5.pdf`.\n"
        "- Stato: PARTIAL. Porte pronte: 0. Non è il libro. "
        "Nessun LOCK, nessun CURRENT, nessuna certificazione.\n"
        "- Si apre come un archivio normale. Le schermate sono in `evidence/`.\n"
    )
    readme_old.write_text(readme, encoding="utf-8")
    print(name)
    print(_sha(out))
    print(len(regular))


if __name__ == "__main__":
    main()
