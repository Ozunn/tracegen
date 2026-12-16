"""La prova Stanza resta fuori dal programma e i conti restano quelli misurati."""
from __future__ import annotations

from studio.bridge_ops import pipeline_op
from studio.services.stanza_probe_report import report


def test_external_probe_is_not_adopted():
    found = report()
    assert found["ok"] is True
    assert found["prima"] == 1
    assert found["dopo"] == 4
    assert found["patched"] is False
    assert found["approved"] is False
    assert "Non e' stata adottata" in found["note"]
    assert "Non e' il libro" in found["note"]
    via_bridge = pipeline_op("stanza_probe_report", "{}")
    assert via_bridge["prima"] == found["prima"]
    assert via_bridge["dopo"] == found["dopo"]
    assert via_bridge["patched"] is False
