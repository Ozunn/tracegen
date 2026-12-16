"""Il renderer del supervisore resta fail-closed e non finge i font del master."""
from __future__ import annotations

import json
from pathlib import Path

from studio.services.oracle_24_render import LETTERS, render_families, font_report


def test_downloaded_fonts_are_not_the_pinned_binaries():
    report = font_report()
    assert report["files"]
    assert all(item["present"] for item in report["files"])
    assert report["pin_match"] is False


def test_empty_domain_is_refused(tmp_path: Path):
    families = [
        {"letter": letter, "banks": [[], ["una traccia"], ["un oggetto."]]}
        for letter in LETTERS
    ]
    src = tmp_path / "vuote.json"
    src.write_text(json.dumps(families), encoding="utf-8")
    done = render_families(src, tmp_path / "vuoto.pdf")
    assert done["ok"] is False
    assert done["pages"] == 0
    assert done["approved"] is False


def test_reference_reprint_is_one_hundred_pages_and_diagnostic(tmp_path: Path):
    from studio.services.oracle_24_render import PACKAGE

    src = PACKAGE / "reference" / "families.json"
    done = render_families(src, tmp_path / "ristampa.pdf")
    assert done["ok"] is True, done
    assert done["pages"] == 100
    assert done["status"] == "DIAGNOSTIC_NOT_EDITORIAL_APPROVAL"
    assert done["certified"] is False
    assert done["current"] is False
    assert done["font_pin_match"] is False
