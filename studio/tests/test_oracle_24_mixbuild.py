"""Il 100% chiesto non è lo scambio delle porte. I semi restano tutti."""
from pathlib import Path

from studio.services.oracle_24_mixbuild import empty_protected_is_not_pass, official_mix, shared_piece_stays_together


def test_official_profile_does_not_swap_whole_doors():
    done = official_mix()
    assert done["profile"]["shuffle_intensity"] == 100
    assert done["profile"]["switches_locked"] is True
    assert done["two_doors"] == {"anchors": 4, "preserved": 4, "moved": 2, "mixed_doors": 2}
    assert done["two_movement_percent"] == 50
    assert done["three_doors"]["moved"] == 6
    assert done["three_doors"]["mixed_doors"] == 3
    assert done["three_movement_percent"] == 100
    assert done["sat_optimal"] is True
    assert done["sat_agrees"] is True
    assert done["sat_two_moved"] == 2
    assert done["sat_three_moved"] == 6
    assert done["shared_apart"] == "INFEASIBLE"
    assert done["shared_together"] == "OPTIMAL"
    assert done["sat_real_optimal"] is True
    assert done["sat_real_moved"] == 72
    assert done["sat_real_together"] is True
    assert done["sat_real_removed"] == 0
    assert done["sat_real_same_door"] is False
    assert done["sat_real_pair_door"] == "Q"
    assert abs(done["mixing"] - (2 / 3)) < 1e-9
    assert abs(done["sat_real_mixing"] - (275 / 432)) < 1e-9
    assert done["sat_real_mixing"] < done["mixing"]
    assert done["sat_real_admitted"] == 0
    assert done["sat_real_refused"] == done["sat_real_checked"]
    assert done["ours_empty"] == []
    assert done["sat_real_empty"] == []
    assert done["origin_repeats"] == 0
    assert abs(done["mixing_ceiling"] - (2 / 3)) < 1e-9
    assert done["mixing_ceiling_proved"] is True
    gap = done["pair_gap"]
    assert gap["paths"] == 8 and gap["forbidden"] == 1 and gap["pairs_full"] is True
    assert gap["unique_fragments"] == 6 and gap["boundary_texts"] == 1 and gap["linguistic"] is False
    assert "manca un terzetto" in "\n".join(done["balance"])
    copy = done["source_duplicate"]
    assert copy["cards"] == 2 and copy["removed"] == 0 and copy["distinct_texts"] == 1
    assert copy["ids"] == ["D1", "D2"] and copy["linguistic"] is False
    assert "Copie in più: 0" in "\n".join(done["balance"])
    cuts = done["alternate_cuts"]
    assert cuts["usable"] == 8 and cuts["comma_applied"] == 13 and cuts["shared_blocked"] == 0 and cuts["applied"] == 21
    assert cuts["predicate_is_pass"] is False
    assert cuts["example_id"] == "GPT-SEM-D-01" and cuts["example_middle"] == "ci costa"
    assert "tengono la virgola" in "\n".join(done["balance"])
    assert "Che cosa" in "\n".join(done["balance"])
    assert done["sat_real_linguistic"] is False
    assert done["pieces"] == 212
    assert done["piece_forms"]["nome"] == 104
    assert done["piece_forms"]["sconosciuto"] == 8
    assert done["piece_forms"]["predicato"] == 69
    assert done["piece_forms"]["spezzato"] == 30
    assert done["piece_forms"]["ambiguo"] == 1
    assert done["new_checked"] == 607
    assert done["refused_crosses"] == 607
    assert done["same_thought_new"] == 0
    assert done["new_admitted"] == 0
    assert done["two_origins"] == 400
    assert done["three_origins"] == 194
    assert done["four_origins"] == 13
    assert done["clashes"][0]["text"] == "lascia spazio a"
    assert done["advice"] == 15
    assert done["reflections"] == 57
    assert done["mixed_intent"] == 72
    assert done["pure_reflection"] + done["pure_advice"] + done["mixed_intent"] == 607
    assert done["ratio_exact"] is False
    assert done["density"] == {"words": 701, "distinct": 398, "target": 300, "text_pages": 72}
    request = Path("Esperimenti/oracolo_24/richiesta_mix.jsonl").read_text(encoding="utf-8")
    assert "lascia spazio a" in request
    assert "701" in request
    assert "Non toglierne nessuno" in request
    assert "non si riscrivono" in request
    assert "8 frasi hanno un altro taglio" in request
    assert "\"artificial\": false" in request
    assert done["witness"]["admitted"] is False
    assert len(done["witness"]["forms"]) == 3
    assert len(set(done["witness"]["origins"])) == 2
    assert done["union_proved"] is False
    assert done["mixed_contracts"] == 23
    assert done["preserved"] == 72
    assert done["moved"] == 72
    assert done["anchors_removed"] == 0
    assert done["predicate_is_pass"] is False
    bad = done["incompatible_anchor"]
    assert bad["admitted"] is False
    assert bad["reason"] == "incrocio di semi diversi"
    assert len(bad["ids"]) >= 2
    from studio.services.oracle_24_select import anchor_admits

    sentence = " ".join(bad["parts"])
    assert anchor_admits(sentence) is False
    assert done["incomplete_predicate"] > 0
    from studio.services.oracle_24_census import _SEEDS, _rows
    from studio.services.oracle_24_library import seed_cards
    from studio.services.oracle_24_mixcheck import check_opened

    assert done["incomplete_predicate"] == 5
    assert "Senza un verbo riconosciuto: 0" in "\n".join(done["balance"])
    assert "vàluta è il nome" in "\n".join(done["balance"])
    assert "valùta è il verbo" in "\n".join(done["balance"])
    assert "Qui si legge valùta" in "\n".join(done["balance"])
    assert "àncora è il nome" in "\n".join(done["balance"])
    assert "Qui si legge ancóra" in "\n".join(done["balance"])
    assert "Non è un via libera" in "\n".join(done["balance"])
    assert "Con il verbo in fondo: 4" in "\n".join(done["balance"])
    assert "verbo in fondo" in request
    assert "Senza un verbo riconosciuto: 0" in request
    assert "vàluta è il nome" in request
    assert "Qui si legge valùta" in request
    from studio.services.oracle_24_mixbuild import _thoughts
    written = next(item for item in _thoughts() if item["id"] == "GPT-SEM-W-03")
    assert written["fragments"][1] == "valuta"
    assert "ancóra" not in written["text"]
    ancora = next(item for item in _thoughts() if "ancora" in item["text"])
    assert "ancóra" not in ancora["text"]
    assert "ancora" in ancora["text"]
    assert seed_cards(_rows(_SEEDS))["middle_not_predicate"] == 26
    broken = ("il nome", "resta, fermo", "la fine")
    refused = check_opened(
        [{"id": "t", "origin": "A", "intent": "RIFLESSIONE", "fragments": list(broken)}],
        {"t": "A"},
        {broken},
    )
    assert refused["incomplete_predicate"] == 1
    assert refused["predicate_is_pass"] is False
    assert refused["admitted"] == 0
    assert refused["pieces"] == 3
    assert abs(done["mixing"] - (2 / 3)) < 1e-9
    assert done["swap_moved"] == 72
    assert done["swap_mixing"] == 0
    assert done["swap_accepted"] is False
    assert done["opened_kept"] == 72
    assert done["opened_same_total"] is False
    assert done["opened_new"] == 607
    assert done["opened_lost"] == 576
    assert done["swap_new"] == 0
    assert done["swap_lost"] == 0
    assert done["samples"][0]["origin"] != done["samples"][0]["physical"]
    piece = shared_piece_stays_together()
    assert piece["split_rejected"] is True
    assert piece["together_accepted"] is True
    assert piece["removed"] == 0
    assert empty_protected_is_not_pass()["recovery_pass"] is False
    assert done["reflections"] == 57
    assert done["advice"] == 15
    assert done["ratio_exact"] is False
    assert done["release_accepted"] is False
    assert done["book_ready"] is False
    assert done["approved"] is False
