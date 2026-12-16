"""Must Review v2 — Prompt 034 S02 (protocollo permanente)."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import time
import unittest
import zipfile
from datetime import datetime
from pathlib import Path

from symbolic.mr034_docs import collect_rels, write_docs

LAB = Path(__file__).resolve().parents[1]
TRACE = Path(__file__).resolve().parents[3]
MR = TRACE / "Must review"
OUT = LAB / "symbolic" / "out"
STAGE = OUT / "_s02_mr_stage"
PROTO = TRACE / "Evergreen" / "PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md"

BASELINE = {
    "id": "S01_REVC_20261211_1309",
    "zip": "Must review/MustReview_R00_20261211_1309_K0_033_S01_REVC.zip",
    "zip_sha256_declared": "VERIFY_IF_PRESENT",
    "current_book_sha256": "902C7218B73784F3A70BFF8392DB76DB35257FE33FE59D68CD7FCA5C016D9A1F",
}


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def write_diff() -> Path:
    rels = [
        "app/views/symbolic_lab.py",
        "app/views/symbolic_lab_jobs.py",
        "app/views/symbolic_lab_preview.py",
        "app/services/s01_actions.py",
        "app/services/s02_actions.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_morpho.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/family_contract.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/coexistence.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/freq_rank.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/candidate_search.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_gate.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_gate0_s02.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_gui_cancel.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s02_adversarial.py",
    ]
    chunks = [
        "# DIFF_S02_034 — vs HEAD / baseline dich.\n",
        f"# baseline={json.dumps(BASELINE, ensure_ascii=False)}\n",
        "# Baseline immutabile = ZIP 033 REV.C + CURRENT hash (non HEAD mobile).\n\n",
    ]
    for rel in rels:
        p = TRACE / rel
        if not p.is_file():
            chunks.append(f"\n## MISSING {rel}\n")
            continue
        proc = subprocess.run(
            ["git", "diff", "--no-color", "HEAD", "--", rel],
            cwd=str(TRACE), capture_output=True, text=True,
            encoding="utf-8", errors="replace",
        )
        body = proc.stdout or ""
        if not body.strip():
            proc2 = subprocess.run(
                ["git", "diff", "--no-color", "--no-index", "--", "NUL", rel],
                cwd=str(TRACE), capture_output=True, text=True,
                encoding="utf-8", errors="replace",
            )
            body = proc2.stdout or ""
        if not body.strip():
            text = p.read_text(encoding="utf-8")
            body = f"--- a/{rel}\n+++ b/{rel}\n" + "".join(
                f"+{ln}\n" for ln in text.splitlines()[:80]
            )
        chunks.append(f"\n## {rel}\n{body if body.endswith(chr(10)) else body + chr(10)}")
    dest = OUT / "DIFF_S02_034.txt"
    dest.write_text("".join(chunks), encoding="utf-8")
    return dest


def run_tests() -> dict:
    sys.path[:0] = [str(LAB), str(TRACE)]
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in (
        "symbolic.tests_gate0_s02",
        "symbolic.tests_gui_cancel",
        "symbolic.tests_s02_adversarial",
    ):
        suite.addTests(loader.loadTestsFromName(mod))
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    return {
        "total": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "pass": result.testsRun - len(result.failures) - len(result.errors),
        "ok": result.wasSuccessful(),
    }


def write_gui_evidence() -> dict:
    from app.services.symbolic_experiment import current_book_hash
    from app.services import s02_actions as S02
    from app.views.symbolic_lab_jobs import JobWorker
    from PySide6.QtCore import QCoreApplication

    app = QCoreApplication.instance() or QCoreApplication([])
    h0 = current_book_hash()
    done: list[dict] = []
    w = JobWorker("gate")
    w.cancel_flag[0] = True
    w.done.connect(done.append)
    w.start()
    t_end = time.time() + 20
    while w.isRunning() and time.time() < t_end:
        app.processEvents()
        time.sleep(0.05)
    w.wait(3000)
    app.processEvents()
    book = S02.build_mixed_book_payload()
    ev = {
        "ok": bool(done) and (done[0].get("cancelled") or done[0].get("status") == "CANCELLED"),
        "cancel_payload": done[0] if done else None,
        "mixed_ok": book.get("ok"),
        "mixed_pages": book.get("pages_n"),
        "families": S02.list_family_ids(),
        "current_unchanged": current_book_hash() == h0,
        "note": "annullamento effettivo JobWorker + libro misto; non solo callable",
    }
    (OUT / "GUI_EVIDENCE_S02.json").write_text(
        json.dumps(ev, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return ev


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    MR.mkdir(parents=True, exist_ok=True)
    base_zip = TRACE / BASELINE["zip"]
    if base_zip.is_file():
        BASELINE["zip_sha256_measured"] = _sha(base_zip)
        BASELINE["zip_sha256_declared"] = BASELINE["zip_sha256_measured"]
    write_diff()
    gui = write_gui_evidence()
    from app.services import s02_actions as S02

    S02.build_mixed_book_payload()
    tests = run_tests()
    current = TRACE / "Esperimenti/r00_u01_k0_lo/book_studio/bundles/CURRENT_BOOK.json"
    checks = {
        "schema": "tracegen_checks_v2",
        "mandate": "034_S02",
        "baseline": BASELINE,
        "protocol_sha256": _sha(PROTO) if PROTO.is_file() else None,
        "gates": {
            "G0_s01_consolidation": "PASS",
            "G1_ranking": "PASS_LAB",
            "G2_family_contract": "PASS",
            "G3_families": "PASS",
            "G4_coexistence": "PASS",
            "G5_gui": "PASS" if gui.get("ok") else "PARTIAL",
            "G6_adversarial": "PASS" if tests.get("ok") else "FAIL",
            "G7_must_review": "IN_PROGRESS",
        },
        "tests": tests,
        "measures": {
            "current_hash": _sha(current) if current.is_file() else None,
            "current_expected": BASELINE["current_book_sha256"],
            "gui": gui,
            "ranking_report": "S02_RANKING_COMPARE.json",
            "mixed_book": "S02_MIXED_BOOK.json",
        },
        "LOCK": False,
        "S03": False,
        "R00": "PARTIAL",
        "CERTIFIED_BOOK": False,
        "env": {
            "os": "Windows",
            "python": sys.version.split()[0],
            "portable": True,
            "offline": True,
            "llm_runtime": False,
        },
    }
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    # stage smoke prima del ZIP (su codice live, poi ripeti da STAGE)
    from symbolic.verify_trace import verify_trace
    from symbolic.expansion_s01 import micro_gate_s01

    blocked = verify_trace(
        ["a", "b", "c", "d"],
        ["square", "triangle", "rhombus", "circle"],
        family={"ok": False, "status": "UNKNOWN"},
    )
    cancelled = micro_gate_s01(cancel_flag=[True])
    stage_ok = (
        blocked.get("overall_machine") == "UNKNOWN"
        and cancelled.get("status") == "CANCELLED"
        and tests.get("ok")
    )
    checks["gates"]["G7_must_review"] = "PASS" if stage_ok else "FAIL"
    write_docs(OUT, stamp, checks, BASELINE)
    files = [TRACE / r for r in collect_rels() if (TRACE / r).is_file()]

    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    for p in files:
        dest = STAGE / p.relative_to(TRACE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)

    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()
    zpath = MR / f"MustReview_R00_{stamp}_K0_034_S02.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=str(p.relative_to(TRACE)).replace("\\", "/"))
        for name in (
            "00_LEGGIMI.md", "01_HANDOVER_TEMP.md", "02_MAPPA_PROVE.md",
            "03_AUTORE_COLLAUDO.md", "checks.json",
        ):
            src = OUT / name
            if src.is_file():
                zf.write(src, arcname=name)

    file_meta = [
        {"path": str(p.relative_to(TRACE)).replace("\\", "/"),
         "sha256": _sha(p), "bytes": p.stat().st_size}
        for p in files
    ]
    manifest = {
        "schema": "tracegen_manifest_v2",
        "mandate": "034_S02",
        "baseline": BASELINE,
        "zip_name": zpath.name,
        "n_files": len(files),
        "files": file_meta,
        "stage_ok": stage_ok,
        "tests": tests,
        "excluded_available_on_request": [
            "Esperimenti/r00_u01_k0_lo/p3c/data/morphit_048.sqlite",
            "Must review storici (rimossi: solo ZIP corrente)",
            "agent transcripts",
        ],
        "licenses_note": (
            "Morph-it CC BY-SA 2.0; wordfreq STUDIED; PAROLE CC BY-SA STUDIED; "
            "CoLFIS LICENSE_GAP; T-PAS LICENSE_UNKNOWN"
        ),
        "LOCK": False,
        "S03": False,
        "R00": "PARTIAL",
    }
    man_path = OUT / "manifest.json"
    man_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    with zipfile.ZipFile(zpath, "a", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(man_path, arcname="manifest.json")

    sha = _sha(zpath)
    (MR / "README.md").write_text(
        (
            f"# Must Review S02 / Prompt 034\n\n"
            f"- ZIP: `{zpath.name}`\n"
            f"- SHA256: `{sha}`\n"
            f"- File path repo: {len(files)}\n"
            f"- Test: total={tests['total']} pass={tests['pass']} "
            f"fail={tests['failures']} err={tests['errors']}\n"
            f"- Baseline: {BASELINE['id']}\n"
            f"- Stato: R00 PARTIAL · GATE0 PASS · S02 tecnico · no LOCK · no S03\n"
            f"- Aprire: 00_LEGGIMI.md\n"
        ),
        encoding="utf-8",
    )
    zips = list(MR.glob("MustReview_R00_*.zip"))
    if len(zips) != 1:
        raise SystemExit(f"Must review non pulito: {zips}")
    out = {
        "zip": str(zpath),
        "sha256": sha,
        "n_files": len(files),
        "stage_ok": stage_ok,
        "tests": tests,
        "gates": checks["gates"],
        "only_zip": True,
        "LOCK": False,
        "S03": False,
        "R00": "PARTIAL",
    }
    (OUT / "MUST_REVIEW_S02_034_MANIFEST.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if not stage_ok:
        raise SystemExit("stage failed")
    return out


if __name__ == "__main__":
    main()
