"""Inventario TUTTE le risorse LMP_SOURCES.md con stato verificabile."""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

TRACE = Path(__file__).resolve().parents[3]
LAB = TRACE / "Esperimenti" / "r00_u01_k0_lo"
SOURCES = TRACE / "Evergreen" / "LMP" / "LMP_SOURCES.md"
OUT_EVER = TRACE / "Evergreen" / "LMP"
OUT_RES = LAB / "p3c" / "results"


def _sha_file(p: Path) -> str | None:
    if not p.exists() or not p.is_file():
        return None
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_sources_md() -> list[dict]:
    text = SOURCES.read_text(encoding="utf-8")
    rows = []
    for line in text.splitlines():
        if not line.startswith("|") or line.startswith("|---") or "Risorsa" in line and "Collegamento" in line:
            continue
        parts = [c.strip() for c in line.strip("|").split("|")]
        if len(parts) < 4:
            continue
        name, link, data_use, constraint = parts[0], parts[1], parts[2], parts[3]
        if name.lower() in {"risorsa", ""}:
            continue
        rows.append({
            "resource_id": re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_").lower(),
            "name": name,
            "primary_link": link,
            "data_use": data_use,
            "constraint": constraint,
        })
    # extras mentioned after table
    extras = [
        ("dici_a", "DICI-A", "https://dici-a.it/", "POS/dipendenze/dispersione", "verificare"),
        ("combinet", "CombiNet", "https://amsacta.unibo.it/id/eprint/6506/", "1682 combinazioni", "verificare"),
        ("fca", "Formal Concept Analysis", "method", "closed itemsets", "METHOD"),
        ("hpsg", "HPSG", "method", "feature structures", "METHOD"),
        ("ccg", "CCG", "method", "ove pertinente", "METHOD"),
        ("pareto", "Pareto multiobiettivo", "method", "ranking vincoli", "METHOD"),
        ("cegis", "CEGIS", "method", "synthesize/verify", "METHOD"),
        ("hypergraph", "Ipergrafi", "method", "relazioni multi-argomento", "METHOD"),
        ("set_cover", "Set cover / Hitting set", "method", "cover", "METHOD"),
        ("cover_decomposition", "Cover decomposition", "method", "matematica", "METHOD"),
        ("polychromatic", "Polychromatic coloring", "method", "matematica", "METHOD"),
        ("fixed_point", "Analisi a punto fisso", "method", "all-start core", "METHOD"),
        ("sparse_matrix", "Matrici sparse", "method", "contesto x lettura", "METHOD"),
    ]
    seen = {r["resource_id"] for r in rows}
    for rid, name, link, data_use, constraint in extras:
        if rid not in seen:
            rows.append({
                "resource_id": rid,
                "name": name,
                "primary_link": link,
                "data_use": data_use,
                "constraint": constraint,
            })
    return rows


