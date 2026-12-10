"""Test contrattuali: storici (fixture) + biblioteca attiva D01-E."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.levels import split_documental_linguistic
from core.rights import commercial_decision, filter_commercial
from core.validate import decide_quality, screen_artifact

ROOT = Path(__file__).resolve().parent
REG = json.loads((ROOT / "sources" / "registry.json").read_text(encoding="utf-8"))
FIXTURE_LEO = ROOT / "fixtures" / "historical" / "leopardi_I.json"
APPROVED = ROOT / "Biblioteca" / "SOURCE_LIBRARY" / "CORPUS_APPROVED.jsonl"


def _ensure_leopardi_fixture() -> Path:
    """Fixture storica minima; NON usa la biblioteca attiva."""
    FIXTURE_LEO.parent.mkdir(parents=True, exist_ok=True)
    meta = Path(str(FIXTURE_LEO) + ".meta.json")
    cache = ROOT / ".cache" / "snapshots" / "leopardi_I.json"
    cache_meta = Path(str(cache) + ".meta.json")
    if not FIXTURE_LEO.exists():
        if not cache.exists() or not cache_meta.exists():
            raise FileNotFoundError("historical_leopardi_fixture_missing")
        shutil.copy2(cache, FIXTURE_LEO)
        shutil.copy2(cache_meta, meta)
    elif not meta.exists():
        if cache_meta.exists():
            shutil.copy2(cache_meta, meta)
        else:
            raise FileNotFoundError("historical_leopardi_meta_missing")
    return FIXTURE_LEO


def t01_historical_leopardi_fixture():
    from adapters.wikisource_leopardi import unit_from_snapshot

    snap = _ensure_leopardi_fixture()
    rec = unit_from_snapshot(snap)
    assert rec["quality_status"] == "VERIFIED", rec
    assert rec["provenance_ok"] is True


def t02_unknown_source_blocked():
    rec = {
        "source_id": "does_not_exist",
        "quality_status": "VERIFIED",
        "provenance_ok": True,
        "rights_status": "ADMISSIBLE",
    }
    ok, reason = commercial_decision(rec, REG)
    assert not ok and reason == "source_not_in_registry"


def t03_crusca_unknown_blocked():
    rec = {
        "source_id": "crusca_proverbi_italiani",
        "quality_status": "VERIFIED",
        "provenance_ok": True,
        "rights_status": "ADMISSIBLE",
    }
    ok, reason = commercial_decision(rec, REG)
    assert not ok and "UNKNOWN" in reason


def t04_foreign_page_not_verified():
    from adapters.wikisource_leopardi import unit_from_snapshot

    payload = {
        "parse": {
            "title": "Pagina estranea",
            "pageid": 1,
            "revid": 9,
            "text": "<div class='prp-pages-output'><p>Testo qualsiasi abbastanza lungo per sembrare un pensiero filosofico italiano.</p></div>",
            "wikitext": "",
        }
    }
    dest = ROOT / "fixtures" / "leopardi_FAKE.json"
    dest.write_text(json.dumps(payload), encoding="utf-8")
    rec = unit_from_snapshot(dest)
    assert rec["quality_status"] != "VERIFIED"
    assert rec["provenance_ok"] is False


def t05_heading_split():
    sample = "LXXVI.\n\nNulla è piú raro al mondo, che una persona abitualmente sopportabile."
    out = split_documental_linguistic(sample, "LXXVI")
    assert out["linguistic_text"].startswith("Nulla")
    assert "LXXVI" not in out["linguistic_text"]


def t06_artifact_screen():
    st, _ = screen_artifact("Chi tace acconsente")
    q, _ = decide_quality(artifact_status=st, provenance_ok=False, text="Chi tace acconsente")
    assert q != "VERIFIED"


def t07_active_library_no_leopardi_epictetus():
    assert APPROVED.exists(), "approved_corpus_missing"
    blob = APPROVED.read_text(encoding="utf-8")
    assert "leopardi" not in blob.casefold()
    assert "epictetus" not in blob.casefold()
    assert "tatoeba" not in blob.casefold()


def t08_dhp_count_reproducible():
    assert APPROVED.exists(), "approved_corpus_missing"
    n = sum(1 for l in APPROVED.open(encoding="utf-8") if '"buddhism_dhp_en_sujato"' in l)
    assert n == 423, n


def t09_rejected_not_commercial():
    rec = {
        "source_id": "ia_giusti_ocr_r00_lingua",
        "quality_status": "VERIFIED",
        "provenance_ok": True,
        "rights_status": "ADMISSIBLE",
    }
    ok, _ = commercial_decision(rec, REG)
    assert not ok


def t10_missing_meta_not_pass():
    from adapters.wikisource_leopardi import unit_from_snapshot

    snap = _ensure_leopardi_fixture()
    data = json.loads(snap.read_text(encoding="utf-8"))
    p = ROOT / "fixtures" / "nometa" / "leopardi_I.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data), encoding="utf-8")
    meta = Path(str(p) + ".meta.json")
    if meta.exists():
        meta.unlink()
    rec = unit_from_snapshot(p)
    assert rec["provenance_ok"] is False
    assert rec["quality_status"] != "VERIFIED"


def main() -> None:
    tests = [
        t01_historical_leopardi_fixture,
        t02_unknown_source_blocked,
        t03_crusca_unknown_blocked,
        t04_foreign_page_not_verified,
        t05_heading_split,
        t06_artifact_screen,
        t07_active_library_no_leopardi_epictetus,
        t08_dhp_count_reproducible,
        t09_rejected_not_commercial,
        t10_missing_meta_not_pass,
    ]
    failed = []
    for fn in tests:
        try:
            fn()
            print("PASS", fn.__name__)
        except Exception as e:
            failed.append((fn.__name__, str(e)))
            print("FAIL", fn.__name__, e)
    if failed:
        raise SystemExit(1)
    print("ALL_CONTRACT_TESTS_PASS", len(tests))


if __name__ == "__main__":
    main()
