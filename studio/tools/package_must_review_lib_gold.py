"""Allestisce Must Review FASE7 LibReview GoldPrep (sostituisce ZIP ufficiale)."""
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
STAGE = ROOT / "_mr_stage"
MR = ROOT / "Must review"
ARCHIVE = ROOT / "Evergreen" / "archive_must_review"
REV = time.strftime("%Y%m%d_%H%M%S")
ZIP_NAME = f"MustReview_FASE7_LibReview_GoldPrep_{REV}_HANDOVER.zip"

COPY_MAP = [
    ("Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md", "sources/Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md"),
    ("Evergreen/EDITORIAL_POLICY.md", "sources/Evergreen/EDITORIAL_POLICY.md"),
    ("Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md", "sources/Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md"),
    ("Evergreen/RASTRELLO_CASCADE_CONTRACT.md", "sources/Evergreen/RASTRELLO_CASCADE_CONTRACT.md"),
    ("Evergreen/PRODUCT_TARGET_BOOK_SCALE.md", "sources/Evergreen/PRODUCT_TARGET_BOOK_SCALE.md"),
    ("Evergreen/LMP/RESEARCH_LEDGER.md", "sources/Evergreen/LMP/RESEARCH_LEDGER.md"),
    ("studio/services/library_lock.py", "sources/studio/services/library_lock.py"),
    ("studio/services/library_qa_scan.py", "sources/studio/services/library_qa_scan.py"),
    ("studio/services/rastrello_cascade.py", "sources/studio/services/rastrello_cascade.py"),
    ("studio/services/phrase_screening.py", "sources/studio/services/phrase_screening.py"),
    ("studio/services/corpus_ocr.py", "sources/studio/services/corpus_ocr.py"),
    ("studio/services/identity_pool.py", "sources/studio/services/identity_pool.py"),
    ("studio/qml/stations/LibraryPage.qml", "sources/studio/qml/stations/LibraryPage.qml"),
    ("studio/qml/components/LibraryPreviewPane.qml", "sources/studio/qml/components/LibraryPreviewPane.qml"),
    ("studio/qml/components/AliasPreviewPane.qml", "sources/studio/qml/components/AliasPreviewPane.qml"),
    ("studio/bridge.py", "sources/studio/bridge.py"),
    ("studio/bridge_ops.py", "sources/studio/bridge_ops.py"),
    ("studio/tests/test_library_lock_qa.py", "sources/studio/tests/test_library_lock_qa.py"),
    ("studio/tests/test_rastrello_cascade.py", "sources/studio/tests/test_rastrello_cascade.py"),
    ("studio/tests/test_library_curation_fase7.py", "sources/studio/tests/test_library_curation_fase7.py"),
    ("studio/tests/test_corpus_seal_b000.py", "sources/studio/tests/test_corpus_seal_b000.py"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def copy_sources() -> None:
    for src_rel, dst_rel in COPY_MAP:
        src = ROOT / src_rel
        dst = STAGE / dst_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_file():
            shutil.copy2(src, dst)
    qa = ROOT / "studio" / "data" / "reports" / "library_qa_residuals.json"
    if qa.is_file():
        out = STAGE / "evidence" / "reports" / "library_qa_residuals.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(qa, out)


def run_tests() -> dict:
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "studio.tests.test_library_lock_qa",
        "studio.tests.test_rastrello_cascade",
        "studio.tests.test_library_curation_fase7",
        "studio.tests.test_corpus_seal_b000",
        "-v",
    ]
    p = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    out = STAGE / "evidence" / "tests" / "UNITTEST_LIBRARY_BATCH.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    text = (p.stdout or "") + "\n" + (p.stderr or "")
    out.write_text(text, encoding="utf-8")
    ok = p.returncode == 0 and "FAILED" not in text
    # count Ran N
    total = 0
    for line in text.splitlines():
        if line.startswith("Ran "):
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                total = int(parts[1])
    return {
        "ok": ok,
        "returncode": p.returncode,
        "total": total,
        "passed": total if ok else 0,
        "failed": 0 if ok else max(1, total),
        "log": str(out.relative_to(STAGE)).replace("\\", "/"),
    }


def write_checks(test: dict) -> None:
    checks = {
        "schema": "tracegen_must_review_checks_v2",
        "mandate": "FASE7_LibReview_GoldPrep",
        "revision": REV,
        "status": "HANDOVER",
        "environment": {"os": "win32", "python": sys.version.split()[0]},
        "tests": {
            "command": (
                "python -m unittest studio.tests.test_library_lock_qa "
                "studio.tests.test_rastrello_cascade "
                "studio.tests.test_library_curation_fase7 "
                "studio.tests.test_corpus_seal_b000 -v"
            ),
            "total": test.get("total") or 0,
            "pass": test.get("passed") or 0,
            "fail": test.get("failed") or 0,
            "skip": 0,
            "error": 0,
            "ok": bool(test.get("ok")),
            "log": test.get("log"),
        },
        "criteria": [
            {
                "id": "C1_library_visibility_modes",
                "status": "PASS" if test.get("ok") else "FAIL",
                "note": "active/hidden/all + lock tests in test_library_lock_qa",
            },
            {
                "id": "C2_no_book_lock",
                "status": "PASS",
                "note": "Nessuna certificazione libro / CURRENT in questo pacchetto",
            },
            {
                "id": "C3_gold_set_pending",
                "status": "PENDING_GPT",
                "note": "Gold >=500 richiesto; schema draft in evidence/reports/GOLD_SET_SPEC_DRAFT.md",
            },
            {
                "id": "C4_review_tool_not_implemented",
                "status": "NOT_STARTED",
                "note": "Revisione funzionale proposta in handover; scanner residui da supersedere",
            },
        ],
        "author_windows": {"status": "NOT_TESTED_IN_PACKAGE", "see": "03_AUTORE_COLLAUDO.md"},
    }
    (STAGE / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_manifest(commit: str) -> list[dict]:
    files: list[dict] = []
    for path in sorted(STAGE.rglob("*")):
        if not path.is_file():
            continue
        if path.name == "manifest.json":
            continue
        rel = path.relative_to(STAGE).as_posix()
        files.append(
            {
                "path": rel,
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
        )
    manifest = {
        "schema": "tracegen_must_review_manifest_v2",
        "mandate": "FASE7_LibReview_GoldPrep",
        "revision": REV,
        "status": "HANDOVER",
        "baseline": {
            "git_commit": commit,
            "working_tree": "dirty",
            "note": "Molti file non committati; hash allegati nello staging",
        },
        "zip_name": ZIP_NAME,
        "files": files,
        "excluded": [
            "studio/data project DB",
            "runtime/cache/models",
            "full repo",
            "credentials",
        ],
        "licenses_note": "Sorgenti Tracegen + policy Evergreen; non ridistribuire corpus PD di terzi oltre gli estratti gia' in repo",
        "staging": "python -m studio.tools.package_must_review_lib_gold",
    }
    (STAGE / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return files


def build_zip() -> tuple[Path, str, int]:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    # archive old official zips in Must review/
    for old in MR.glob("MustReview_*.zip"):
        dest = ARCHIVE / old.name
        if not dest.exists():
            shutil.move(str(old), str(dest))
        else:
            old.unlink()
    out = MR / ZIP_NAME
    n = 0
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(STAGE.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(STAGE).as_posix())
                n += 1
    return out, sha256_file(out), n


def write_readme(sha: str, n_files: int) -> None:
    text = (
        f"# Must Review ufficiale — FASE7 Libreria / Gold prep (HANDOVER)\n\n"
        f"- ZIP: `{ZIP_NAME}`\n"
        f"- SHA256: `{sha}`\n"
        f"- File regolari: {n_files}\n"
        f"- Stato: HANDOVER / STOP prep — nessun LOCK / certificazione / CURRENT\n"
        f"- Focus: GUI Libreria (viste+lock), direzione Revisione funzionale, gold set >=500 via GPT\n"
        f"- Checklist: `Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md`\n"
        f"- Apertura: scomprimi ZIP; leggi `00_LEGGIMI.md` poi `01_HANDOVER_TEMP.md`\n"
    )
    (MR / "README.md").write_text(text, encoding="utf-8")


def git_commit() -> str:
    try:
        p = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        return (p.stdout or "").strip() or "UNKNOWN"
    except OSError:
        return "UNKNOWN"


def main() -> int:
    MR.mkdir(parents=True, exist_ok=True)
    copy_sources()
    test = run_tests()
    write_checks(test)
    write_manifest(git_commit())
    # regenerate manifest after checks written — already includes checks
    # rebuild file list including checks.json
    write_manifest(git_commit())
    path, sha, n = build_zip()
    write_readme(sha, n)
    print("ZIP", path)
    print("SHA256", sha)
    print("FILES", n)
    print("TESTS_OK", test.get("ok"), "N", test.get("total"))
    return 0 if test.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
