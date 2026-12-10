"""Test regressione D01-D (integrita, diritti, traduzioni)."""
from __future__ import annotations

import json
from pathlib import Path

from adapters.gutenberg_extract import (
    split_stray_birds,
    split_tao_legge,
    strip_gutenberg,
    verify_gutenberg_identity,
)
from rights_d01d import rights_for

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache" / "candidates"
APPROVED = ROOT / "Biblioteca" / "SOURCE_LIBRARY" / "CORPUS_APPROVED.jsonl"


def load_approved():
    if not APPROVED.exists():
        return []
    return [json.loads(l) for l in APPROVED.read_text(encoding="utf-8").splitlines() if l.strip()]


def t_wrong_gutenberg_id():
    p = ROOT / "fixtures" / "gutenberg_132_art_of_war_head.txt"
    assert p.exists()
    ok, reason, info = verify_gutenberg_identity(
        p, expected_title_substr="Enchiridion", expected_author_substr="Epictetus"
    )
    assert not ok
    assert "Art of War" in info.get("title", "") or reason == "title_mismatch"


def t_title_author_gate():
    p = CACHE / "tagore_stray_birds_6524.txt"
    ok, _, _ = verify_gutenberg_identity(p, expected_title_substr="Stray Birds", expected_author_substr="Tagore")
    assert ok
    bad, _, _ = verify_gutenberg_identity(p, expected_title_substr="Prophet", expected_author_substr="Gibran")
    assert not bad


def t_tagore_first_and_326():
    body = strip_gutenberg((CACHE / "tagore_stray_birds_6524.txt").read_text(encoding="utf-8", errors="replace"))
    units = split_stray_birds(body)
    nums = [int(n) for n, _ in units]
    assert 1 in nums and len(units) == 326
    assert "project gutenberg" not in units[-1][1].casefold()


def t_tao_all_81():
    body = strip_gutenberg((CACHE / "legge_tao_te_ching_216.txt").read_text(encoding="utf-8", errors="replace"))
    units = split_tao_legge(body)
    nums = sorted(int(n) for n, _ in units)
    assert nums == list(range(1, 82))


def t_no_license_in_units():
    rows = load_approved()
    for r in rows:
        if r["source_id"].startswith("pg_"):
            assert "project gutenberg" not in r["normalized_text"].casefold()


def t_dhp_colophon_separated():
    rows = [r for r in load_approved() if r["collection_id"] == "buddhism_dhp_en_sujato"]
    last = sorted(rows, key=lambda x: x["record_id"])[-1]
    assert "are complete" not in last["normalized_text"].casefold()
    assert last.get("editorial_paratext")


def t_zen_preface_role():
    rows = [r for r in load_approved() if r["collection_id"].startswith("zen_")]
    assert any(r.get("unit_role") for r in rows)


def t_rejected_not_in_active():
    rows = load_approved()
    blob = " ".join(r["collection_id"] + r["source_id"] for r in rows)
    assert "epictetus" not in blob
    assert "leopardi" not in blob
    assert "tatoeba" not in blob


def t_rights_unknown_not_commercial_blind():
    faith = rights_for("openzen_faith_in_mind_en")
    assert faith["rights_status"] == "RIGHTS_UNKNOWN"
    assert faith.get("commercial_use") is False


def t_translation_not_auto_approved():
    path = ROOT / "Biblioteca" / "ITALIAN_REFERENCE_LIBRARY" / "TRANSLATION_CANDIDATES.jsonl"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        assert r.get("editorial_status") == "PENDING_TRANSLATION_REVIEW"
        assert r.get("author_decision") == "PENDING"


def t_missing_meta_quarantine():
    from adapters.wikisource_leopardi import unit_from_snapshot
    import shutil

    snap = ROOT / ".cache" / "snapshots" / "leopardi_I.json"
    if not snap.exists():
        return
    dest = ROOT / "fixtures" / "d01d_nometa" / "leopardi_I.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(snap, dest)
    meta = Path(str(dest) + ".meta.json")
    if meta.exists():
        meta.unlink()
    rec = unit_from_snapshot(dest)
    assert rec["provenance_ok"] is False
    assert rec["quality_status"] != "VERIFIED"


def main() -> None:
    tests = [
        t_wrong_gutenberg_id,
        t_title_author_gate,
        t_tagore_first_and_326,
        t_tao_all_81,
        t_no_license_in_units,
        t_dhp_colophon_separated,
        t_zen_preface_role,
        t_rejected_not_in_active,
        t_rights_unknown_not_commercial_blind,
        t_translation_not_auto_approved,
        t_missing_meta_quarantine,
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
    print("ALL_D01D_INTEGRITY_PASS", len(tests))


if __name__ == "__main__":
    main()
