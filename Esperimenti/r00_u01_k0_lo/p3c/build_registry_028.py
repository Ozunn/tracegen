"""Audit reale repository -> COMPONENT_REGISTRY.md/.json"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
EVER = REPO / "Evergreen"
OUT_JSON = EVER / "COMPONENT_REGISTRY.json"
OUT_MD = EVER / "COMPONENT_REGISTRY.md"

STATES = {
    "MISSING", "DOCUMENTED_ONLY", "DATA_AVAILABLE", "PROTOTYPE",
    "IMPLEMENTED", "TESTED_IN_DOMAIN", "VALIDATED", "BLOCKED", "HISTORICAL",
}


def exists(*parts: str) -> bool:
    return (REPO.joinpath(*parts)).exists()


def count_lines(rel: str) -> int | None:
    p = REPO / rel
    if not p.exists():
        return None
    if p.suffix == ".sqlite":
        return None
    try:
        return sum(1 for _ in p.open(encoding="utf-8", errors="replace") if _.strip())
    except OSError:
        return None


def comp(
    cid: str,
    desc: str,
    state: str,
    paths: list[str],
    *,
    version: str = "028",
    deps: list[str] | None = None,
    qty: dict | None = None,
    origin: str = "",
    license_: str = "progetto / vedi path",
    tests: list[str] | None = None,
    last_test: str = "",
    outcome: str = "",
    limits: str = "",
    missing: str = "",
    roadmap: str = "R00/U01",
) -> dict:
    assert state in STATES
    real = [p for p in paths if exists(*p.replace("\\", "/").split("/"))]
    return {
        "component_id": cid,
        "description": desc,
        "state": state if real or state in {"MISSING", "DOCUMENTED_ONLY", "BLOCKED", "HISTORICAL"} else "MISSING",
        "paths": paths,
        "paths_existing": real,
        "version": version,
        "dependencies": deps or [],
        "quantities": qty or {},
        "data_origin": origin,
        "licenses": license_,
        "tests": tests or [],
        "last_test": last_test,
        "outcome": outcome,
        "limits": limits,
        "missing_work": missing,
        "roadmap_ref": roadmap,
    }


def audit() -> list[dict]:
    morph_man = ROOT / "p3c" / "data" / "MORPHIT_MANIFEST.json"
    morph_q = {}
    if morph_man.exists():
        morph_q = json.loads(morph_man.read_text(encoding="utf-8"))
    rows = [
        comp("biblioteca_italiana", "Corpus/biblioteca fonti italiane", "DATA_AVAILABLE",
             ["Esperimenti/r00_d01_biblioteca"], origin="D01", limits="non e' LexDB"),
        comp("morphit_dictionary", "Morph-it! morfologico integrale", "DATA_AVAILABLE",
             ["Esperimenti/r00_lingua/.cache/current_version/morph-it_048.txt",
              "Esperimenti/r00_u01_k0_lo/p3c/data/morphit_048.sqlite",
              "Esperimenti/r00_u01_k0_lo/p3c/data/MORPHIT_MANIFEST.json"],
             qty={"rows": morph_q.get("rows"), "forms": morph_q.get("distinct_forms"),
                  "lemmas": morph_q.get("distinct_lemmas")},
             origin="Morph-it 048", license_="CC BY-SA 2.0 / note LGPL",
             limits="non semantica completa", missing="redistribuzione ZIP vietata se troppo grande"),
        comp("lexdb", "LexDB forme/letture/sensi/frame", "IMPLEMENTED",
             ["Esperimenti/r00_u01_k0_lo/lexobj/data"],
             qty={"FORMS": count_lines("Esperimenti/r00_u01_k0_lo/lexobj/data/FORMS.jsonl"),
                  "LEXEMES": count_lines("Esperimenti/r00_u01_k0_lo/lexobj/data/LEXEMES.jsonl"),
                  "READINGS": count_lines("Esperimenti/r00_u01_k0_lo/lexobj/data/READINGS.jsonl"),
                  "SENSES": count_lines("Esperimenti/r00_u01_k0_lo/lexobj/data/SENSES.jsonl"),
                  "FRAMES": count_lines("Esperimenti/r00_u01_k0_lo/lexobj/data/FRAMES.jsonl")},
             missing="scalare candidati 500-1000 con schede complete"),
        comp("candidates_p3c", "Parole candidate con schede", "PROTOTYPE",
             ["Esperimenti/r00_u01_k0_lo/p3c/candidates"], missing="profilazione progressiva"),
        comp("blacklist_policy", "Blacklist e restrizioni semantiche", "PROTOTYPE",
             ["Esperimenti/r00_u01_k0_lo/p3c/policy"], missing="test alterazione"),
        comp("thought_catalog_legacy", "Catalogo pensieri storico", "HISTORICAL",
             ["Esperimenti/r00_u01_k0_lo/catalog"],
             qty={"thoughts": count_lines("Esperimenti/r00_u01_k0_lo/catalog/THOUGHT_CATALOG.jsonl"),
                  "formulations": count_lines("Esperimenti/r00_u01_k0_lo/catalog/FORMULATIONS.jsonl")}),
        comp("thought_catalog_p3c", "Nuovo patrimonio pensieri P3C", "PROTOTYPE",
             ["Esperimenti/r00_u01_k0_lo/p3c/thoughts"]),
        comp("grammars_d02", "Laboratorio grammatica D02", "PROTOTYPE",
             ["Esperimenti/r00_d02_grammatica"]),
        comp("solvers_027", "Bench OR-Tools/Z3 storici", "HISTORICAL",
             ["Esperimenti/r00_u01_k0_lo/results/SOLVER_BENCH_027.json"],
             limits="wrapper/enum; non solutore nativo libro"),
        comp("cpsat_p3c", "Sintesi pagine CP-SAT P3C", "PROTOTYPE",
             ["Esperimenti/r00_u01_k0_lo/p3c/cpsat_book_028.py"]),
        comp("verifier_p3_global_027", "Verificatore BOOK_M4 globale", "TESTED_IN_DOMAIN",
             ["Esperimenti/r00_u01_k0_lo/mcheck/book_global_m4.py"],
             limits="UNKNOWN vs FALSE da correggere; P3 sospeso"),
        comp("verifier_p3c", "Verificatore indipendente P3C", "PROTOTYPE",
             ["Esperimenti/r00_u01_k0_lo/p3c/verify_p3c_028.py"]),
        comp("matrix_p3c", "PREFIX_SUCCESSOR_MATRIX", "PROTOTYPE",
             ["Esperimenti/r00_u01_k0_lo/p3c/matrix_p3c_028.py"]),
        comp("page_generator", "Generatore pagine / book bundles", "IMPLEMENTED",
             ["Esperimenti/r00_u01_k0_lo/architecture", "Esperimenti/r00_u01_k0_lo/book_studio/bundles"]),
        comp("gui_desktop", "Desktop Research Studio", "IMPLEMENTED",
             ["app", "Avvia_Tracegen.cmd"], tests=["app/tests"]),
        comp("book_studio", "Sezione Book Studio", "IMPLEMENTED",
             ["app/views/book_studio.py"]),
        comp("exports", "Esportazione tracce/JSON", "PROTOTYPE",
             ["app/views/book_studio.py"], missing="pipeline tipografica PDF"),
        comp("pilot_gpt_zip", "ZIP GPT prova_scelta_compatibile", "MISSING",
             ["Esperimenti/r00_u01_k0_lo/p3c/pilot/Tracegen_prova_scelta_compatibile.zip"],
             missing="fornire ZIP originale in p3c/pilot/"),
        comp("p3_universal_research", "Ricerca P3 universale 024-027", "HISTORICAL",
             ["Esperimenti/r00_u01_k0_lo/results", "Evergreen/BOOK_GLOBAL_SYNTHESIS_CONTRACT.md"]),
    ]
    return rows


def write(rows: list[dict]) -> None:
    payload = {
        "updated": str(date.today()),
        "mandate": "028_REV_B",
        "states_allowed": sorted(STATES),
        "components": rows,
        "note": "DOCUMENTED_ONLY != IMPLEMENTED",
    }
    EVER.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# COMPONENT REGISTRY — Tracegen",
        "",
        f"Aggiornato: {payload['updated']} (Prompt 028 REV.B).",
        "Obbligo: aggiornare a fine di ogni mandato futuro (vedi AGENTS.md).",
        "",
        "| id | stato | descrizione | paths esistenti | limiti |",
        "|---|---|---|---|---|",
    ]
    for c in rows:
        paths = "<br>".join(c["paths_existing"][:3]) or "(nessuno)"
        lines.append(
            f"| `{c['component_id']}` | **{c['state']}** | {c['description']} | {paths} | {c['limits']} |"
        )
    lines.append("")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    rows = audit()
    write(rows)
    print(json.dumps({
        "n": len(rows),
        "by_state": {s: sum(1 for c in rows if c["state"] == s) for s in sorted({c["state"] for c in rows})},
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
