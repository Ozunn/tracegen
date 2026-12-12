"""Preferenze UI persistenti fino a reset esplicito.

Radice performance: NON riscrivere project.json (~40MB) a ogni click.
Le prefs vivono in data/ui_prefs.json (file piccolo). Migrazione una tantum
da project.json se il sidecar manca.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studio.services.project_store import data_dir, load_project, save_project

_DEFAULTS: dict[str, Any] = {
    "station": 0,
    "library": {"search": "", "selected_id": "", "source_filter": ""},
    "alias": {"search": "", "selected_id": ""},
    "split": {"only_approved": False, "experimental": False, "role": "", "query": ""},
    "vocab": {"search": "", "role": "", "selected_form": "", "list_tab": "all"},
    "mix": {},
    "quality": {"filter_family": "ALL", "filter_status": "ALL"},
    "book": {"spread": 0, "zoom": 1.0},
}

_mem: dict[str, Any] = {"prefs": None, "mtime_ns": -1, "path": ""}


def defaults() -> dict[str, Any]:
    return json_clone(_DEFAULTS)


def json_clone(obj: Any) -> Any:
    return json.loads(json.dumps(obj))


def prefs_path() -> Path:
    return data_dir() / "ui_prefs.json"


def clear_prefs_cache() -> None:
    _mem["prefs"] = None
    _mem["mtime_ns"] = -1
    _mem["path"] = ""


def _merge_defaults(prefs: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    base = defaults()
    changed = False
    for k, v in base.items():
        if k not in prefs:
            prefs[k] = json_clone(v)
            changed = True
        elif isinstance(v, dict) and isinstance(prefs.get(k), dict):
            for sk, sv in v.items():
                if sk not in prefs[k]:
                    prefs[k][sk] = json_clone(sv)
                    changed = True
    return prefs, changed


def _write_sidecar(prefs: dict[str, Any]) -> None:
    data_dir().mkdir(parents=True, exist_ok=True)
    pp = prefs_path()
    tmp = pp.with_suffix(".tmp")
    blob = json.dumps(prefs, ensure_ascii=False, indent=2)
    tmp.write_text(blob, encoding="utf-8")
    tmp.replace(pp)
    key = str(pp.resolve())
    _mem["path"] = key
    _mem["mtime_ns"] = pp.stat().st_mtime_ns
    _mem["prefs"] = prefs


def _load_sidecar() -> dict[str, Any] | None:
    pp = prefs_path()
    if not pp.is_file():
        return None
    mtime_ns = pp.stat().st_mtime_ns
    key = str(pp.resolve())
    if (
        _mem["prefs"] is not None
        and _mem["path"] == key
        and _mem["mtime_ns"] == mtime_ns
    ):
        return _mem["prefs"]
    prefs = json.loads(pp.read_text(encoding="utf-8"))
    if not isinstance(prefs, dict):
        return None
    _mem["path"] = key
    _mem["mtime_ns"] = mtime_ns
    _mem["prefs"] = prefs
    return prefs


def get_prefs() -> dict[str, Any]:
    prefs = _load_sidecar()
    if prefs is None:
        # Migrazione una tantum da project.json (senza riscrivere il progetto)
        proj = load_project()
        raw = proj.get("ui_prefs")
        prefs = raw if isinstance(raw, dict) else defaults()
        prefs, _ = _merge_defaults(prefs)
        _write_sidecar(prefs)
        return prefs
    prefs, changed = _merge_defaults(prefs)
    if changed:
        _write_sidecar(prefs)
    return prefs


def update_prefs(patch: dict[str, Any]) -> dict[str, Any]:
    prefs = get_prefs()
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(prefs.get(k), dict):
            prefs[k] = {**prefs[k], **v}
        else:
            prefs[k] = v
    _write_sidecar(prefs)
    return {"ok": True, "ui_prefs": prefs}


def reset_prefs() -> dict[str, Any]:
    prefs = defaults()
    _write_sidecar(prefs)
    # Specchio opzionale nel progetto solo al reset esplicito
    try:
        proj = load_project()
        proj["ui_prefs"] = prefs
        save_project(proj)
    except Exception:  # noqa: BLE001
        pass
    return {"ok": True, "ui_prefs": prefs, "reset": True}
