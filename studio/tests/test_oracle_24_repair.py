"""Il costruttore non sceglie un verbo della porta A solo perché sta in lista."""
from studio.services.oracle_24_repair import repair_door_a


def test_equivalent_verbs_are_not_a_choice():
    done = repair_door_a()
    assert done["relations"] == 15
    assert done["product_before"] == 15 * 15 * 15
    assert done["class_signatures"] == 1
    assert done["max_relations_kept"] == 1
    assert done["product_if_one_relation"] == 15 * 15
    assert done["tied_choices"] == 15
    assert done["methods_agree"] is True
    assert done["frozen"] is False
    assert done["winner"] == ""
    assert done["alphabetical_tiebreak"] is False
    assert done["book_ready"] is False
    assert done["approved"] is False
    assert "non si sceglie" in done["note"]
