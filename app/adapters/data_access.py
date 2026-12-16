"""Accesso ai dati reali (bundle, catalogo, LexDB, risultati)."""
from __future__ import annotations

import json
from pathlib import Path

from app.adapters.paths import (
    BUNDLES, CATALOG, EVERGREEN, LAB, LEXDATA, P3C_CANDIDATES, P3C_RESULTS,
    P3C_THOUGHTS, RESULTS, STUDIO,
)


def load_json(path: Path) -> dict | list | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def list_configs() -> list[dict]:
    idx = load_json(STUDIO / "catalog_index.json") or {"configs": []}
    out = []
    for c in idx.get("configs") or []:
        kind = classify_config(c)
        out.append({**c, "kind": kind})
    return out


def classify_config(c: dict) -> str:
    tags = set(c.get("tags") or [])
    cid = c.get("id") or ""
    claim = (c.get("claim") or "")
    if "p3c" in tags or claim == "P3C_CPSAT":
        return "P3C_COMPATIBLE_CHOICE"
    if "book_m4_false" in tags or claim == "BLOCK_SAT_ONLY_NOT_BOOK_M4":
        return "BLOCCHI_SAT_NON_M4_GLOBALE"
    if "printed_repeat" in tags or "historical" in tags:
        return "BASELINE_STORICA"
    if "k0" in tags or cid == "k0_s08":
        return "CONFIGURAZIONE_VERIFICATA_NEL_MODELLO"
    if "mixed" in tags or "diverse" in tags:
        return "LAYOUT_NON_CERTIFICATO"
    if "cap26" in tags:
        return "CONTROLLO_ASTRATTO"
    return "CANDIDATO_LINGUISTICO"


def load_bundle(rel: str) -> dict | None:
    p = STUDIO / rel
    if not p.exists():
        p = BUNDLES / Path(rel).name
    return load_json(p)


def thoughts_catalog() -> list[dict]:
    return load_jsonl(CATALOG / "THOUGHT_CATALOG.jsonl")


def formulations() -> list[dict]:
    return load_jsonl(CATALOG / "FORMULATIONS.jsonl")


def lex_rows(name: str) -> list[dict]:
    return load_jsonl(LEXDATA / name)


def product_snapshot() -> dict:
    """Stato concreto attuale del prodotto (non una scala di claim/versioni)."""
    th = p3c_thoughts()
    ed_sum = load_json(P3C_RESULTS / "THOUGHTS_EDITORIAL_SUMMARY_029.json") or {}
    scale = (load_json(P3C_RESULTS / "SCALE_ANALYSIS_029.json") or {}).get("editorial") or {}
    matrix = load_json(P3C_RESULTS / "PROFILES_MATRIX_SUMMARY_029.json") or {}
    repro = load_json(P3C_RESULTS / "REPRO_GPT_D40_029.json") or {}
    pilot = load_json(P3C_RESULTS / "IMPORT_ORIGINAL_PILOT_029.json") or {}
    pre = load_json(P3C_RESULTS / "PREFLIGHT_ALL_START_030REVB.json") or {}
    lab = load_json(P3C_RESULTS / "RUN_LAB_030REVB.json") or {}
    joint = load_json(P3C_RESULTS / "JOINT_ALLSTART_030REVB.json") or {}
    profiles = candidates_rows()
    complete = sum(1 for c in profiles if c.get("complete"))
    dens = scale.get("densities") or []
    book_40 = next((d for d in dens if d.get("density") == 40), {})
    book_60 = next((d for d in dens if d.get("density") == 60), {})
    book_80 = next((d for d in dens if d.get("density") == 80), {})
    configs = list_configs()
    primary = (joint.get("primary_target") or {})
    return {
        "strategy": "Scelta compatibile (P3C)",
        "p3_universal": "sospeso",
        "lock": False,
        "editorial_approved": False,
        "single_active_book": True,
        "all_start_requirement": True,
        "p3c_window_adopted": False,
        "thoughts_distinct": ed_sum.get("thought_texts_distinct") or len(th),
        "formulations_distinct": ed_sum.get("formulation_sequences_distinct") or pre.get("active_formulations_n"),
        "forms_active": lab.get("D") or matrix.get("forms_operative_n") or scale.get("D"),
        "profiles_n": len(profiles),
        "profiles_complete": matrix.get("profiles_complete_n", complete),
        "singletons_n": matrix.get("S_n") or scale.get("S"),
        "min_density_M": matrix.get("M_min_cover_heuristic") or scale.get("M"),
        "preflight_survivors": pre.get("survivors"),
        "preflight_match_gpt_zero": pre.get("match_gpt_zero") or lab.get("match_gpt_zero"),
        "joint_primary_status": primary.get("status"),
        "joint_primary_reason": primary.get("reason"),
        "pilot_pages": (pilot.get("pages_200") or {}).get("n"),
        "pilot_ok": (pilot.get("pages_200") or {}).get("PASS"),
        "combinatorial_pages_100x40": (repro.get("verification") or {}).get("ok"),
        "combinatorial_compatible": repro.get("compatible_enumerated"),
        "book_density_40": book_40.get("solver_status"),
        "book_density_60": book_60.get("solver_status"),
        "book_density_80": book_80.get("solver_status"),
        "engine": "p3c_catalog",
        "active_catalog": (
            "patrimonio editoriale corrente"
            if (P3C_THOUGHTS / "THOUGHTS_EDITORIAL_029.jsonl").exists()
            else "catalogo non ancora caricato"
        ),
        "book_studio_configs": len(configs),
        "p3c_bundles": len(configs),
        "target_book": "100-200 pagine dense e distinte",
        "next_gap": (
            "all-start: nucleo preflight vuoto sul catalogo 029 — servono formulazioni "
            "che iniziano con le parole oggi bloccanti (non adottare le finestre come contratto)"
            if pre.get("match_gpt_zero") or lab.get("match_gpt_zero")
            else (
                f"per densita 60 servono almeno M={scale.get('M') or matrix.get('M_min_cover_heuristic')} "
                f"forme per pagina"
            )
        ),
    }


