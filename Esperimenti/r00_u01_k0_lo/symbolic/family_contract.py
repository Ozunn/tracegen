"""
Contratto famiglia multifamiglia — nessuna associazione globale simbolo↔POS.

family_id stabile; schema versionato; percorso simbolico distinto dai ruoli
linguistici. Famiglia sconosciuta/incompleta = UNKNOWN/BLOCKED, non PASS S00.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from symbolic import family_spec as FS

ROOT = Path(__file__).resolve().parent
FAM_DIR = ROOT / "families"


def validate_family(fam: dict[str, Any]) -> dict[str, Any]:
    errors = []
    if not fam.get("family_id"):
        errors.append("missing_family_id")
    if not fam.get("schema_version"):
        errors.append("missing_schema_version")
    path = fam.get("symbol_path") or []
    roles = fam.get("linguistic_roles") or {}
    lex = fam.get("lexica") or {}
    locks = fam.get("locks") or {}
    if not isinstance(path, list) or len(path) != 4:
        errors.append("symbol_path_need_4")
    for i, sym in enumerate(path):
        if sym not in roles:
            errors.append(f"missing_role_for_{sym}")
        if sym not in lex:
            errors.append(f"missing_lexicon_for_{sym}")
        if sym not in locks:
            errors.append(f"missing_lock_for_{sym}")
    if errors:
        return {"ok": False, "status": "BLOCKED", "errors": errors, "family_id": fam.get("family_id")}
    return {"ok": True, "status": "VALID", "family_id": fam["family_id"], "errors": []}


def family_to_verify_dict(fam: dict[str, Any]) -> dict[str, Any]:
    path = list(fam["symbol_path"])
    return {
        "family_id": fam["family_id"],
        "symbols": path,
        "lexica": {s: list(fam["lexica"].get(s) or []) for s in path},
        "lock": {s: dict(fam["locks"].get(s) or {}) for s in path},
        "role_specs": {s: dict(fam["linguistic_roles"].get(s) or {}) for s in path},
        "valence_frame": fam.get("valence_frame"),
        "path_label": fam.get("path_label"),
        "schema_name": fam.get("schema_name"),
        "locks_raw": {s: dict(fam["locks"].get(s) or {}) for s in path},
    }


def load_family(family_id: str) -> dict[str, Any]:
    path = FAM_DIR / f"{family_id}.json"
    if not path.is_file():
        return {
            "ok": False,
            "status": "UNKNOWN",
            "reason": "family_not_found",
            "family_id": family_id,
            "note": "nessun fallback silenzioso a S00",
        }
    fam = json.loads(path.read_text(encoding="utf-8"))
    v = validate_family(fam)
    if not v["ok"]:
        return {**v, "raw": fam}
    return {"ok": True, "status": "LOADED", "family": fam, "verify": family_to_verify_dict(fam)}


def list_families() -> list[str]:
    FAM_DIR.mkdir(parents=True, exist_ok=True)
    return sorted(p.stem for p in FAM_DIR.glob("*.json"))


def s00_as_family() -> dict[str, Any]:
    """Proiezione della fixture S00 nel contratto (regressione)."""
    return {
        "family_id": FS.FAMILY_ID,
        "schema_version": "1.0",
        "schema_name": FS.SCHEMA_NAME,
        "path_label": "A_square_triangle_rhombus_circle",
        "symbol_path": list(FS.SYMBOLS),
        "linguistic_roles": {
            "square": {
                "pos": "VER",
                "mood": "ind",
                "tense": "pres",
                "person": "2",
                "number": "s",
                "forbid_clitics": True,
                "label": "V.ind.pres.2s",
            },
            "triangle": {"pos": "ADV", "label": "ADV"},
            "rhombus": {
                "pos": "ADJ",
                "degree": "pos",
                "gender": "f",
                "number": "p",
                "label": "ADJ.pos.f.p",
            },
            "circle": {"pos": "NOUN-F", "number": "p", "label": "NOUN-F.p"},
        },
        "locks": {k: dict(v) for k, v in FS.LOCK.items()},
        "lexica": {k: list(v) for k, v in FS.LEXICA.items()},
        "valence_frame": {
            "slot": "square",
            "kind": "OD_FRAME",
            "rule_module": "valence_rules",
        },
        "evidence_provenance": "Morph-it 0.4.8; regole OD S01",
        "limits": ["qualita editoriale UNKNOWN", "copertura valenza parziale"],
    }


def ensure_builtin_families() -> None:
    FAM_DIR.mkdir(parents=True, exist_ok=True)
    s00 = s00_as_family()
    (FAM_DIR / f"{s00['family_id']}.json").write_text(
        json.dumps(s00, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    s02 = {
        "family_id": "S02_ADV_VFUT_ADJ_N",
        "schema_version": "1.0",
        "schema_name": "ADV + V.ind.fut.2s + ADJ.fp + NOUN.fp",
        "path_label": "B_square_rhombus_triangle_circle",
        "symbol_path": ["square", "rhombus", "triangle", "circle"],
        "linguistic_roles": {
            "square": {"pos": "ADV", "label": "ADV"},
            "rhombus": {
                "pos": "VER",
                "mood": "ind",
                "tense": "fut",
                "person": "2",
                "number": "s",
                "forbid_clitics": True,
                "label": "V.ind.fut.2s",
            },
            "triangle": {
                "pos": "ADJ",
                "degree": "pos",
                "gender": "f",
                "number": "p",
                "label": "ADJ.pos.f.p",
            },
            "circle": {"pos": "NOUN-F", "number": "p", "label": "NOUN-F.p"},
        },
        "locks": {
            "square": {
                "role": "ADV",
                "require_tag_substr": ["ADV"],
                "role_spec": {"pos": "ADV", "label": "ADV"},
                "disable_global_role_spec": True,
            },
            "rhombus": {
                "role": "V",
                "require_tag_substr": ["VER:ind+fut+2+s"],
                "role_spec": {
                    "pos": "VER",
                    "mood": "ind",
                    "tense": "fut",
                    "person": "2",
                    "number": "s",
                    "forbid_clitics": True,
                    "label": "V.ind.fut.2s",
                },
                "disable_global_role_spec": True,
            },
            "triangle": {
                "role": "ADJ",
                "require_tag_substr": ["ADJ:pos+f+p"],
                "role_spec": {
                    "pos": "ADJ",
                    "degree": "pos",
                    "gender": "f",
                    "number": "p",
                    "label": "ADJ.pos.f.p",
                },
                "disable_global_role_spec": True,
            },
            "circle": {
                "role": "NOUN",
                "require_tag_substr": ["NOUN-F:p"],
                "role_spec": {"pos": "NOUN-F", "number": "p", "label": "NOUN-F.p"},
                "disable_global_role_spec": True,
            },
        },
        "lexica": {
            "square": ["domani", "presto", "oggi"],
            "rhombus": ["scoprirai", "troverai", "vedrai"],
            "triangle": ["nuove", "diverse", "migliori"],
            "circle": ["occasioni", "possibilità", "prospettive"],
        },
        "valence_frame": {
            "slot": "rhombus",
            "kind": "FUTURE_OD_HEURISTIC",
            "rule_module": "valence_rules_s02",
            "note": "valenza sul verbo futuro (non sulla prima parola ADV)",
        },
        "evidence_provenance": "Morph-it; regole originali S02",
        "limits": [
            "schema distinto da S00",
            "qualita editoriale UNKNOWN",
            "non certificazione semantica",
        ],
    }
    (FAM_DIR / f"{s02['family_id']}.json").write_text(
        json.dumps(s02, ensure_ascii=False, indent=2), encoding="utf-8"
    )


ensure_builtin_families()
