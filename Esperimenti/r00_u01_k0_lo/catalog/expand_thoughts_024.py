"""Crescita mirata patrimonio originale (append-only; non whitelist frasi)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUTH = ROOT / "expansion" / "AUTHORIAL_THOUGHTS.jsonl"
OUT = ROOT / "results"

NEW = [
    {
        "concept_id": "AUTH-16",
        "origin": "ORIGINAL",
        "interpretation": "POSSIBLE(CHANGE)",
        "editorial_intent": "tutto puo cambiare — modalita + cambiamento",
        "required_senses": ["cambia", "tutto"],
        "required_constructions": ["modal_or_nominal_future"],
        "status": "CANDIDATE",
        "note": "richiede famiglia modale; non generabile solo con IMP+ADV",
    },
    {
        "concept_id": "AUTH-17",
        "origin": "ORIGINAL",
        "interpretation": "NEW_POSSIBILITY",
        "editorial_intent": "una nuova possibilita",
        "required_senses": ["nuovo", "possibilita"],
        "required_constructions": ["enunciato_nominale"],
        "status": "CANDIDATE",
        "note": "forme nuovo/possibilita assenti dal frozen 14",
    },
    {
        "concept_id": "AUTH-18",
        "origin": "ORIGINAL",
        "interpretation": "LISTEN_REQUIRES_TIME",
        "editorial_intent": "ascoltare richiede tempo",
        "required_senses": ["ascolta", "tempo"],
        "required_constructions": ["predicato_con_obbligo"],
        "status": "CANDIDATE",
    },
    {
        "concept_id": "AUTH-19",
        "origin": "ORIGINAL",
        "interpretation": "OBSERVE_WITHOUT_JUDGE",
        "editorial_intent": "osserva senza giudicare",
        "required_senses": ["osserva", "giudicare"],
        "required_constructions": ["negazione_o_senza"],
        "status": "CANDIDATE",
        "note": "negazione/senza non in L frozen",
    },
    {
        "concept_id": "AUTH-20",
        "origin": "ORIGINAL",
        "interpretation": "MAYBE_NEED_PATIENCE",
        "editorial_intent": "forse serve pazienza",
        "required_senses": ["forse", "pazienza"],
        "required_constructions": ["modale_impersonale"],
        "status": "CANDIDATE",
    },
    {
        "concept_id": "AUTH-21",
        "origin": "ORIGINAL",
        "interpretation": "CAN_CHOOSE_AGAIN",
        "editorial_intent": "puoi scegliere ancora",
        "required_senses": ["ancora", "scegliere"],
        "required_constructions": ["modale_2s"],
        "status": "CANDIDATE",
    },
    {
        "concept_id": "AUTH-22",
        "origin": "ORIGINAL",
        "interpretation": "QUIET_INSIDE",
        "editorial_intent": "quiete dentro — overlap lessicale K0",
        "required_senses": ["quiete", "dentro"],
        "required_constructions": ["K0_or_nominal"],
        "status": "THEMATIC_OVERLAP",
        "note": "parole in L ma concetto non automaticamente rappresentato da permutazioni",
    },
    {
        "concept_id": "AUTH-23",
        "origin": "ORIGINAL",
        "interpretation": "BREATHE_HERE_NOW",
        "editorial_intent": "respira qui ora — cercabile in 019",
        "required_senses": ["respira", "qui", "ora"],
        "required_constructions": ["R_IMP_2ADV"],
        "status": "REPRESENTABLE_CANDIDATE",
    },
    {
        "concept_id": "AUTH-24",
        "origin": "ORIGINAL",
        "interpretation": "CHANGE_STILL_SOFTLY",
        "editorial_intent": "cambia ancora piano",
        "required_senses": ["cambia", "ancora", "piano"],
        "required_constructions": ["R_IMP_2ADV"],
        "status": "REPRESENTABLE_CANDIDATE",
    },
    {
        "concept_id": "AUTH-25",
        "origin": "ORIGINAL",
        "interpretation": "LISTEN_INSIDE_TODAY",
        "editorial_intent": "ascolta dentro oggi",
        "required_senses": ["ascolta", "dentro", "oggi"],
        "required_constructions": ["R_IMP_2ADV"],
        "status": "REPRESENTABLE_CANDIDATE",
    },
]


def main() -> int:
    AUTH.parent.mkdir(exist_ok=True)
    existing = []
    if AUTH.exists():
        existing = [json.loads(x) for x in AUTH.read_text(encoding="utf-8").splitlines() if x.strip()]
    have = {r.get("concept_id") for r in existing}
    added = 0
    with AUTH.open("a", encoding="utf-8") as fh:
        for row in NEW:
            if row["concept_id"] in have:
                continue
            full = {
                **row,
                "source_id": None,
                "CANDIDATE": True,
                "REPRESENTABLE": row["status"] == "REPRESENTABLE_CANDIDATE",
                "MODEL_VALIDATED": False,
                "G0_G3_FORMALLY_VALIDATED": False,
                "BOOK_REACHABLE": False,
                "EDITORIALLY_APPROVED": False,
                "evidence": ["authorial_lab_024"],
            }
            fh.write(json.dumps(full, ensure_ascii=False) + "\n")
            existing.append(full)
            added += 1
    build = ROOT / "catalog" / "build_thought_catalog.py"
    rc = 0
    if build.exists():
        rc = subprocess.call([sys.executable, str(build)], cwd=str(ROOT))
    report = {
        "added_authorial": added,
        "authorial_total": len(existing),
        "build_rc": rc,
        "path": str(AUTH),
        "note": "esempi prompt non inseriti come whitelist di superfici",
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "THOUGHT_EXPAND_024.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
