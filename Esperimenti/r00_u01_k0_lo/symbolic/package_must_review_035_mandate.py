"""Must Review v2 — Mandato 035 Pipeline GUI (solo revisione GPT, no implementazione)."""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime
from pathlib import Path

TRACE = Path(__file__).resolve().parents[3]
MR = TRACE / "Must review"
OUT = Path(__file__).resolve().parent / "out"
PROTO = TRACE / "Evergreen" / "PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md"

BASELINE = {
    "id": "S02_034_20261211_1331",
    "zip": "Must review/MustReview_R00_20261211_1331_K0_034_S02.zip",
    "note": "motore S02 consegnato; questo ZIP e' mandato UX non codice",
    "current_book_sha256": "902C7218B73784F3A70BFF8392DB76DB35257FE33FE59D68CD7FCA5C016D9A1F",
}


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    MR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    checks = {
        "schema": "tracegen_checks_v2",
        "mandate": "035_PIPELINE_GUI_DRAFT",
        "status": "DRAFT_FOR_GPT_REVIEW",
        "implementation": False,
        "baseline": BASELINE,
        "protocol_sha256": _sha(PROTO) if PROTO.is_file() else None,
        "gates": {
            "mandate_written": "PASS",
            "design_research": "PASS",
            "ui_implementation": "NOT_STARTED",
            "piani_copy": "WAITING_GPT_GO",
        },
        "questions_for_gpt": [
            "split_mandate_phases",
            "slider_categories_pos_vs_editorial",
            "alias_without_llm",
            "current_promotion_policy",
            "qt_animation_stack",
            "supersede_desktop_research_studio_spec",
        ],
        "LOCK": False,
        "S03": False,
        "R00": "PARTIAL",
        "CERTIFIED_BOOK": False,
    }
    (OUT / "checks.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")

    rels = [
        "AGENTS.md",
        "Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md",
        "Evergreen/MANDATO_035_PIPELINE_GUI.md",
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/SINGLE_ACTIVE_BOOK.md",
        "Evergreen/SYMBOLIC_PATH_CONTRACT.md",
        "Evergreen/S02_CHECKPOINT.md",
        "Evergreen/LMP/RESEARCH_LEDGER.md",
        "Evergreen/LMP/RESEARCH_LEDGER.jsonl",
        "Piani/00_INDICE.md",
        "Piani/03_Tecnica/15_GUI_portable.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/00_LEGGIMI.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/01_HANDOVER_TEMP.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/02_MAPPA_PROVE.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/03_AUTORE_COLLAUDO.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/checks.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/MANDATO_035_DESIGN_NOTES.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/package_must_review_035_mandate.py",
    ]
    files = [TRACE / r for r in rels if (TRACE / r).is_file()]

    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()
    zpath = MR / f"MustReview_R00_{stamp}_K0_035_MANDATO_GUI.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=str(p.relative_to(TRACE)).replace("\\", "/"))
        for name in (
            "00_LEGGIMI.md",
            "01_HANDOVER_TEMP.md",
            "02_MAPPA_PROVE.md",
            "03_AUTORE_COLLAUDO.md",
            "checks.json",
        ):
            src = OUT / name
            if src.is_file():
                zf.write(src, arcname=name)

    manifest = {
        "schema": "tracegen_manifest_v2",
        "mandate": "035_PIPELINE_GUI_DRAFT",
        "baseline": BASELINE,
        "zip_name": zpath.name,
        "n_files": len(files),
        "files": [
            {
                "path": str(p.relative_to(TRACE)).replace("\\", "/"),
                "sha256": _sha(p),
                "bytes": p.stat().st_size,
            }
            for p in files
        ],
        "status": "DRAFT_FOR_GPT_REVIEW",
        "implementation": False,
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
            f"# Must Review 035 — Mandato Pipeline GUI\n\n"
            f"- ZIP: `{zpath.name}`\n"
            f"- SHA256: `{sha}`\n"
            f"- File path repo: {len(files)}\n"
            f"- Stato: DRAFT_FOR_GPT_REVIEW (nessuna implementazione UI)\n"
            f"- Aprire: 00_LEGGIMI.md → Evergreen/MANDATO_035_PIPELINE_GUI.md\n"
            f"- Atteso: parere GPT GO / GO+modifiche / NO-GO\n"
            f"- Dopo GO: copia in Piani/03_Tecnica/16_PIPELINE_GUI.md e implementazione\n"
        ),
        encoding="utf-8",
    )
    out = {
        "zip": str(zpath),
        "sha256": sha,
        "n_files": len(files),
        "status": "DRAFT_FOR_GPT_REVIEW",
        "implementation": False,
        "LOCK": False,
        "R00": "PARTIAL",
    }
    (OUT / "MUST_REVIEW_035_MANDATO_MANIFEST.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return out


if __name__ == "__main__":
    main()
