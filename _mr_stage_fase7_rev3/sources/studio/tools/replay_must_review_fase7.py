"""Replay Must Review FASE7 autosufficiente: ZIP + lessico minimo + test core."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MR = ROOT / "Must review"
LEX_SRC = ROOT / "studio" / "data" / "replay" / "morphit_min.sqlite"


def latest_zip() -> Path:
    zips = sorted(
        MR.glob("MustReview_FASE7_REV3_*.zip"), key=lambda p: p.stat().st_mtime
    )
    if not zips:
        raise SystemExit("no FASE7 REV3 zip in Must review/")
    return zips[-1]


def _ensure_min_lexicon(dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if LEX_SRC.is_file():
        shutil.copy2(LEX_SRC, dest)
        return dest
    # fallback: crea al volo
    con = sqlite3.connect(str(dest))
    con.execute("CREATE TABLE morph (form TEXT, lemma TEXT, tag TEXT)")
    con.executemany(
        "INSERT INTO morph(form, lemma, tag) VALUES (?,?,?)",
        [
            ("persona", "persona", "NOUN"),
            ("donne", "donna", "NOUN"),
            ("sapienti", "sapiente", "ADJ"),
        ],
    )
    con.commit()
    con.close()
    return dest


def main() -> int:
    zpath = latest_zip()
    stage = Path(tempfile.mkdtemp(prefix="tg_mr_replay_"))
    with zipfile.ZipFile(zpath, "r") as zf:
        zf.extractall(stage)

    # Preferisci sources dallo ZIP se presenti; altrimenti tree di lavoro.
    src_root = stage / "sources"
    work = ROOT
    if (src_root / "studio").is_dir():
        # Monta uno staging eseguibile: copia sources/studio sotto stage/run
        run = stage / "run"
        run.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src_root / "studio", run / "studio", dirs_exist_ok=True)
        work = run

    lex = _ensure_min_lexicon(work / "studio" / "data" / "replay" / "morphit_min.sqlite")
    proj_min = work / "studio" / "data" / "replay" / "project_min"
    if not (proj_min / "project.json").is_file():
        # Copia dal tree di lavoro se lo ZIP non la contiene (retrocompatibilita').
        src_pm = ROOT / "studio" / "data" / "replay" / "project_min" / "project.json"
        if src_pm.is_file():
            proj_min.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_pm, proj_min / "project.json")
    # Punta sanify al lessico minimo + progetto minimo (senza Morph/project live).
    env = dict(os.environ)
    env["PYTHONPATH"] = str(work)
    env["TRACEGEN_SANIFY_MORPH"] = str(lex)
    if (proj_min / "project.json").is_file():
        env["TRACEGEN_DATA_DIR"] = str(proj_min)

    ev = stage / "evidence"
    shots = sorted(p.name for p in ev.glob("*.png")) if ev.is_dir() else []
    report = {
        "zip": zpath.name,
        "stage": str(stage),
        "work": str(work),
        "lexicon": str(lex),
        "project_min": str(proj_min) if (proj_min / "project.json").is_file() else "",
        "has_00": (stage / "00_LEGGIMI.md").is_file(),
        "has_checks": (stage / "checks.json").is_file(),
        "has_manifest": (stage / "manifest.json").is_file(),
        "shots": shots,
        "self_contained_sources": (src_root / "studio").is_dir(),
    }
    if report["has_checks"]:
        report["checks"] = json.loads(
            (stage / "checks.json").read_text(encoding="utf-8")
        )

    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "unittest",
            "studio.tests.test_sanify_service_rev3",
            "studio.tests.test_fase7_rev3_gates",
            "studio.tests.test_fase7_adversarial",
            "studio.tests.test_library_review_rev3b",
        ],
        cwd=str(work if (work / "studio" / "tests").is_dir() else ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    report["unittest_returncode"] = proc.returncode
    report["unittest_tail"] = ((proc.stdout or "") + "\n" + (proc.stderr or ""))[-1200:]
    out = ROOT / "studio" / "out" / "FASE7_MR_REPLAY.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "ok": proc.returncode == 0,
                "out": str(out),
                "zip": zpath.name,
                "shots_n": len(report["shots"]),
                "lexicon": str(lex),
            },
            ensure_ascii=False,
        )
    )
    shutil.rmtree(stage, ignore_errors=True)
    return int(proc.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
