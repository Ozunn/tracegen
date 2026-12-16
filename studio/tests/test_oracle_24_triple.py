"""Le coppie buone non provano il terzetto. I due metodi non scelgono lo stesso pezzo."""
import subprocess
import sys

from studio.services.oracle_24_render import PACKAGE
from studio.services.oracle_24_triple import repair_forbidden_triple


def test_supervisor_pair_projection_is_not_a_proof():
    done = subprocess.run(
        [sys.executable, "-m", "unittest", "test_invariants.Invariants.test_pairwise_checks_do_not_prove_triple"],
        cwd=PACKAGE / "tools",
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stderr


def test_repair_removes_a_piece_before_the_sentence_and_does_not_adopt():
    done = repair_forbidden_triple()
    assert done["linguistic"] is False
    assert done["pairs_complete"] is True
    assert done["good_triples"] == 7
    assert done["legacy_closed"] is False
    assert done["exact_closed"] is True
    assert done["greedy_closed"] is True
    assert done["banned_still_reachable"] is False
    assert done["same_piece"] is False
    assert done["removed_exact"] == ["A0"]
    assert done["removed_greedy"] == ["C0"]
    assert done["adopted"] is False
    assert done["book_ready"] is False
