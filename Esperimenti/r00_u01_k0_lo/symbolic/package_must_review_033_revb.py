"""Must Review differenziale Prompt 033 REV.B — solo ultimo ZIP in Must review/."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
TRACE = Path(__file__).resolve().parents[3]
MR = TRACE / "Must review"
OUT = LAB / "symbolic" / "out"
STAGE = OUT / "_s01_revb_stage"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def write_real_diff() -> Path:
    """Diff effettivo vs baseline dichiarata (git), non solo hash/head."""
    baseline = "HEAD"
    rels = [
        "app/services/editorial_io.py",
        "app/services/s01_actions.py",
        "app/views/symbolic_lab.py",
        "app/tests/test_gui_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/candidate_search.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/valence_rules.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_fixture.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s01.py",
    ]
    chunks = [
        "# DIFF_S01_REVB — diff reale (unified) rispetto a git HEAD\n",
        f"# baseline_ref={baseline}\n",
        "# Nota: file nuovi possono apparire come /dev/null\n\n",
    ]
    for rel in rels:
        p = TRACE / rel
        if not p.is_file():
            chunks.append(f"\n## MISSING {rel}\n")
            continue
        try:
            proc = subprocess.run(
                ["git", "diff", "--no-color", baseline, "--", rel],
                cwd=str(TRACE),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            body = proc.stdout or ""
            if not body.strip():
                # untracked o invariato: prova --no-index (NUL su Windows)
                null = "NUL" if (TRACE.drive) else "/dev/null"
                proc2 = subprocess.run(
                    ["git", "diff", "--no-color", "--no-index", "--", null, rel],
                    cwd=str(TRACE),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                )
                body = proc2.stdout or (
                    f"(nessun diff git tracked; sha={_sha(p)} "
                    f"lines={p.read_text(encoding='utf-8').count(chr(10))+1})\n"
                )
                # se ancora vuoto: dump unificato minimo
                if not body.strip():
                    text = p.read_text(encoding="utf-8")
                    body = (
                        f"--- a/{rel}\n+++ b/{rel}\n"
                        + "".join(f"+{ln}\n" for ln in text.splitlines()[:80])
                        + ("+...\n" if text.count("\n") > 80 else "")
                    )
            chunks.append(f"\n## {rel}\n")
            chunks.append(body if body.endswith("\n") else body + "\n")
        except Exception as e:  # noqa: BLE001
            chunks.append(f"\n## {rel}\nERROR {e}\n")
    dest = OUT / "DIFF_S01.txt"
    dest.write_text("".join(chunks), encoding="utf-8")
    return dest


def collect() -> list[Path]:
    rels = [
        "AGENTS.md",
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/BASELINE_S01_033.md",
        "Evergreen/ROADMAP_SYMBOLIC_INTERNAL.md",
        "Evergreen/COMPONENT_REGISTRY.md",
        "Evergreen/COMPONENT_REGISTRY.json",
        "Evergreen/VALENCE_RULES_S01.md",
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
        "Esperimenti/r00_u01_k0_lo/symbolic/valence_rules.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tpas_valence.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/preflight.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/candidate_search.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_fixture.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s00.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_revc.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/morphit_s00_min.sqlite",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/MORPHIT_S00_MANIFEST.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/REVIEW_S01.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/CHECKLIST_S01.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/DIFF_S01.txt",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_EXPANSION_REPORT.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_CANDIDATES_AUTO.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_CANDIDATES_GUIDED.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_EXPERIMENTAL_PAGES.json",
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
            "# Checklist S01 REV.B\n\n"
            "- [x] Modalita A guidata + B autonoma; gate = B\n"
            "- [x] Ranking generale documentato; matched_readings pertinenti\n"
            "- [x] Valenza regole S01 (PASS/FAIL/UNKNOWN); no LICENSE_UNKNOWN produttivo\n"
            "- [x] cross_check prodotto completo o BLOCKED (no [:3])\n"
            "- [x] morphosyntax su tratti ROLE_SPECS\n"
            "- [x] GUI corpus S00/S01 + worker + preview\n"
            "- [x] ID stabili tr_* + merge surface-safe\n"
            "- [x] Fixture aggiornata + DIFF reale\n"
            "- [x] Solo ultimo ZIP in Must review/\n"
            "- [x] CURRENT invariato; no S02; no LOCK; R00 PARTIAL\n"
        ),
        encoding="utf-8",
    )
    write_real_diff()
    files = collect()
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    for p in files:
        dest = STAGE / p.relative_to(TRACE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)

    import sys

    sys.path.insert(0, str(STAGE))
    sys.path.insert(0, str(STAGE / "Esperimenti" / "r00_u01_k0_lo"))
    from app.adapters.paths import LAB as staged_lab  # type: ignore
    from symbolic.valence_rules import check_od_frame  # type: ignore

    ok = staged_lab.name == "r00_u01_k0_lo" and check_od_frame("dormi")["status"] == "FAIL"

    # elimina TUTTI gli zip precedenti: resta solo l'ultimo che stiamo creando
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()

    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    zpath = MR / f"MustReview_R00_{stamp}_K0_033_S01_REVB.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=str(p.relative_to(TRACE)).replace("\\", "/"))
        zf.writestr(
            "LEGGI_PRIMA_S01_REVB.md",
            (
                "# Must Review 033 S01 REV.B\n\n"
                "Leggere REVIEW_S01.md.\n"
                "R00 PARTIAL. Nessun LOCK. S02 chiusa.\n"
                "Gate automatico = ricerca autonoma (B).\n"
            ),
        )
    # verifica unicita'
    zips = list(MR.glob("MustReview_R00_*.zip"))
    if len(zips) != 1 or zips[0] != zpath:
        raise SystemExit(f"Must review non pulito: {zips}")

    man = {
        "zip": str(zpath),
        "sha256": _sha(zpath),
        "n_files": len(files),
        "files": [str(p.relative_to(TRACE)).replace("\\", "/") for p in files],
        "stage_ok": ok,
        "gate": "S01_REVB",
        "LOCK": False,
        "S02": False,
        "R00": "PARTIAL",
        "only_zip_in_must_review": True,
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
