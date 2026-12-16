"""Il metodo vecchio non chiude. I due metodi nuovi concordano, sullo stesso caso piccolo."""
from studio.services.oracle_24_choice import selection_choice


def test_greedy_matches_exact_and_legacy_does_not_close():
    done = selection_choice()
    assert done["legacy_kept"] == 9
    assert done["legacy_closed"] is False
    assert done["paths"] == 18
    assert done["greedy_paths"] == 18
    assert done["agree"] is True
    assert done["unknown_treated_as_pass"] is False
    assert done["legacy_adopted"] is False
    assert done["linguistic"] is False
    assert done["approved"] is False
