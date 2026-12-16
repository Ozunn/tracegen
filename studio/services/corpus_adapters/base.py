"""Contratto adapter: qualsiasi fonte -> record grezzi uniformi."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class RawRecord:
    text: str
    source_id: str = ""
    author: str = ""
    title: str = ""
    genre: str = "aforisma"  # aforisma|citazione|capitolo_verso|prosa_riflessiva
    source_url: str = ""
    license: str = ""
    rights: str = ""
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        return d


@dataclass
class AdapterResult:
    ok: bool
    records: list[RawRecord]
    adapter: str
    reason: str = ""
    n_skipped: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "adapter": self.adapter,
            "reason": self.reason,
            "n": len(self.records),
            "n_skipped": self.n_skipped,
            "records": [r.to_dict() for r in self.records],
        }


GENRES = frozenset(
    {"aforisma", "citazione", "capitolo_verso", "prosa_riflessiva"}
)
