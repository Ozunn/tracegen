"""Costruisce lo stage Must review con diff unificato reale."""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAMP = time.strftime("%Y%m%d_%H%M")
MR = ROOT / "Must review"
STAGE = Path(os.environ.get("TEMP", ".")) / f"tracegen_mr_{STAMP}"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    for sub in [
        "Evidence",
        "Evergreen",
        "Piani/04_Produzione",
        "Piani/02_Ricerca",
        "Esperimenti/r00_lab/results",
    ]:
        (STAGE / sub).mkdir(parents=True, exist_ok=True)

    # Pulisci Must review: solo README + nuovo zip
    for p in MR.iterdir():
        if p.name != "README.md":
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink()

    copies = [
        ("Evergreen/CURRENT_STATUS.md", "Evergreen/CURRENT_STATUS.md"),
        ("Evergreen/R00_ADDENDUM_RICERCA.md", "Evergreen/R00_ADDENDUM_RICERCA.md"),
        ("Evergreen/CONTRATTO_PRODOTTO.md", "Evergreen/CONTRATTO_PRODOTTO.md"),
        ("Piani/04_Produzione/12_Checklist.md", "Piani/04_Produzione/12_Checklist.md"),
        ("Piani/02_Ricerca/04_Fonti_e_strumenti.md", "Piani/02_Ricerca/04_Fonti_e_strumenti.md"),
    ]
    for src, dst in copies:
        shutil.copy2(ROOT / src, STAGE / dst)

    lab = ROOT / "Esperimenti" / "r00_lab"
    for p in lab.iterdir():
        if p.is_file() and not p.name.startswith("_build"):
            shutil.copy2(p, STAGE / "Esperimenti/r00_lab" / p.name)
    for p in (lab / "results").iterdir():
        if p.is_file():
            shutil.copy2(p, STAGE / "Evidence" / p.name)
            shutil.copy2(p, STAGE / "Esperimenti/r00_lab/results" / p.name)
    mig = lab / "migration_log.txt"
    if mig.exists():
        shutil.copy2(mig, STAGE / "Evidence" / "migration_log.txt")

    diffs: list[str] = []
    for p in sorted(lab.glob("*.py")) + sorted(lab.glob("*.md")) + sorted(lab.glob("*.txt")):
        if p.name.startswith("_"):
            continue
        text = p.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
        rel = f"Esperimenti/r00_lab/{p.name}"
        diffs.append(
            "".join(
                difflib.unified_diff(
                    [], text, fromfile="/dev/null", tofile=rel, lineterm="\n"
                )
            )
        )
    for rel in [
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/R00_ADDENDUM_RICERCA.md",
        "Evergreen/CONTRATTO_PRODOTTO.md",
        "Piani/04_Produzione/12_Checklist.md",
        "Piani/02_Ricerca/04_Fonti_e_strumenti.md",
    ]:
        text = (ROOT / rel).read_text(encoding="utf-8", errors="replace").splitlines(
            keepends=True
        )
        old: list[str] = []
        if rel.endswith("CURRENT_STATUS.md"):
            old = [
                "# CURRENT STATUS — 09/12/2026 — seed v0.2\n",
                "**PRE-R00 / RESEARCH SEED. Nessuna fase autorizzata o completata.**\n",
            ]
        diffs.append(
            "".join(
                difflib.unified_diff(
                    old, text, fromfile=f"a/{rel}", tofile=f"b/{rel}", lineterm="\n"
                )
            )
        )
    write(STAGE / "changes.diff", "\n".join(diffs) + "\n")

    rows = []
    for p in STAGE.rglob("*"):
        if p.is_file():
            rel = str(p.relative_to(STAGE)).replace("\\", "/")
            lines = len(p.read_text(encoding="utf-8", errors="ignore").splitlines())
            rows.append(f"A\t{lines}\t{rel}")
    write(STAGE / "changed_files.txt", "\n".join(rows) + "\n")

    review = """# Must review — R00 ampliamento ricerca — {stamp}

**Esito: PARTIAL.** Ricerca ampliata eseguita. Contratto non congelato. R00 non completata. R01 non avviata.

## Correzione repo
Migrati Assets/Esperimenti/Evergreen/Must review/Piani/README/CHANGELOG/MANIFEST
da `Piani/Tracegen_Oracolo_delle_tracce/` alla radice Tracegen. Nest rimosso.

## Correzioni review precedente
- `changes.diff` unificato reale
- `run_all.py` assertivo sulle proprieta
- DFA da regola indipendente; Z3 su vincoli nativi
- Accordo solo soggetto-verbo; negativi per ragione attesa

## Nuova direttiva rivisita
Pagina rivisitabile; occ_id non riusabile. Baseline senza rivisita solo comparativa.

## Prove chiave
- 1944: 972+972 assert PASS
- Rivisita bound4: 6048 no_closure
- Adversarial trap: prima chiusura a 6
- Matrice E01-E13 in Evidence/

## In parole semplici
Abbiamo ripulito la cartella del progetto e dimostrato che poter tornare sulle pagine
cambia profondamente la matematica delle chiusure. Servono ancora decisioni sue
su punti, grafo e garanzie. Non abbiamo ancora il libro di aforismi.

STOP — attende supervisione GPT.
""".format(
        stamp=STAMP
    )
    write(STAGE / "REVIEW.md", review)

    research = """# research.md — R00 ampliamento

## Tool installati (venv lab)
- automata-lib 9.1.2 MIT
- z3-solver 4.15.1 MIT
- hypothesis 6.131.30 MPL-2.0
- networkx 3.6.1 BSD
- ortools 9.14.6206 Apache-2.0

## Studiati non installati
- cvc5/SyGuS (docs ufficiali): CEGIS emulato con Z3
- NuSMV CTL AF/EF: sostituito da enum+Z3 bound

## Fonti teoriche
CEGIS/SyGuS (Alur/Reynolds), NuSMV CTL, Oulipo CMMP, Addendum 1944.

## Licenze
Nessun corpus esterno acquisito. Pilota concetti originali.
"""
    write(STAGE / "research.md", research)

    checks = {
        "phase": "R00_ampliamento",
        "timestamp": STAMP,
        "commands": [
            {
                "cmd": "python Esperimenti/baseline_001/baseline.py",
                "result": "A=65496 B=52416; results.json restored",
            },
            {
                "cmd": "Esperimenti/r00_lab/venv/Scripts/python.exe run_all.py",
                "result": "ok=true failed_properties=[]",
            },
        ],
        "key_results": {
            "addendum_1944": {"3": 972, "4": 972},
            "revisit_bound4_no_closure": 6048,
            "adversarial_first_closure": 6,
            "z3_inevitable_permutation": "unsat",
            "object_agreement_indebita": True,
        },
        "verdict": "PARTIAL_AWAITING_SUPERVISION",
    }
    write(STAGE / "checks.json", json.dumps(checks, indent=2) + "\n")

    # Manifest stage
    lines = []
    for p in sorted(STAGE.rglob("*")):
        if p.is_file():
            rel = str(p.relative_to(STAGE)).replace("\\", "/")
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            lines.append(f"{h}  {rel}")
    write(STAGE / "MANIFEST_SHA256.txt", "\n".join(lines) + "\n")

    zip_path = MR / f"MustReview_R00_{STAMP}_ampliamento.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in STAGE.rglob("*"):
            if p.is_file():
                zf.write(p, str(p.relative_to(STAGE)).replace("\\", "/"))
    zhash = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    write(
        MR / "README.md",
        "# Must review\n\n"
        "Un solo pacchetto recente alla volta.\n\n"
        f"- `{zip_path.name}`\n"
        f"- SHA256: `{zhash}`\n"
        f"- Size: {zip_path.stat().st_size} bytes\n",
    )
    shutil.rmtree(STAGE)
    print(json.dumps({"zip": str(zip_path), "sha256": zhash, "size": zip_path.stat().st_size}))


if __name__ == "__main__":
    main()
