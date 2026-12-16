"""Staging B001.01: inserisci, reinserisci, undo. Nessuna approvazione."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from studio.services import alias_b001_staging as ST
from studio.services.identity_pool import alias_eligible_for_productive_pool
from studio.services.library_phrase_view import list_phrases_view
from studio.services.project_store import load_project, save_project, temporary_data_dir
from studio.services.split_service import list_split_panels

ROOT = Path(__file__).resolve().parents[2]
INCOMING = ROOT / "Esperimenti" / "alias_b001_01" / "incoming"


def _load() -> list[dict]:
    rows = []
    for line in (INCOMING / "alias_output.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def test_roundtrip() -> None:
    source = _load()
    assert len(source) == 122
    decisions = [
        json.loads(line)
        for line in (INCOMING / "source_decisions.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(decisions) == 928
    blocked = {row["source_id"] for row in decisions if row["status"] != "REINTERPRETED"}
    with tempfile.TemporaryDirectory() as raw:
        with temporary_data_dir(Path(raw)):
            proj = load_project()
            proj["snapshot_id"] = "snap_test_b001"
            proj["pipeline"]["P4"] = "ready"
            save_project(proj)
            first = ST.import_lot(INCOMING)
            assert first["ok"] is True, first
            assert first["inserted"] == 122
            assert first["snapshot_invalidated"] is True
            assert first["registry_imported_as_alias"] is False
            assert first["fragment_groups"] == 9
            proj = load_project()
            assert not proj.get("snapshot_id")
            staged = [row for row in proj["phrases"] if row.get("staging_lot") == ST.LOT]
            assert len(staged) == 122
            by_ext = {row["external_id"]: row for row in staged}
            for row in source:
                got = by_ext[row["id"]]
                assert got["text"] == row["text"]
                assert got["text_sha256"] == row["text_sha256"]
                assert got["preview_state"] == "candidato"
                assert got["human_approved"] is False
                assert got["productive"] is False
                assert got["locked"] is False
                assert got["preview_state"] != "approvazione"
                assert got["status"] != "APPROVATO"
                assert got["editorial_type"] == row["editorial_type"]
                assert got["concept"] == row["concept"]
                assert got["source_ids"] == row["source_ids"]
                assert not set(got["source_ids"]) & blocked
            assert not alias_eligible_for_productive_pool({"status": "CANDIDATO"})
            again = ST.import_lot(INCOMING)
            assert again["inserted"] == 0 and again["unchanged"] == 122
            assert len(load_project()["phrases"]) == 122
            view = list_phrases_view("alias_b001_01")
            assert len(view["rows"]) == 122
            assert all(row["preview_state"] == "candidato" and row["is_active"] is False for row in view["rows"])
            panels = list_split_panels("alias_b001_01")
            assert panels["n_phrases"] == 122
            note = panels["phrases"][0]["staging_note"]
            assert "ricompone" in note and "non ricompone" in note
            assert panels["phrases"][0]["alias"] == source[0]["text"]
            dirty = load_project()
            dirty["phrases"][0]["text"] = dirty["phrases"][0]["text"] + "!"
            save_project(dirty)
            blocked_import = ST.import_lot(INCOMING)
            assert blocked_import["ok"] is False
            assert load_project()["phrases"][0]["text"].endswith("!")
            undone = ST.undo_lot()
            assert undone["ok"] is True and undone["removed"] == 122
            restored = load_project()
            assert restored.get("snapshot_id") == "snap_test_b001"
            assert not any(row.get("staging_lot") for row in restored["phrases"])
            assert not restored.get("alias_staging")


def main() -> int:
    test_roundtrip()
    print("PASS test_alias_b001_staging")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
