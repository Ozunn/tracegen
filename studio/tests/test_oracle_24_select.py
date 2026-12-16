"""Un seme resta intero. L'ondata nuova non entra nel libro da sola."""
from __future__ import annotations

from studio.services.oracle_24_select import (
    anchor_admits,
    anchor_book,
    crosses_anchors,
    judge_wave,
    seed_split_guard,
    split_seed,
)


def test_anchors_do_not_cross_and_the_wave_stays_unready():
    admitted = anchor_book()
    assert len(admitted) == 72
    assert all(item["scope"] == "ANCHOR_ONLY" for item in admitted)
    assert all(item["semantic_rule"] == "UNKNOWN" for item in admitted)
    assert all(item["book_ready"] is False for item in admitted)
    first = [item for item in admitted if item["door"] == "A"]
    mixed = f"{first[0]['parts'][0]} {first[1]['parts'][1]} {first[0]['parts'][2]}"
    assert mixed != first[0]["text"]
    assert anchor_admits(first[0]["text"]) is True
    assert anchor_admits(mixed) is False
    assert crosses_anchors(mixed) is True
    assert crosses_anchors(first[0]["text"]) is False
    whole = split_seed(first[0]["text"])
    assert whole["bound"] is True
    assert whole["released_to_pool"] == 0
    assert len(whole["parts"]) == 3
    blocked = split_seed(mixed)
    assert blocked["ok"] is False
    assert blocked["released_to_pool"] == 0
    guard = seed_split_guard()
    assert guard["seeds"] == 72
    assert guard["parts_released"] == 0
    assert guard["cross_blocked"] is True
    assert guard["approved"] is False
    wave = judge_wave()
    assert wave["candidates"] == 36
    assert wave["book_ready"] == 0
    assert wave["excluded_duplicate"] == 0
    assert wave["unknown_is_pass"] is False
    assert wave["approved"] is False
    assert all(item["semantic_rule"] == "UNKNOWN" for item in wave["items"])
    assert all(item["book_ready"] is False for item in wave["items"])
