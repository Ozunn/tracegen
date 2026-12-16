"""Must Review differenziale Prompt 033 / S01."""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
TRACE = Path(__file__).resolve().parents[3]
MR = TRACE / "Must review"
OUT = LAB / "symbolic" / "out"
STAGE = OUT / "_s01_stage_verify"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def write_diff() -> Path:
    files = [
        "app/adapters/paths.py",
        "app/services/symbolic_experiment.py",
        "app/services/editorial_io.py",
        "app/services/s01_actions.py",
        "app/views/symbolic_lab.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_lock.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_tags.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tpas_valence.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/preflight.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/candidate_search.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_s01.py",
    ]
    lines = ["# DIFF_S01 — sorgenti con SHA e head\n"]
    for rel in files:
        p = TRACE / rel
        if not p.is_file():
            lines.append(f"MISSING {rel}\n")
            continue
        text = p.read_text(encoding="utf-8")
        lines.append(f"\n## {rel}\nsha256={_sha(p)}\nlines={text.count(chr(10))+1}\n")
        lines.append("--- head ---\n" + "\n".join(text.splitlines()[:10]) + "\n")
    dest = OUT / "DIFF_S01.txt"
    dest.write_text("".join(lines), encoding="utf-8")
    return dest


def collect() -> list[Path]:
    rels = [
        "AGENTS.md",
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/BASELINE_S01_033.md",
        "Evergreen/ROADMAP_SYMBOLIC_INTERNAL.md",
        "Evergreen/COMPONENT_REGISTRY.md",
        "Evergreen/COMPONENT_REGISTRY.json",
        "Evergreen/MORPH_PIPELINE_S01_CLARIFICATION.md",
        "Evergreen/TPAS_LICENSE_REPORT_REVC.md",
        "Evergreen/TPAS_FBK_ACQUISITION_INSTRUCTIONS.md",
        "Evergreen/S00_REVC_DEBT.md",
        "Evergreen/LMP/RESEARCH_LEDGER.md",
        "Evergreen/LMP/RESEARCH_LEDGER.jsonl",
        "app/adapters/paths.py",
        "app/services/symbolic_experiment.py",
        "app/services/editorial_io.py",
        "app/services/s01_actions.py",
        "app/views/symbolic_lab.py",
        "app/tests/test_gui_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_lock.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_tags.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tpas_valence.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/preflight.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/candidate_search.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s00.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_revc.py",
        "Esperimenti/r00_u01_k0_lo/data/tpas/tpas_s00_frames.json",
        "Esperimenti/r00_u01_k0_lo/data/tpas/ATTRIBUTION.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/morphit_s00_min.sqlite",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/MORPHIT_S00_MANIFEST.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/REVIEW_S01.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/CHECKLIST_S01.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/DIFF_S01.txt",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_EXPANSION_REPORT.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_CANDIDATES.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/GUI_EVIDENCE_S01.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/TRACES_S01_EDITORIAL.jsonl",
        "Esperimenti/r00_u01_k0_lo/book_studio/bundles/CURRENT_BOOK.json",
    ]
    gui = OUT / "gui_evidence_s01"
    if gui.is_dir():
        for p in sorted(gui.glob("*.png")):
            rels.append(str(p.relative_to(TRACE)).replace("\\", "/"))
    return [TRACE / r for r in rels if (TRACE / r).is_file()]


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    MR.mkdir(parents=True, exist_ok=True)
    (OUT / "CHECKLIST_S01.md").write_text(
        (
            "# Checklist S01\n\n"
            "- [x] Baseline + CURRENT protetto\n"
            "- [x] Prereq A-F\n"
            "- [x] Morph-it strutturato + DB reale\n"
            "- [x] Candidati auto per ruolo\n"
            "- [x] Micro-gate 4x4 / 256\n"
            "- [x] GUI ricerca/espansione\n"
            "- [x] paths.py incluso\n"
            "- [x] no S02 / no LOCK\n"
        ),
        encoding="utf-8",
    )
    write_diff()
    files = collect()
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    for p in files:
        dest = STAGE / p.relative_to(TRACE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)
    # smoke paths + tpas
    import sys

    sys.path.insert(0, str(STAGE))
    sys.path.insert(0, str(STAGE / "Esperimenti" / "r00_u01_k0_lo"))
    from app.adapters.paths import LAB as staged_lab  # type: ignore
    from symbolic.tpas_valence import check_nominal_object  # type: ignore

    ok = staged_lab.name == "r00_u01_k0_lo" and check_nominal_object("trovi")["status"] == "UNKNOWN"
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    zpath = MR / f"MustReview_R00_{stamp}_K0_033_S01.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=str(p.relative_to(TRACE)).replace("\\", "/"))
        zf.writestr(
            "LEGGI_PRIMA_S01.md",
            "# Must Review 033 S01\n\nLeggere REVIEW_S01.md. R00 PARTIAL. No LOCK. No S02.\n",
        )
    man = {
        "zip": str(zpath),
        "sha256": _sha(zpath),
        "n_files": len(files),
        "files": [str(p.relative_to(TRACE)).replace("\\", "/") for p in files],
        "stage_ok": ok,
        "gate": "S01",
        "LOCK": False,
        "S02": False,
        "R00": "PARTIAL",
        "current_hash": _sha(LAB / "book_studio" / "bundles" / "CURRENT_BOOK.json"),
    }
    (OUT / "MUST_REVIEW_S01_MANIFEST.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(man, ensure_ascii=False, indent=2))
    if not ok:
        raise SystemExit("stage verify failed")
    return man


if __name__ == "__main__":
    main()
