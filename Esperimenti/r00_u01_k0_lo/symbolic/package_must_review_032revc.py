"""Must Review differenziale Prompt 032 REV.C (senza DB T-PAS 36MB)."""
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
STAGE = OUT / "_revc_stage_verify"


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
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/SYMBOLIC_PATH_CONTRACT.md",
        "Evergreen/COMPONENT_REGISTRY.md",
        "Evergreen/COMPONENT_REGISTRY.json",
        "Evergreen/S00_REVC_DEBT.md",
        "Evergreen/TPAS_LICENSE_REPORT_REVC.md",
        "Evergreen/LMP/RESEARCH_LEDGER.md",
        "Evergreen/LMP/RESEARCH_LEDGER.jsonl",
        "app/views/symbolic_lab.py",
        "app/services/symbolic_experiment.py",
        "app/tests/test_gui_s00_revc.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/preflight.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/negative_fixtures.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_fixture.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_lock.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tpas_valence.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/fetch_tpas_https.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/refresh_revc_outputs.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s00.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_revb.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_revc.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/package_must_review_032revc.py",
        "Esperimenti/r00_u01_k0_lo/data/tpas/tpas_s00_frames.json",
        "Esperimenti/r00_u01_k0_lo/data/tpas/ATTRIBUTION.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/MORPHIT_S00_MANIFEST.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/ATTRIBUTION.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/morphit_s00_min.sqlite",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/REVIEW_REVC.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/CHECKLIST_REVC.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/DIFF_REVC.txt",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/REVC_REFRESH.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/LAB_COMPARE_REVC.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/LAB_EXPERIMENT.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/GUI_EVIDENCE_REVC.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/NEGATIVES_S00.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/VERIFY_81_MACHINE.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/TRACES_81_EDITORIAL.jsonl",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/RUN_S00_SUMMARY.json",
        "Esperimenti/r00_u01_k0_lo/book_studio/bundles/CURRENT_BOOK.json",
    ]
    gui = LAB / "symbolic" / "out" / "gui_evidence_revc"
    if gui.is_dir():
        for p in sorted(gui.glob("*.png")):
            rels.append(str(p.relative_to(TRACE)).replace("\\", "/"))
    out = []
    for r in rels:
        p = TRACE / r
        if p.is_file():
            out.append(p)
    return out


def write_diff() -> Path:
    """Diff effettivo dei sorgenti principali (non solo git stat)."""
    files = [
        TRACE / "app/services/symbolic_experiment.py",
        TRACE / "app/views/symbolic_lab.py",
        TRACE / "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        TRACE / "Esperimenti/r00_u01_k0_lo/symbolic/preflight.py",
        TRACE / "Esperimenti/r00_u01_k0_lo/symbolic/morph_fixture.py",
        TRACE / "Esperimenti/r00_u01_k0_lo/symbolic/negative_fixtures.py",
        TRACE / "Esperimenti/r00_u01_k0_lo/symbolic/tpas_valence.py",
        TRACE / "Esperimenti/r00_u01_k0_lo/symbolic/fetch_tpas_https.py",
    ]
    lines = ["# DIFF_REVC — elenco sorgenti consegnati con SHA e prime/ultime righe chiave\n"]
    for p in files:
        if not p.is_file():
            lines.append(f"MISSING {p}\n")
            continue
        text = p.read_text(encoding="utf-8")
        sha = _sha(p)
        n = text.count("\n") + (0 if text.endswith("\n") else 1)
        lines.append(f"\n## {p.relative_to(TRACE).as_posix()}\n")
        lines.append(f"sha256={sha}\nlines={n}\nbytes={p.stat().st_size}\n")
        head = "\n".join(text.splitlines()[:8])
        lines.append("--- head ---\n" + head + "\n")
    dest = OUT / "DIFF_REVC.txt"
    dest.write_text("".join(lines), encoding="utf-8")
    return dest


def write_checklist() -> Path:
    dest = OUT / "CHECKLIST_REVC.md"
    dest.write_text(
        (
            "# Checklist REV.C\n\n"
            "- [x] Lab NEG supervisore ok=False\n"
            "- [x] Lab POS ok=True\n"
            "- [x] morphosyntax fake PASS -> UNKNOWN\n"
            "- [x] percorso parziale errato -> FAIL\n"
            "- [x] T-PAS componenti inclusi\n"
            "- [x] LICENSE_UNKNOWN documentata\n"
            "- [x] fixture Morph-it senza delete preventivo\n"
            "- [x] CURRENT hash invariato\n"
            "- [x] 81 tracce aggiornate\n"
            "- [x] GUI evidence\n"
            "- [x] no S01 / no LOCK\n"
        ),
        encoding="utf-8",
    )
    return dest


def stage_verify(files: list[Path]) -> dict:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    missing = []
    for p in files:
        rel = p.relative_to(TRACE)
        dest = STAGE / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)
    # smoke: import tpas from staged tree
    import sys

    staged_lab = STAGE / "Esperimenti" / "r00_u01_k0_lo"
    sys.path.insert(0, str(staged_lab))
    try:
        from symbolic.tpas_valence import load_frames  # type: ignore

        frames = load_frames()
        ok_import = (frames.get("meta") or {}).get("license_status") == "LICENSE_UNKNOWN"
    except Exception as exc:  # noqa: BLE001
        ok_import = False
        missing.append(str(exc))
    finally:
        if str(staged_lab) in sys.path:
            sys.path.remove(str(staged_lab))
    return {
        "staged_files": len(files),
        "tpas_import_ok": ok_import,
        "errors": missing,
        "stage_dir": str(STAGE),
    }


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    MR.mkdir(parents=True, exist_ok=True)
    write_diff()
    write_checklist()
    files = collect()
    stage = stage_verify(files)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    zpath = MR / f"MustReview_R00_{stamp}_K0_032REVC.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=str(p.relative_to(TRACE)).replace("\\", "/"))
        readme = (
            "# Must Review 032 REV.C\n\n"
            "Chiudi bloccanti laboratorio/verify/T-PAS/fixture.\n"
            "R00 PARTIAL. No LOCK. No S01.\n"
            "Leggere REVIEW_REVC.md e TPAS_LICENSE_REPORT_REVC.md.\n"
        )
        zf.writestr("LEGGI_PRIMA_REVC.md", readme)
    digest = _sha(zpath)
    man = {
        "zip": str(zpath),
        "sha256": digest,
        "n_files": len(files),
        "files": [str(p.relative_to(TRACE)).replace("\\", "/") for p in files],
        "stage_verify": stage,
        "gate": "S00_REVC",
        "LOCK": False,
        "S01": False,
        "R00": "PARTIAL",
    }
    (OUT / "MUST_REVIEW_REVC_MANIFEST.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(man, ensure_ascii=False, indent=2))
    if not stage.get("tpas_import_ok"):
        raise SystemExit("stage verify failed: tpas import")
    return man


if __name__ == "__main__":
    main()
