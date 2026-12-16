"""I semi restano ancore. Lo sconosciuto non diventa un via libera."""
from __future__ import annotations

from studio.services.oracle_24_census import census


def test_anchors_are_not_a_ready_book():
    report = census()
    assert report["seeds"] == 72
    assert report["seed_hash_ok"] == 72
    assert report["seed_join_ok"] == 72
    assert report["anchors_only"] is True
    assert report["semantic_rule"] == "UNKNOWN"
    assert report["unknown_is_pass"] is False
    assert report["approved"] is False
    assert report["certified"] is False
    assert report["ready_doors"] == 0
    assert len(report["doors"]) == 24
    assert sum(door["seeds"] for door in report["doors"]) == 72
    assert report["reservoir_addresses"] == 6700
    assert report["reservoir_hash_ok"] == 6700
    assert report["reservoir_distinct"] < 6700
    assert all(door["semantic_rule"] == "UNKNOWN" for door in report["doors"])
    assert all(door["ready"] is False for door in report["doors"])
    covered = sum(door["pieces"] for door in report["doors"])
    covered += sum(door["pieces"] for door in report["legacy_io"])
    assert covered == 6700
    assert {door["letter"] for door in report["legacy_io"]} == {"I", "O"}
    empty = [door["letter"] for door in report["doors"] if door["pieces"] == 0]
    assert empty == ["Y", "Z"]
