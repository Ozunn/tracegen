"""Persistenza progetto Editorial Studio (atomica, no CURRENT). Path iniettabile per test."""
from __future__ import annotations

import hashlib
import json
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parents[1]
_DEFAULT_DATA = ROOT / "data"
_ctx: dict[str, Path] = {"data": _DEFAULT_DATA}


def data_dir() -> Path:
    return _ctx["data"]


def project_path() -> Path:
    return data_dir() / "project.json"


def snapshots_dir() -> Path:
    return data_dir() / "snapshots"


def set_data_dir(path: Path | None) -> None:
    _ctx["data"] = Path(path) if path else _DEFAULT_DATA


@contextmanager
def temporary_data_dir(path: Path) -> Iterator[Path]:
    prev = data_dir()
    set_data_dir(path)
    path.mkdir(parents=True, exist_ok=True)
    try:
        yield path
    finally:
        set_data_dir(prev)


def _sha_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest().upper()


def empty_project() -> dict[str, Any]:
    return {
        "schema": "tracegen_editorial_project_v1",
        "created": time.time(),
        "updated": time.time(),
        "phrases": [],
        "aliases": {},
        "tokens": [],
        "mix": {
            "n_pages": 12,
            "density": 2,
            "verb_bias": 25,
            "adv_bias": 25,
            "adj_bias": 25,
            "noun_bias": 25,
            "family_balance": 50,
            "locks": {},
        },
        "quality": {"annotations": [], "last_report": None},
        "vocabulary": {"blacklist": [], "whitelist": []},
        "ui_prefs": {},
        "snapshot_id": None,
        "pipeline": {
            "P1": "empty",
            "P2": "empty",
            "P3": "empty",
            "P4": "empty",
            "P5": "empty",
            "P6": "empty",
        },
        "experimental": True,
        "CERTIFIED_BOOK": False,
    }


def load_project() -> dict[str, Any]:
    data_dir().mkdir(parents=True, exist_ok=True)
    pp = project_path()
    if not pp.is_file():
        p = empty_project()
        save_project(p)
        return p
    return json.loads(pp.read_text(encoding="utf-8"))


def save_project(proj: dict[str, Any]) -> dict[str, Any]:
    data_dir().mkdir(parents=True, exist_ok=True)
    proj = dict(proj)
    proj["updated"] = time.time()
    pp = project_path()
    tmp = pp.with_suffix(".tmp")
    blob = json.dumps(proj, ensure_ascii=False, indent=2)
    tmp.write_text(blob, encoding="utf-8")
    tmp.replace(pp)
    return {"ok": True, "path": str(pp), "sha256": _sha_text(blob)}


def new_phrase_id() -> str:
    return "ph_" + uuid.uuid4().hex[:12]


def write_snapshot(payload: dict[str, Any]) -> dict[str, Any]:
    snap = snapshots_dir()
    snap.mkdir(parents=True, exist_ok=True)
    sid = "snap_" + time.strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6]
    path = snap / f"{sid}.json"
    body = {"snapshot_id": sid, "created": time.time(), "experimental": True, **payload}
    text = json.dumps(body, ensure_ascii=False, indent=2)
    path.write_text(text, encoding="utf-8")
    return {"ok": True, "snapshot_id": sid, "path": str(path), "sha256": _sha_text(text)}


def load_snapshot(snapshot_id: str) -> dict[str, Any] | None:
    path = snapshots_dir() / f"{snapshot_id}.json"
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
