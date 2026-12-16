# -*- coding: utf-8 -*-
"""Chiude il Must Review del sottolotto. Non genera un libro."""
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
PY = ROOT / ".venv_tracegen" / "Scripts" / "python.exe"

COPIES = {
    "sources/studio/services/oracle_porte_context.py": "studio/services/oracle_porte_context.py",
    "sources/studio/services/oracle_porte_verify.py": "studio/services/oracle_porte_verify.py",
    "sources/studio/services/oracle_porte_revd.py": "studio/services/oracle_porte_revd.py",
    "sources/studio/services/oracle_porte_revf.py": "studio/services/oracle_porte_revf.py",
    "sources/studio/services/oracle_porte_revf_check.py": "studio/services/oracle_porte_revf_check.py",
    "sources/studio/services/oracle_24_census.py": "studio/services/oracle_24_census.py",
    "sources/studio/services/metro_clause.py": "studio/services/metro_clause.py",
    "sources/studio/services/alias_b001_staging.py": "studio/services/alias_b001_staging.py",
    "sources/AGENTS.md": "AGENTS.md",
    "evidence/prima.json": "Esperimenti/stanza_probe/prima.json",
    "evidence/tagli.json": "Esperimenti/stanza_probe/tagli.json",
    "evidence/benchmark_prima.jsonl": "Esperimenti/alias_b001_01/evidence/benchmark_prima.jsonl",
    "evidence/benchmark_dopo.jsonl": "Esperimenti/alias_b001_01/evidence/benchmark_dopo.jsonl",
    "evidence/benchmark_prima_score.json": "Esperimenti/alias_b001_01/evidence/benchmark_prima_score.json",
    "evidence/benchmark_dopo_score.json": "Esperimenti/alias_b001_01/evidence/benchmark_dopo_score.json",
    "evidence/libreria_candidati.png": "Esperimenti/alias_b001_01/evidence/libreria_candidati.png",
    "evidence/spezza_proposta.png": "Esperimenti/alias_b001_01/evidence/spezza_proposta.png",
    "replay/misura_prima.py": "Esperimenti/stanza_probe/misura_prima.py",
    "replay/confronta.py": "Esperimenti/stanza_probe/confronta.py",
    "replay/misura_stanza.py": "Esperimenti/stanza_probe/misura_stanza.py",
    "replay/score_context.py": "Esperimenti/alias_b001_01/incoming/score_context.py",
    "replay/benchmark.tsv": "Esperimenti/alias_b001_01/incoming/benchmark.tsv",
    "replay/test_alias_b001_staging.py": "studio/tests/test_alias_b001_staging.py",
    "replay/test_metro_readings.py": "studio/tests/test_metro_readings.py",
    "replay/alias_output.jsonl": "Esperimenti/alias_b001_01/incoming/alias_output.jsonl",
    "replay/source_decisions.jsonl": "Esperimenti/alias_b001_01/incoming/source_decisions.jsonl",
    "replay/preflight_result.json": "Esperimenti/alias_b001_01/incoming/preflight_result.json",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(args: list[str]) -> str:
    done = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return f"exit {done.returncode}\n{((done.stdout or '') + (done.stderr or '')).strip()}"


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
        "SCHEMA_STAGING.md",
    ):
        dest = work / ("sources/SCHEMA_STAGING.md" if name.startswith("SCHEMA") else name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(STAGE / name, dest)
    audit = ROOT / "Esperimenti/alias_b001_01/AUDIT_INDIPENDENTE.md"
    if audit.is_file():
        shutil.copy2(audit, work / "evidence/AUDIT_INDIPENDENTE.md")
    score = run([str(PY), "-X", "utf8", str(ROOT / "Esperimenti/alias_b001_01/incoming/score_context.py"), str(ROOT / "Esperimenti/alias_b001_01/evidence/benchmark_dopo.jsonl")])
    tests = run([str(PY), "-X", "utf8", str(ROOT / "studio/tests/test_metro_readings.py")])
    checks = {
        "schema": "tracegen_checks_v2",
        "phase": "alias_b001_01",
        "status": "PARTIAL",
        "book": False,
        "rows_staging": 122,
        "formal_before": 25,
        "formal_after": 28,
        "semantic": "UNKNOWN",
        "audit_file": audit.is_file(),
        "score_dopo": score,
        "metro_test": tests,
    }
    (work / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    listed = []
    for path in sorted(work.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            listed.append({"path": path.relative_to(work).as_posix(), "bytes": path.stat().st_size, "sha256": sha256(path)})
    manifest = {
        "schema": "tracegen_must_review_manifest_v2",
        "mandate": "Alias B001.01 import e diagnosi",
        "baseline": "working tree 2026-12-15, non un commit",
        "status": "PARTIAL",
        "book": False,
        "excluded": ["database frasi completo", "pesi Stanza", "dizionario Morph-it intero", "PDF libro"],
        "files": listed,
    }
    (work / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    name = f"MustReview_ALIAS_B001_01_{stamp}.zip"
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
        shutil.move(str(loose), str(ARCHIVE / f"da_smistare_b001_01_prima_di_{stamp}"))
    readme.write_text(
        "\n".join([
            "# Must Review ufficiale — Alias B001.01",
            "",
            f"- ZIP: `{name}`",
            f"- SHA256: `{digest}`",
            f"- File nello ZIP: {len(regular)}",
            "- Stato: PARZIALE. 122 candidati in staging, 0 approvati. Forma sulle 28 frasi: 25 prima, 28 dopo. Senso: UNKNOWN.",
            "- Non è il libro. Nessun LOCK, nessun CURRENT, nessun PDF nuovo.",
            "- I sorgenti da patchare sono in `sources/studio/services/`. Le predizioni sono in `evidence/benchmark_dopo.jsonl`.",
            "- Il pacchetto precedente e il plico da smistare sono in `Evergreen/archive_must_review/`.",
            "",
        ]),
        encoding="utf-8",
        newline="\n",
    )
    shutil.rmtree(work)
    print(json.dumps({"zip": name, "sha256": digest, "files": len(regular), "audit": audit.is_file()}))


if __name__ == "__main__":
    main()
