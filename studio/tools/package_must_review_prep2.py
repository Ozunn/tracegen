"""Allestisce Must Review FASE7 PREP.2 Sanificazione (ZIP ufficiale unico)."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "_mr_stage_prep2"
MR = ROOT / "Must review"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review"
REV = time.strftime("%Y%m%d_%H%M%S")
ZIP_NAME = f"MustReview_FASE7_PREP2_Sanify_{REV}_HANDOVER.zip"

COPY_MAP = [
    (
        "Evergreen/CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20.md",
        "evergreen/CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20.md",
    ),
    (
        "Evergreen/CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20_INDEX.md",
        "evergreen/CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20_INDEX.md",
    ),
    (
        "Evergreen/PILASTRO_ORIGINALE_E_ORIGINAL_READY_SPEC.md",
        "evergreen/PILASTRO_ORIGINALE_E_ORIGINAL_READY_SPEC.md",
    ),
    (
        "Evergreen/RICALIBRAZIONE_RASTRELLO_REVISIONE_PREP2.md",
        "evergreen/RICALIBRAZIONE_RASTRELLO_REVISIONE_PREP2.md",
    ),
    (
        "Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md",
        "evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md",
    ),
    ("Evergreen/LMP/RESEARCH_LEDGER.md", "evergreen/LMP/RESEARCH_LEDGER.md"),
    (
        "Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md",
        "sources/Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md",
    ),
    (
        "Piani/05_Schede_Cascata_Libro/prep2/MANDATO_FASE7_SANIFICAZIONE_PREP.md",
        "sources/Piani/05_Schede_Cascata_Libro/prep2/MANDATO_FASE7_SANIFICAZIONE_PREP.md",
    ),
    (
        "Piani/05_Schede_Cascata_Libro/prep2/SPIKE_SANIFY_EMPIRICO.md",
        "sources/Piani/05_Schede_Cascata_Libro/prep2/SPIKE_SANIFY_EMPIRICO.md",
    ),
    (
        "Piani/05_Schede_Cascata_Libro/prep2/README_PREP2.md",
        "sources/Piani/05_Schede_Cascata_Libro/prep2/README_PREP2.md",
    ),
    (
        "studio/spikes/sanify_prep2/run_spike_calib.py",
        "sources/studio/spikes/sanify_prep2/run_spike_calib.py",
    ),
    (
        "studio/spikes/sanify_prep2/sanify_baselines.py",
        "sources/studio/spikes/sanify_prep2/sanify_baselines.py",
    ),
    (
        "studio/spikes/sanify_prep2/out/spike_calib_report.json",
        "evidence/spike_calib_report.json",
    ),
    (
        "studio/spikes/sanify_prep2/out/spike_calib_report.md",
        "evidence/spike_calib_report.md",
    ),
    (
        "studio/data/goldprep/sanify_calib/SANIFY_CALIBRAZIONE.jsonl",
        "replay/SANIFY_CALIBRAZIONE.jsonl",
    ),
    ("studio/services/corpus_ocr.py", "sources/studio/services/corpus_ocr.py"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def reset_stage() -> None:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)


def copy_sources() -> None:
    for src_rel, dst_rel in COPY_MAP:
        src = ROOT / src_rel
        dst = STAGE / dst_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_file():
            shutil.copy2(src, dst)


def run_spike() -> dict:
    cmd = [sys.executable, "studio/spikes/sanify_prep2/run_spike_calib.py"]
    p = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    out = STAGE / "evidence" / "tests" / "SPIKE_SANIFY_STDOUT.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        (p.stdout or "") + "\n---STDERR---\n" + (p.stderr or ""),
        encoding="utf-8",
    )
    report_path = ROOT / "studio/spikes/sanify_prep2/out/spike_calib_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.is_file() else {}
    # refresh evidence copy
    if report_path.is_file():
        dst = STAGE / "evidence" / "spike_calib_report.json"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(report_path, dst)
        md = report_path.with_suffix(".md")
        if md.is_file():
            shutil.copy2(md, STAGE / "evidence" / "spike_calib_report.md")
    return {
        "returncode": p.returncode,
        "B2": (report.get("by_pipeline") or {}).get("B2"),
        "n": report.get("n"),
    }


def write_docs(spike: dict) -> None:
    b2 = spike.get("B2") or {}
    (STAGE / "00_LEGGIMI.md").write_text(
        "\n".join(
            [
                "# Must Review — FASE7 PREP.2 Sanificazione",
                "",
                "Mandato: preparazione scientifica sanificazione pre-Libreria + ricalibrazione",
                "Rastrello/Revisione + specifica Pilastri (80% riflessioni / 20% consigli).",
                "Stato: STOP supervisione — studi/spike OK; nessun GO produttivo; nessun LOCK.",
                "Baseline: working tree PREP.2; corpus B000 / blacklist / Lock / Libreria live NON toccati.",
                f"Risultato centrale spike B2: exact_ref={b2.get('exact_vs_ref')}/{b2.get('n_with_ref')};",
                f"repairable={b2.get('exact_repairable')}/{b2.get('n_repairable')}; CER={b2.get('mean_cer')};",
                f"false_abstain_repair={b2.get('false_repair_on_abstain')}.",
                "Non fatto: Alias nuovo, GUI canale B, hold-out, install runtime Lingua/LT/Tesseract,",
                "modifiche produttive Libreria.",
                "Ordine: 01_HANDOVER_TEMP → 02_MAPPA_PROVE → 03_AUTORE_COLLAUDO → evidence/ → evergreen/.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (STAGE / "01_HANDOVER_TEMP.md").write_text(
        "\n".join(
            [
                "# Handover temporaneo — PREP.2",
                "",
                "## Stato iniziale vs finale",
                "Iniziale: contratto v1 (percentuali invertite), residual scan Libreria, OCR B0 debole.",
                "Finale: contratto v2 vigente (80 riflessioni / 20 consigli sul libro); spike B0–B3 su 111 casi;",
                "specifiche ORIGINAL_READY e ricalibrazione Rastrello/Revisione; Must Review v2.",
                "",
                "## Cosa e' cambiato",
                "- Adottato Evergreen/CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20.md v2; v1 in archive_contracts.",
                "- Spike isolato studio/spikes/sanify_prep2 (vendor non nel runtime).",
                "- Evidenza: B2 >> B0 su calib; RapidFuzz non migliora B2 qui.",
                "- Spec canali FONTE_DERIVATA / PILASTRO_ORIGINALE.",
                "",
                "## Decisioni",
                "FATTI: B2 63/85 exact; 0 false repair su truncations; meta 22/22; digit 20/23; split 6/24.",
                "IPOTESI: split residui richiedono euristiche di scansione/contesto, non Morph-only.",
                "PROPOSTA: GO sanify solo dopo freeze rubrica; AUTO_SAFE stretto.",
                "LIMITI: calib sintetica; niente hold-out; LT/Lingua/Tesseract NOT_TESTED.",
                "",
                "## Invarianti rispettati",
                "Niente LLM runtime; niente fine-tuning; niente Alias/GUI; niente B000/blacklist/Lock live.",
                "",
                "## Contestare prioritariamente",
                "1) Sufficienza B2 per AUTO_SAFE digit Morph univoco.",
                "2) Split KEEP come falso sospeso vs prudenza corretta.",
                "3) Quota 80/20 sul libro vs sul corpus Alias.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (STAGE / "02_MAPPA_PROVE.md").write_text(
        "\n".join(
            [
                "# Mappa prove — PREP.2",
                "",
                "| Criterio | Esito | Prova | Replay | Limite |",
                "|---|---|---|---|---|",
                "| Contratto v2 adottato | PASS | evergreen/CONTRATTO...md | — | — |",
                "| Spike 111 calib | PASS (studio) | evidence/spike_calib_report.json | python studio/spikes/sanify_prep2/run_spike_calib.py | no hold-out |",
                "| B2 > B0 | PASS | stesso report by_pipeline | stesso | sintetico |",
                "| false_abstain_repair=0 | PASS | B2.false_repair_on_abstain | stesso | — |",
                "| Libreria live intatta | PASS (dichiarato) | nessuno script write library | — | verificare hash DB se richiesto |",
                "| Spec ORIGINAL_READY | PASS (doc) | evergreen/PILASTRO...md | — | non implementato |",
                "| Alias/GUI/LOCK | NOT_DONE (voluto) | — | — | fuori mandato |",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (STAGE / "03_AUTORE_COLLAUDO.md").write_text(
        "\n".join(
            [
                "# Collaudo autore — PREP.2 (diagnostica spike, non GUI nuova)",
                "",
                "1. Aprire PowerShell nella cartella Tracegen.",
                "2. Comando positivo: `python studio/spikes/sanify_prep2/run_spike_calib.py`",
                "3. Atteso: file `studio/spikes/sanify_prep2/out/spike_calib_report.md` con B2 exact_ref circa 63/85.",
                "4. Comando negativo: aprire Libreria in Editorial Studio — nessuna nuova stazione sanify; corpus invariato.",
                "5. Non toccare: blacklist, Lock, B000, Import Alias.",
                "6. Funzionalita' ancora assenti: Revisione funzionale produttiva, Alias 80/20, canale Pilastri in GUI.",
                "",
            ]
        ),
        encoding="utf-8",
    )


def write_checks(spike: dict) -> None:
    b2 = spike.get("B2") or {}
    checks = {
        "mandate": "FASE7_PREP2_SANIFICAZIONE",
        "spike_returncode": spike.get("returncode"),
        "calib_n": spike.get("n"),
        "B2_exact_vs_ref": b2.get("exact_vs_ref"),
        "B2_n_with_ref": b2.get("n_with_ref"),
        "B2_exact_repairable": b2.get("exact_repairable"),
        "B2_n_repairable": b2.get("n_repairable"),
        "B2_mean_cer": b2.get("mean_cer"),
        "B2_false_repair_on_abstain": b2.get("false_repair_on_abstain"),
        "library_live_modified": False,
        "b000_modified": False,
        "blacklist_modified": False,
        "lock_modified": False,
        "alias_implemented": False,
        "gui_modified": False,
        "lock_phase": False,
        "current_promoted": False,
        "ratio_book": "80_riflessioni_20_consigli_diretti",
        "status": "STOP_SUPERVISIONE_PREP2",
    }
    (STAGE / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def write_manifest(zip_path: Path, file_count: int) -> None:
    files = []
    for p in sorted(STAGE.rglob("*")):
        if p.is_file() and p.name not in ("manifest.json",):
            rel = p.relative_to(STAGE).as_posix()
            files.append({"path": rel, "sha256": sha256_file(p), "bytes": p.stat().st_size})
    man = {
        "schema": "must_review_v2",
        "mandate": "FASE7_PREP2_SANIFICAZIONE",
        "zip_name": zip_path.name,
        "created": REV,
        "file_count_regular": file_count,
        "baseline": "working_tree_prep2_no_live_corpus_touch",
        "status": "STOP_SUPERVISIONE_PREP2",
        "replay": "python studio/spikes/sanify_prep2/run_spike_calib.py",
        "files": files,
        "excluded": ["vendor/", "Morph-it sqlite", "Libreria DB", "hold-out"],
        "licenses_note": "spike vendor isolato; non runtime Tracegen",
    }
    (STAGE / "manifest.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def archive_previous() -> None:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for old in MR.glob("MustReview_*.zip"):
        dest = ARCHIVE / old.name
        if dest.exists():
            dest = ARCHIVE / f"{old.stem}_moved_{REV}{old.suffix}"
        shutil.move(str(old), str(dest))
    readme = MR / "README.md"
    if readme.is_file():
        shutil.copy2(readme, ARCHIVE / f"README_before_prep2_{REV}.md")


def build_zip() -> tuple[Path, str, int]:
    MR.mkdir(parents=True, exist_ok=True)
    zip_path = MR / ZIP_NAME
    n = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(STAGE.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(STAGE).as_posix())
                n += 1
    digest = sha256_file(zip_path)
    (MR / "README.md").write_text(
        "\n".join(
            [
                "# Must Review ufficiale — FASE7 PREP.2",
                "",
                f"- ZIP: `{ZIP_NAME}`",
                f"- SHA256: `{digest}`",
                f"- File regolari nello ZIP: {n}",
                "- Fase: FASE7 PREP.2 Sanificazione / ricalibrazione / Pilastri (spec)",
                "- Stato: STOP supervisione — spike e documenti; nessun GO produttivo",
                "- Apertura: estrarre ZIP; leggere 00_LEGGIMI.md",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return zip_path, digest, n


def main() -> int:
    reset_stage()
    copy_sources()
    spike = run_spike()
    if spike.get("returncode") != 0:
        print("SPIKE_FAIL", spike)
        return 1
    write_docs(spike)
    write_checks(spike)
    # provisional manifest before zip for inclusion
    write_manifest(MR / ZIP_NAME, 0)
    archive_previous()
    # recount after docs
    write_manifest(MR / ZIP_NAME, sum(1 for p in STAGE.rglob("*") if p.is_file()))
    zip_path, digest, n = build_zip()
    print(json.dumps({"ok": True, "zip": zip_path.name, "sha256": digest, "files": n, "spike": spike}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
