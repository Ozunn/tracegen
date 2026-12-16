"""Riesegue il confronto del supervisore. Non è una prova sull'italiano."""
from __future__ import annotations

import contextlib
import importlib.util
import io
from typing import Any

from studio.services.oracle_24_render import PACKAGE
from studio.services.oracle_24_triple import repair_forbidden_triple


def selection_choice() -> dict[str, Any]:
    path = PACKAGE / "tools" / "selection_demo.py"
    spec = importlib.util.spec_from_file_location("selection_demo_ref", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with contextlib.redirect_stdout(io.StringIO()):
        report = module.main()
    greedy = [list(group) for group in report["greedy_domains"]]
    optimal = [list(group) for group in report["optimal_small_domains"]]
    agree = greedy == optimal
    triple = repair_forbidden_triple()
    return {
        "legacy_kept": report["legacy_existential_kept"],
        "legacy_closed": report["legacy_closed"],
        "paths": report["optimal_paths"],
        "greedy_paths": report["greedy_paths"],
        "agree": agree,
        "unknown_treated_as_pass": report["unknown_treated_as_pass"],
        "adopted": "greedy_matches_exact" if agree else "none",
        "legacy_adopted": False,
        "linguistic": False,
        "approved": False,
        "triple_note": triple["note"],
        "triple_same_piece": triple["same_piece"],
        "triple_adopted": triple["adopted"],
    }
