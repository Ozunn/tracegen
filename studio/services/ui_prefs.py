"""Preferenze UI persistenti fino a reset esplicito."""
from __future__ import annotations

from typing import Any

from studio.services.project_store import load_project, save_project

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


def defaults() -> dict[str, Any]:
    return json_clone(_DEFAULTS)


def json_clone(obj: Any) -> Any:
    import json

    return json.loads(json.dumps(obj))


def get_prefs() -> dict[str, Any]:
    proj = load_project()
    prefs = proj.get("ui_prefs")
    if not isinstance(prefs, dict):
        prefs = defaults()
        proj["ui_prefs"] = prefs
        save_project(proj)
    # merge chiavi mancanti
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
    if changed:
        proj["ui_prefs"] = prefs
        save_project(proj)
    return prefs


def update_prefs(patch: dict[str, Any]) -> dict[str, Any]:
    proj = load_project()
    prefs = get_prefs()
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(prefs.get(k), dict):
            prefs[k] = {**prefs[k], **v}
        else:
            prefs[k] = v
    proj["ui_prefs"] = prefs
    save_project(proj)
    return {"ok": True, "ui_prefs": prefs}


def reset_prefs() -> dict[str, Any]:
    proj = load_project()
    proj["ui_prefs"] = defaults()
    save_project(proj)
    return {"ok": True, "ui_prefs": proj["ui_prefs"], "reset": True}