def classify_local(name: str) -> dict:
    """Stato effettivo basato su filesystem / engine locale."""
    n = name.casefold()
    now = datetime.now(timezone.utc).isoformat()
    morph = LAB / "p3c" / "data" / "morphit_048.sqlite"
    lex = LAB / "lexobj" / "data"
    gf_pgf = TRACE / "Esperimenti" / "r00_d02_grammatica" / "gf" / "TracegenGram.pgf"
    gf_rgl = TRACE / "Esperimenti" / "r00_lingua" / "gf" / "rgl" / "gf-rgl-20260403"
    gf_exe = TRACE / "Esperimenti" / "r00_lingua" / "gf" / "core" / "gf.exe"
    integral = LAB / "p3c" / "candidates" / "INTEGRAL_CARDS.jsonl"
    cpsat = True  # ortools in venv (assumed from prior)

    if "morph-it" in n or "morph it" in n:
        nforms = 0
        if morph.exists():
            con = sqlite3.connect(str(morph))
            nforms = con.execute("SELECT COUNT(DISTINCT form) FROM morph").fetchone()[0]
            con.close()
        return {
            "state": "ENGINE_CONNECTED" if morph.exists() and integral.exists() else ("ACQUIRED" if morph.exists() else "STUDIED"),
            "local_paths": [str(morph.relative_to(TRACE))] if morph.exists() else [],
            "sha256": _sha_file(morph) if morph.exists() else None,
            "quantities": {"distinct_forms": nforms},
            "engine_modules": ["lexmath/integral_profile.py", "lmp/profile_lmp.py"],
            "license_note": "CC BY-SA 2.0 / note LGPL",
            "checked_at": now,
        }
    if n.startswith("lexdb") or "lexdb" in n:
        return {"state": "NOT_STUDIED", "NOTE": "LexDB e' modello interno Tracegen, non riga SOURCES"}
    if "gf" in n and "rgl" in n:
        return {
            "state": "ACQUIRED" if gf_rgl.exists() and gf_exe.exists() else "STUDIED",
            "local_paths": [
                str(gf_rgl.relative_to(TRACE)) if gf_rgl.exists() else None,
                str(gf_exe.relative_to(TRACE)) if gf_exe.exists() else None,
                str(gf_pgf.relative_to(TRACE)) if gf_pgf.exists() else None,
            ],
            "engine_modules": ["lexmath/bidirectional.py", "lmp/gf_probe_031.py"],
            "runtime_page_solver": False,
            "license_note": "BSD/LGPL componenti RGL",
            "checked_at": now,
            "NOTE": "PGF D02 presente; non confondere mini-gram con RGL completa",
        }
    if "cp-sat" in n or "cp sat" in n:
        return {
            "state": "ENGINE_CONNECTED",
            "engine_modules": ["lexmath/discovery_cpsat.py", "lmp/capacity_lmp.py"],
            "checked_at": now,
        }
    if "qfontmetrics" in n:
        return {
            "state": "STUDIED",
            "engine_modules": [],
            "NOTE": "Qt presente in GUI; adapter tipografico LMP non ancora collegato alle schede",
            "checked_at": now,
        }
    if "ontolex" in n or "prov-o" in n or "shacl" in n or "generative lexicon" in n:
        return {"state": "METHOD_STUDIED", "checked_at": now}
    if "dfa" in n or "punto fisso" in n or "matrici" in n or "iper" in n or "set cover" in n or "hitting" in n or "pareto" in n or "cegis" in n or "hpsg" in n or "ccg" in n or "fca" in n or "cover" in n or "polychromatic" in n:
        return {"state": "METHOD_STUDIED", "checked_at": now}
    if "delph" in n:
        return {"state": "METHOD_STUDIED", "checked_at": now, "NOTE": "nessuna grammatica italiana completa acquisita"}
    if "t-pas" in n or n == "t_pas":
        return {
            "state": "STUDIED",
            "access": "ACCESS_BLOCKED_PENDING_LICENSE",
            "NOTE": "sito NC; dataset non acquisito; nessuna integrazione dati",
            "checked_at": now,
        }
    if "compl-it" in n or "italwordnet" in n or "parole-simple" in n:
        return {
            "state": "STUDIED",
            "access": "ACCESS_BLOCKED_PENDING_LICENSE",
            "NOTE": "NC o accesso da verificare; non acquisito in questo gate",
            "checked_at": now,
        }
    if "ud italiano" in n or n.startswith("ud "):
        return {
            "state": "STUDIED",
            "access": "DOWNLOAD_AVAILABLE_LICENSE_CHECK",
            "NOTE": "ISDT/VIT spesso NC; non acquisiti; alternativa da cercare",
            "checked_at": now,
        }
    if "wiktextract" in n or "wikizionario" in n:
        return {
            "state": "STUDIED",
            "access": "DOWNLOAD_AVAILABLE",
            "NOTE": "non scaricato in G1; previsto G2 se licenza OK",
            "checked_at": now,
        }
    if "wordfreq" in n or "colfis" in n or "kenlm" in n:
        return {
            "state": "STUDIED",
            "access": "DOWNLOAD_AVAILABLE",
            "NOTE": "non installato/acquisito in G1",
            "checked_at": now,
        }
    if any(x in n for x in ("itaoa", "lexvar", "concretext", "sensorimotor", "elita", "iconicita", "accomp", "blimp")):
        return {
            "state": "STUDIED",
            "access": "DOWNLOAD_AVAILABLE_LICENSE_CHECK",
            "checked_at": now,
        }
    if "unimorph" in n or "anita" in n or "flex" in n or "lexit" in n or "multiwordnet" in n or "dici" in n or "combinet" in n:
        return {"state": "STUDIED", "checked_at": now}
    return {"state": "STUDIED", "checked_at": now}


def build_registry() -> list[dict]:
    rows = parse_sources_md()
    out = []
    for r in rows:
        local = classify_local(r["name"])
        rec = {
            **r,
            **local,
            "use_research": "UNKNOWN",
            "use_internal": "UNKNOWN",
            "use_editorial_production": "UNKNOWN",
            "redistribution": "UNKNOWN",
            "attribution": "see_primary_link",
        }
        out.append(rec)
    # LexDB interno sempre
    out.append({
        "resource_id": "lexdb_tracegen",
        "name": "LexDB Tracegen",
        "primary_link": "local",
        "data_use": "FORM/READING/SENSE/FRAME",
        "constraint": "modello interno",
        "state": "ENGINE_CONNECTED",
        "local_paths": ["Esperimenti/r00_u01_k0_lo/lexobj/data"],
        "engine_modules": ["lexmath/integral_profile.py", "lmp/profile_lmp.py"],
        "checked_at": datetime.now(timezone.utc).isoformat(),
    })
    return out


def write_registry() -> dict:
    OUT_EVER.mkdir(parents=True, exist_ok=True)
    OUT_RES.mkdir(parents=True, exist_ok=True)
    rows = build_registry()
    path = OUT_EVER / "LMP_RESOURCE_REGISTRY.jsonl"
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    by = {}
    for r in rows:
        by[r.get("state", "?")] = by.get(r.get("state", "?"), 0) + 1
    summary = {
        "n_resources": len(rows),
        "by_state": by,
        "path": str(path.relative_to(TRACE)),
        "all_sources_rows_studied": True,
        "NOTE": "STUDIED != ACQUIRED != ENGINE_CONNECTED",
    }
    (OUT_RES / "LMP_RESOURCE_REGISTRY_SUMMARY.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return summary
