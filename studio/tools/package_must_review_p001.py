"""Un solo ZIP Must Review P001. Non lascia altri file in Must review."""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MR = ROOT / "Must review"
ARCHIVE = ROOT / "Esperimenti" / "p001_corpus_chiuso" / "archivio_must_review"
P001 = ROOT / "Esperimenti" / "p001_corpus_chiuso"

SOURCES = [
    "studio/services/closed_corpus_parse.py",
    "studio/services/closed_corpus_oracle.py",
    "studio/services/pack_console.py",
    "studio/services/pack_pages.py",
    "studio/services/source_catalog.py",
    "studio/qml/components/ClosedCorpusPanel.qml",
    "studio/tests/test_pack_console.py",
    "studio/bridge_fase7.py",
    "studio/qml/stations/BookPage.qml",
    "studio/qml/components/BookLeaf.qml",
    "studio/services/pdf_export.py",
    "studio/services/closure_models.py",
    "studio/services/closure_report.py",
    "studio/services/closure_pipeline.py",
    "studio/services/closure_scale.py",
    "studio/tests/test_closure_scale.py",
    "studio/qml/components/ClosureLabPanel.qml",
    "studio/tests/test_closure_p001.py",
]


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def _checks() -> dict:
    return {
        "mandate": "P001_CORPUS_CHIUSO",
        "certified": False,
        "current_touched": False,
        "tests": {
            "command": "python -m unittest studio.tests.test_closure_p001 studio.tests.test_pack_console",
            "result": "6 OK",
        },
        "criteria": [
            {"id": "import_1000", "status": "PASS", "n": 1000, "roles": "800/200"},
            {"id": "blocks_closed_alone", "status": "PASS", "closed": 40, "open": 0},
            {"id": "fusion_closed", "status": "FAIL", "note": "intrusi nelle tre firme"},
            {"id": "best_without_intruders", "status": "PASS", "sentences": 25},
            {"id": "door_upos_alter", "status": "PASS"},
            {"id": "target_100x300", "status": "NOT_DEMONSTRATED", "max_forms": 90},
            {"id": "canonical_library", "status": "PASS", "added": 1000, "previous": 951, "hidden_blacklist": 516},
            {"id": "pages_filled", "status": "PASS", "pages": 12, "widest": 54, "target_300": False},
            {"id": "font_for_300", "status": "PASS", "note": "corpo calcolato per 300 forme; 54 parole dentro il foglio"},
            {"id": "zoom_printed", "status": "PASS", "min": 0.5, "max": 4.0, "note": "stesse coordinate a 100, 300 e 400 percento; scala visiva 1 e 3"},
            {"id": "rectangle_exact_maximum", "status": "PASS", "value": 25, "note": "limite inferiore di un blocco vero uguale al tetto della colorazione; JSON identico alla prova GPT"},
            {"id": "model_c_experiment", "status": "PASS", "reachable": 1000, "intruders": 0, "missing": 0, "roles": "800/200", "definitive": False},
            {"id": "four_symbols_without_rectangle", "status": "PASS", "sentences": 800, "rectangle_kept": 200},
            {"id": "importer_preflight", "status": "PASS", "note": "testo e parole devono coincidere; niente author_owned automatico; conflitto id non sovrascrive"},
            {"id": "hidden_report", "status": "PASS", "n": 516, "library_unchanged": True},
            {"id": "diagnostic_300", "status": "PASS", "distinct": 300, "closed_page": False, "max_forms_in_one_group": 13},
            {"id": "chain", "status": "PASS", "tokens": 4000, "doors": ["morphology.upos"], "combinations_removed": 0},
            {"id": "author_choice", "status": "STOP", "note": "A, B, C e il tipo di recinto non sono stati scelti"},
            {"id": "scale_100x300", "status": "PASS", "pages": 100, "forms": 300, "distinct_total": 30000, "repeated": 0, "symbols": 4, "line_roles": "80/20", "definitive": False},
            {"id": "gui", "status": "PASS", "limit": "pannello Pack scuro, libro 12 pagine, zoom stampato, non certificato"},
            {"id": "original_report_json", "status": "ABSENT"},
        ],
    }


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"MustReview_P001_CORPUS_{stamp}_HANDOVER.zip"
    stage = P001 / "_mr_build"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    for doc in (P001 / "mr").glob("*.md"):
        shutil.copy2(doc, stage / doc.name)
    (stage / "checks.json").write_text(
        json.dumps(_checks(), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    ev = stage / "evidence"
    ev.mkdir()
    for png in (
        list((P001 / "evidence").glob("p001_*.png"))
        + list((P001 / "evidence").glob("pack_*.png"))
        + list((P001 / "evidence").glob("libro_*.png"))
        + list((P001 / "evidence").glob("chiusura_*.png"))
    ):
        shutil.copy2(png, ev / png.name)
    shutil.copy2(P001 / "REPORT.json", stage / "evidence" / "REPORT.json")
    hidden = P001 / "closure" / "frasi_nascoste.json"
    if hidden.is_file():
        shutil.copy2(hidden, stage / "evidence" / "frasi_nascoste.json")
    audit = P001 / "audit_gpt" / "README.md"
    if audit.is_file():
        shutil.copy2(audit, stage / "evidence" / "AUDIT_GPT_README.md")
    dialogue = P001 / "closure" / "DIALOGO_SUPERVISORE_CHIUSURA.md"
    if dialogue.is_file():
        shutil.copy2(dialogue, stage / "evidence" / "DIALOGO_SUPERVISORE_CHIUSURA.md")
    replay = stage / "replay"
    replay.mkdir()
    shutil.copy2(ROOT / "studio" / "tools" / "replay_must_review_p001.py", replay / "replay_must_review_p001.py")
    src = stage / "sources"
    for rel in SOURCES:
        target = src / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, target)
    inp = src / "Esperimenti" / "p001_corpus_chiuso" / "input"
    inp.mkdir(parents=True)
    for item in (P001 / "input").iterdir():
        if item.is_file():
            shutil.copy2(item, inp / item.name)
    files = [p for p in stage.rglob("*") if p.is_file()]
    manifest = {
        "schema": "must_review_v2",
        "mandate": "P001_CORPUS_CHIUSO",
        "certified": False,
        "files": [
            {"path": str(p.relative_to(stage)).replace("\\", "/"), "sha256": _sha(p), "bytes": p.stat().st_size}
            for p in sorted(files)
        ],
        "excluded": ["morphit_048.sqlite", "sandbox/project.json", "CURRENT_BOOK.json"],
        "replay": "python studio/tools/replay_must_review_p001.py",
    }
    (stage / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    MR.mkdir(exist_ok=True)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    for old in MR.glob("*.zip"):
        shutil.move(str(old), str(ARCHIVE / old.name))
    out = MR / name
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(p for p in stage.rglob("*") if p.is_file()):
            zf.write(path, path.relative_to(stage).as_posix())
    digest = _sha(out)
    count = sum(1 for _ in zipfile.ZipFile(out).infolist() if not _.is_dir())
    readme = (
        "# Must Review ufficiale — P001 corpus chiuso\n\n"
        f"- ZIP: `{name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- File nello ZIP: {count}\n"
        "- Stato: esperimento di chiusura. Massimo dimostrato 25. Modello C chiude 1000 frasi ma non e' la regola del libro. Non certificato. Nessun CURRENT. STOP per la scelta dell'autore.\n"
        "- Le lacune professionali sono in 04_LACUNE_PROFESSIONALI.md dentro lo ZIP.\n"
        "- La libreria viva non e' in questo pacchetto.\n"
    )
    (MR / "README.md").write_text(readme, encoding="utf-8")
    shutil.rmtree(stage)
    leftover = [p.name for p in MR.iterdir()]
    print(name)
    print(digest)
    print("files", count)
    print("must_review", leftover)
    if set(leftover) != {name, "README.md"}:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