def math_cards_rows() -> list[dict]:
    return load_jsonl(P3C_CANDIDATES / "MATH_CARDS_030REVB.jsonl")


def ling_cards_rows() -> list[dict]:
    return load_jsonl(P3C_CANDIDATES / "LING_CARDS_030REVB.jsonl")


def integral_cards_rows() -> list[dict]:
    return load_jsonl(P3C_CANDIDATES / "INTEGRAL_CARDS.jsonl")


def diagnosis_summary() -> dict:
    return load_json(P3C_RESULTS / "DIAGNOSIS_030REVB.json") or {}


def preflight_summary() -> dict:
    return load_json(P3C_RESULTS / "PREFLIGHT_ALL_START_030REVB.json") or {}


def completeness_metrics() -> dict:
    return load_json(P3C_RESULTS / "COMPLETENESS_METRICS_INTEGRAL.json") or {}


def discovery_summary() -> dict:
    return load_json(P3C_RESULTS / "DISCOVERY_CPSAT_INTEGRAL.json") or {}


def lmp_coverage() -> dict:
    from app.adapters.paths import EVERGREEN
    return load_json(EVERGREEN / "LMP" / "LMP_COVERAGE_REPORT.json") or load_json(
        P3C_RESULTS / "LMP_COVERAGE_REPORT.json"
    ) or {}


def lmp_sheets_summary() -> list[dict]:
    return load_jsonl(P3C_CANDIDATES / "LMP_SHEETS_SUMMARY.jsonl")



def status_summary() -> dict:
    snap = product_snapshot()
    lex = load_json(RESULTS / "LEXDB_IMP_ADV_024.json") or {}
    return {
        "roadmap": "R00 in corso — prodotto: Oracolo delle tracce",
        "lock": False,
        "strategy": snap["strategy"],
        "product": snap,
        "component_registry": load_json(EVERGREEN / "COMPONENT_REGISTRY.json"),
        "configs": snap["book_studio_configs"],
        "lexdb": (lex.get("ablation") or {}),
        "lab": str(LAB),
    }


def form_detail(surface: str) -> dict:
    forms = lex_rows("FORMS.jsonl")
    readings = lex_rows("READINGS.jsonl")
    senses = {s.get("sense_id"): s for s in lex_rows("SENSES.jsonl")}
    frames = {f.get("frame_id"): f for f in lex_rows("FRAMES.jsonl")}
    hit = next((f for f in forms if f.get("surface") == surface or f.get("form_id", "").endswith(surface)), None)
    if not hit:
        return {"surface": surface, "found": False}
    rs = [r for r in readings if r.get("form_id") == hit.get("form_id")]
    return {
        "surface": surface,
        "found": True,
        "form": hit,
        "readings": rs,
        "senses": [senses.get(sid) for r in rs for sid in (r.get("sense_ids") or []) if senses.get(sid)],
        "frames": [frames.get(fid) for r in rs for fid in (r.get("frame_ids") or []) if frames.get(fid)],
    }


def graph_summary() -> dict:
    return load_json(RESULTS / "COMPAT_GRAPH_024.json") or {}


def sources_rows() -> list[dict]:
    return load_jsonl(LAB / "fixtures" / "SOURCES_U01.jsonl")


def rules_rows() -> list[dict]:
    return lex_rows("RULES.jsonl")


def candidates_rows() -> list[dict]:
    editorial = load_jsonl(P3C_CANDIDATES / "PROFILES_EDITORIAL_029.jsonl")
    if editorial:
        return editorial
    return load_jsonl(P3C_CANDIDATES / "CANDIDATES_028.jsonl")


def p3c_thoughts() -> list[dict]:
    editorial = load_jsonl(P3C_THOUGHTS / "THOUGHTS_EDITORIAL_029.jsonl")
    if editorial:
        return editorial
    return load_jsonl(P3C_THOUGHTS / "THOUGHTS_P3C.jsonl")


def p3c_formulations_editorial() -> list[dict]:
    return load_jsonl(P3C_THOUGHTS / "FORMULATIONS_EDITORIAL_029.jsonl")


def registry_summary_lines() -> list[str]:
    reg = load_json(EVERGREEN / "COMPONENT_REGISTRY.json") or {}
    comps = reg.get("components") or []
    lines = [f"COMPONENT_REGISTRY aggiornato: {reg.get('updated')}", f"Componenti: {len(comps)}"]
    by = {}
    for c in comps:
        by[c.get("state")] = by.get(c.get("state"), 0) + 1
    for k in sorted(by):
        lines.append(f"  {k}: {by[k]}")
    for c in comps[:12]:
        lines.append(f"- {c.get('component_id')}: {c.get('state')}")
    if len(comps) > 12:
        lines.append(f"... +{len(comps) - 12} (vedi Evergreen/COMPONENT_REGISTRY.md)")
    return lines


def results_files() -> list[str]:
    if not RESULTS.exists():
        return []
    return sorted(p.name for p in RESULTS.glob("*.json"))
