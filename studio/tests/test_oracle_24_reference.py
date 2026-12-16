"""Il foglio di riferimento ha tante frasi e poche forme. Non è il libro."""
from studio.services.oracle_24_reference import reference_measure


def test_reference_sheet_is_counted_and_not_adopted():
    done = reference_measure()
    assert done["paths"] == 19000000
    assert done["distinct_union"] == 19000000
    assert done["duplicate_paths"] == 0
    assert done["cross_type_overlap"] == 0
    assert done["distinct_forms"] == 1768
    assert done["forms_min"] == 34
    assert done["forms_max"] == 132
    assert 71 < done["forms_mean"] < 72
    assert done["target_forms_per_page"] == 300
    assert done["adopted"] is False
    assert done["book_ready"] is False
    assert done["approved"] is False
