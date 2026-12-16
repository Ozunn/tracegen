"""Estratto morfologico minimo S00 (licenza Morph-it CC BY-SA 2.0 / LGPL)."""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import tempfile
from pathlib import Path

from symbolic import family_spec as FS
from symbolic.morph_lock import DEFAULT_DB

ROOT = Path(__file__).resolve().parents[1]
FIX_DIR = ROOT / "symbolic" / "fixtures" / "morphit_s00"
FIX_DB = FIX_DIR / "morphit_s00_min.sqlite"
FIX_MANIFEST = FIX_DIR / "MORPHIT_S00_MANIFEST.json"

# Forme famiglia + NEG + S01 (dormi/tavoli/autonome tipiche + seed guidati)
EXTRA_FORMS = [
    "merita",
    "meritano",
    "nuovi",
    "tavolo",
    "tavoli",
    "orizzonti",
    "mangia",
    "dormi",
    "ascolti",
    "lentamente",
    "profonde",
    "ferite",
    "dici",
    "anzi",
    "afre",
    "albe",
    "mandi",
    "certo",
    "salutari",
    "occasionali",
    "sei",
    "esisti",
    "balli",
    "ballare",
    "domani",
    "scoprirai",
    "nuovi",
    "orizzonti",
    "presto",
    "troverai",
    "apri",
    "trovi",
    "custodisci",
    "ricordi",
    "segui",
    "pienamente",
    "sinceramente",
    "fortemente",
    "antiche",
    "silenziose",
    "segrete",
    "aperte",
    "vive",
    "tracce",
    "memorie",
    "parole",
    "soglie",
    "radici",
    "abbacchi",
    "abbastanza",
    "abbandonate",
    "abbazie",
]


def all_s00_forms() -> list[str]:
    forms = []
    for v in FS.LEXICA.values():
        forms.extend(v)
    forms.extend(EXTRA_FORMS)
    return sorted(set(forms))


def load_manifest() -> dict | None:
    if not FIX_MANIFEST.is_file():
        return None
    return json.loads(FIX_MANIFEST.read_text(encoding="utf-8"))


def fixture_ready() -> bool:
    return FIX_DB.is_file() and FIX_MANIFEST.is_file()


def build_min_fixture(src_db: Path | None = None, *, force: bool = False) -> dict:
    """
    Rigenerazione atomica. Non elimina il fixture prima di verificare la sorgente.
    Se manca il DB completo e il fixture esiste: riusa il fixture (test minimali).
    """
    src = Path(src_db) if src_db else DEFAULT_DB
    FIX_DIR.mkdir(parents=True, exist_ok=True)

    if not src.is_file():
        if fixture_ready() and not force:
            man = load_manifest() or {}
            man = dict(man)
            man["reused_existing_fixture"] = True
            man["source_missing"] = str(src)
            return man
        raise FileNotFoundError(
            f"Morph-it sorgente assente ({src}) e fixture minimo non disponibile"
        )

    forms = all_s00_forms()
    src_con = sqlite3.connect(f"file:{src.as_posix()}?mode=ro", uri=True)
    try:
        rows = []
        for f in forms:
            got = src_con.execute(
                "SELECT form, lemma, tag FROM morph WHERE form = ?", (f,)
            ).fetchall()
            rows.extend(got)
    finally:
        src_con.close()

    fd, tmp_name = tempfile.mkstemp(prefix="morphit_s00_", suffix=".sqlite", dir=str(FIX_DIR))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        dst = sqlite3.connect(str(tmp_path))
        try:
            dst.execute("CREATE TABLE morph (form TEXT, lemma TEXT, tag TEXT)")
            dst.executemany("INSERT INTO morph(form, lemma, tag) VALUES (?,?,?)", rows)
            dst.commit()
        finally:
            dst.close()
        # sostituzione atomica (stesso volume)
        os.replace(str(tmp_path), str(FIX_DB))
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise

    raw = FIX_DB.read_bytes()
    sha = hashlib.sha256(raw).hexdigest().upper()
    manifest = {
        "resource": "Morph-it!",
        "version": "0.4.8",
        "authors": "Marco Baroni, Eros Zanchetta",
        "license": "CC BY-SA 2.0 / LGPL",
        "attribution_url": "https://docs.sslmit.unibo.it/doku.php?id=resources:morph-it",
        "source_db": str(src),
        "subset_forms": forms,
        "rows_n": len(rows),
        "fixture_db": str(FIX_DB.relative_to(ROOT)),
        "sha256": sha,
        "bytes": len(raw),
        "reused_existing_fixture": False,
        "note": "Subset ridotto per test S00; non sostituisce Morph-it completo",
    }
    FIX_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (FIX_DIR / "ATTRIBUTION.md").write_text(
        (
            "# Morph-it! subset S00\n\n"
            "Contiene dati da Morph-it! di Marco Baroni e Eros Zanchetta,\n"
            "licenza CC BY-SA 2.0 e LGPL.\n"
            "https://docs.sslmit.unibo.it/doku.php?id=resources:morph-it\n"
        ),
        encoding="utf-8",
    )
    return manifest


if __name__ == "__main__":
    print(json.dumps(build_min_fixture(), indent=2, ensure_ascii=False))
