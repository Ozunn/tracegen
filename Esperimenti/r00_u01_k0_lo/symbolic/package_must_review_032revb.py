"""Must Review differenziale Prompt 032 REV.B (senza dati pesanti)."""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]  # r00_u01_k0_lo
TRACE = Path(__file__).resolve().parents[3]  # Tracegen
MR = TRACE / "Must review"
OUT = LAB / "symbolic" / "out"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def collect() -> list[Path]:
    rels = [
        "AGENTS.md",
        "Evergreen/CONTRATTO_PRODOTTO.md",
        "Evergreen/MORPH_PIPELINE_S00_CLARIFICATION.md",
        "Evergreen/SYMBOLIC_PATH_CONTRACT.md",
        "Evergreen/COMPONENT_REGISTRY.md",
        "Evergreen/COMPONENT_REGISTRY.json",
        "Evergreen/LMP/RESEARCH_LEDGER.md",
        "Evergreen/archive_contracts/CONTRATTO_PRODOTTO_pre_032_revb.md",
        "app/views/symbolic_lab.py",
        "app/services/symbolic_experiment.py",
        "app/widgets/book_spread.py",
        "app/tests/test_gui_s00_revb.py",
        "app/tests/test_paper_symbol_contrast.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/preflight.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/negative_fixtures.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/integral_accept.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/physical_paths.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/make_pdf.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/pdf_draw.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/pdf_verify.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_fixture.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_lock.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/build_book.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/run_s00.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s00.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_revb.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/RUN_S00_SUMMARY.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/NEGATIVES_S00.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/PHYSICAL_PATHS_1296.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/PDF_VERIFY_S00.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/GUI_EVIDENCE_REVB.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/MICRO_ORACOLO_S00_A6.pdf",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/REVIEW_REVB.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/CHECKLIST_REVB.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/DIFF_REVB.txt",
        "Esperimenti/r00_u01_k0_lo/book_studio/bundles/CURRENT_BOOK.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/MORPHIT_S00_MANIFEST.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/ATTRIBUTION.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/morphit_s00_min.sqlite",
    ]
    # include a few render pages if present
    rend = LAB / "symbolic" / "out" / "pdf_render_pages"
    if rend.is_dir():
        for p in sorted(rend.glob("page_*.png"))[:4]:
            rels.append(str(p.relative_to(TRACE)).replace("\\", "/"))
    gui = LAB / "symbolic" / "out" / "gui_evidence_revb"
    if gui.is_dir():
        for p in sorted(gui.glob("*.png")):
            rels.append(str(p.relative_to(TRACE)).replace("\\", "/"))
    out = []
    for r in rels:
        p = TRACE / r
        if p.is_file():
            out.append(p)
    return out


def main() -> Path:
    MR.mkdir(parents=True, exist_ok=True)
    # Policy AGENTS: in Must review resta SOLO lo ZIP corrente (+ README).
    for old in MR.iterdir():
        if old.is_file():
            old.unlink()
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    zpath = MR / f"MustReview_R00_{stamp}_S00_REVB.zip"
    files = collect()
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=str(p.relative_to(TRACE)).replace("\\", "/"))
    digest = _sha(zpath)
    man = {
        "zip": str(zpath),
        "sha256": digest,
        "n_files": len(files),
        "files": [str(p.relative_to(TRACE)).replace("\\", "/") for p in files],
        "R00": "PARTIAL",
        "CERTIFIED": False,
        "LOCK": False,
        "S01": False,
    }
    (OUT / "MUST_REVIEW_REVB_MANIFEST.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (MR / "README.md").write_text(
        (
            "# Must review corrente\n\n"
            f"- File: `{zpath.name}`\n"
            f"- SHA256: `{digest}`\n"
            f"- Files: {len(files)}\n"
            "- Prompt: 032 REV.B S00 consolidamento\n"
            "- LOCK: no\n"
            "- S01: no\n"
            "- R00: PARTIAL\n"
            "- Libro certificato: no\n"
            "- Scala 100x60: non dimostrata\n"
            "\nPolicy: in questa cartella solo lo ZIP corrente e questo README.\n"
        ),
        encoding="utf-8",
    )
    print(json.dumps(man, ensure_ascii=False, indent=2))
    return zpath


if __name__ == "__main__":
    main()
