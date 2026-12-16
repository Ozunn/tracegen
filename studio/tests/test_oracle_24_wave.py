"""L'ondata B scarta copie e promesse. Non stampa un incrocio."""
from studio.services.oracle_24_wave import judge_door_b


def _item(done, candidate_id):
    return next(item for item in done["items"] if item["candidate_id"] == candidate_id)


def test_door_b_wave_stays_out_of_the_book():
    done = judge_door_b()
    assert done["candidates"] == 18
    assert done["excluded_duplicate"] == 4
    assert done["near_seed"] == 2
    assert done["copies"] == 6
    assert done["promise_fail"] == 1
    assert done["admitted"] == 0
    assert done["book_ready"] == 0
    assert done["product_printed"] == 0
    assert done["unknown_is_pass"] is False
    assert done["approved"] is False
    assert _item(done, "ONDA2-B-0-06")["formal"] == "NEAR_SEED"
    assert _item(done, "ONDA2-B-0-02")["formal"] == "EXCLUDED_DUPLICATE"
    assert _item(done, "ONDA2-B-2-06")["semantic_rule"] == "SEMANTIC_RULE_FAIL"
    kept = _item(done, "ONDA2-B-0-01")
    assert kept["formal"] == "FORMAL_UNKNOWN"
    assert kept["semantic_rule"] == "SEMANTIC_RULE_UNKNOWN"
    assert kept["book_ready"] is False
    assert all(item["book_ready"] is False for item in done["items"])
    assert all(item["approved"] is False for item in done["items"])
