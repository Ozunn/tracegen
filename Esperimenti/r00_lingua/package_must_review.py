"""Crea lo ZIP Must review differenziale del ciclo R00-lingua."""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = Path(__file__).resolve().parent
MUST = ROOT / "Must review"
STAMP = datetime.now().strftime("%Y%m%d_%H%M")
ZIP_NAME = f"MustReview_R00_{STAMP}_lingua.zip"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def collect() -> list[tuple[Path, str]]:
    items: list[tuple[Path, str]] = []

    def add(path: Path, arc: str) -> None:
        if path.is_file():
            items.append((path, arc))

    for rel in [
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/R00_ADDENDUM_RICERCA.md",
        "Evergreen/CONTRATTO_PRODOTTO.md",
        "Evergreen/00_ANCORA_GPT.md",
        "Piani/04_Produzione/12_Checklist.md",
        "Piani/02_Ricerca/04_Fonti_e_strumenti.md",
    ]:
        add(ROOT / rel, rel.replace("\\", "/"))

    for py in LAB.glob("*.py"):
        if py.name == "package_must_review.py":
            continue
        add(py, f"Esperimenti/r00_lingua/{py.name}")

    # risultati (no cache, no venv)
    res = LAB / "results"
    for p in res.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts:
            add(p, f"Esperimenti/r00_lingua/results/{p.relative_to(res).as_posix()}")

    corp = LAB / "corpus"
    for name in ("manifest.json", "sample_review.json"):
        add(corp / name, f"Esperimenti/r00_lingua/corpus/{name}")
    # jsonl se piccolo
    jl = corp / "pilot_records.jsonl"
    if jl.exists() and jl.stat().st_size < 2_000_000:
        add(jl, "Esperimenti/r00_lingua/corpus/pilot_records.jsonl")

    return items


def main() -> None:
    MUST.mkdir(exist_ok=True)
    # rimuovi ZIP precedenti nella cartella Must review
    for old in MUST.glob("MustReview_R00_*.zip"):
        old.unlink()

    files = collect()
    staging_list = LAB / "results" / "must_review_filelist.json"
    staging_list.write_text(
        json.dumps([a for _, a in files], indent=2) + "\n", encoding="utf-8"
    )
    # aggiorna entry filelist se gia presente da collect(), altrimenti aggiungi
    files = [(p, a) for p, a in files if not a.endswith("must_review_filelist.json")]
    files.append((staging_list, "Esperimenti/r00_lingua/results/must_review_filelist.json"))

    manifest_rows = []
    zip_path = MUST / ZIP_NAME
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        seen = set()
        for path, arc in files:
            if arc in seen:
                continue
            seen.add(arc)
            zf.write(path, arcname=arc)
            manifest_rows.append({"path": arc, "sha256": sha256_file(path), "bytes": path.stat().st_size})
        # README interno
        readme = (
            "# Must review R00-lingua\n\n"
            "Ciclo PROMPT 003. R00 NON chiusa. Contratto NON congelato. R01 NON avviata.\n\n"
            "Riproduzione: Esperimenti/r00_lingua/results/REPRODUCE.md\n"
            "Dipendenze: Esperimenti/r00_lingua/results/DEPENDENCIES.md\n"
            "Esclusi: venv, cache Morph-it/GF binari, OCR pesanti.\n"
        )
        zf.writestr("README_MUST_REVIEW.md", readme)
        manifest_rows.append(
            {
                "path": "README_MUST_REVIEW.md",
                "sha256": hashlib.sha256(readme.encode()).hexdigest(),
                "bytes": len(readme.encode()),
            }
        )
        zf.writestr(
            "MANIFEST_SHA256.json",
            json.dumps(manifest_rows, indent=2, ensure_ascii=False) + "\n",
        )

    digest = sha256_file(zip_path)
    (MUST / "README.md").write_text(
        "# Must review\n\n"
        "Un solo pacchetto recente alla volta.\n\n"
        f"- `{ZIP_NAME}`\n"
        f"- SHA256: `{digest}`\n"
        f"- Size: {zip_path.stat().st_size} bytes\n"
        "- Contenuto: Evergreen aggiornati, checklist, fonti, lab r00_lingua (sorgenti+results+corpus sample), "
        "REPRODUCE, DEPENDENCIES, G0-G3, summary.\n"
        "- Esclusi: venv, cache, binari GF, OCR integrali.\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": str(zip_path), "sha256": digest, "n_files": len(files)}, indent=2))


if __name__ == "__main__":
    main()
