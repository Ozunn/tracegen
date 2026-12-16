"""La regola della porta A accetta le ancore e respinge i casi noti."""
from __future__ import annotations

from studio.services.oracle_24_frames import (
    anchor_rule,
    formal_domain,
    judge_triple,
    relation_swaps,
)


def test_door_a_rule_passes_anchors_and_rejects_known_errors():
    report = anchor_rule()
    assert report["anchors"] == 3
    assert report["rule_pass"] == 3
    assert report["book_ready"] is False
    assert report["approved"] is False
    assert all(row["state"] == "SEMANTIC_RULE_PASS" for row in report["rows"])
    inverted = judge_triple("le fedeltà private.", "non esaurisce", "il soprannome")
    assert inverted["state"] == "SEMANTIC_RULE_FAIL"
    promise = judge_triple("il soprannome", "guarisce", "le fedeltà private.")
    assert promise["state"] == "SEMANTIC_RULE_FAIL"
    other_mask = judge_triple("il soprannome", "non esaurisce", "la voce pubblica")
    assert other_mask["state"] == "SEMANTIC_RULE_FAIL"
    unknown = judge_triple("il soprannome", "non esaurisce", "un concetto non schedato.")
    assert unknown["state"] == "SEMANTIC_RULE_UNKNOWN"
    assert unknown["book_ready"] is False
    good = judge_triple("il soprannome", "non esaurisce", "le fedeltà private.")
    assert good["state"] == "SEMANTIC_RULE_PASS"
    assert good["approved"] is False


def test_every_closed_triple_matches_the_rule_and_anchors_stay_out():
    domain = formal_domain()
    assert domain["sizes"] == [15, 15, 15]
    assert domain["product"] == 15 * 15 * 15
    assert domain["semantic_fail_inside"] == 0
    assert domain["distinct"] == domain["product"]
    assert domain["anchors_inside"] == 3
    assert domain["book_ready"] is False
    assert domain["approved"] is False


def test_many_sentences_differ_only_by_the_verb():
    swaps = relation_swaps()
    assert swaps["sentences_in_cluster"] == 15
    assert swaps["clusters"] == 15 * 15
    assert swaps["relation_swap_pairs"] == 15 * 15 * 15 * 14 // 2
    assert swaps["book_ready"] is False
    assert len(set(swaps["relations"])) == 3
    for relation, sentence in zip(swaps["relations"], swaps["samples"]):
        assert sentence == f"{swaps['subject']} {relation} {swaps['object']}"
