"""D02-F: generazione controllata via GF (sostituzioni lessicali con accordi RGL)."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAB = ROOT.parent
LINGUA = LAB.parent / "r00_lingua"
GF = LINGUA / "gf" / "core" / "gf.exe"
RGL = LINGUA / "gf" / "rgl" / "gf-rgl-20260403" / "alltenses"
OUT = LAB / "results"


TREES = [
    (
        "tempo_cura_ferite",
        "UtterS (UseCl (PredNPVP (DetCN theSg_Det (UseN tempo_N)) (ComplV2 curare_V2 (DetCN thePl_Det (UseN ferita_N)))))",
    ),
    (
        "memoria_custodisce_ricordi",
        "UtterS (UseCl (PredNPVP (DetCN theSg_Det (UseN memoria_N)) (ComplV2 custodire_V2 (DetCN aPl_Det (UseN ricordo_N)))))",
    ),
    (
        "sogni_aprono_strade",
        "UtterS (UseCl (PredNPVP (DetCN thePl_Det (UseN sogno_N)) (ComplV2 aprire_V2 (DetCN aPl_Det (AdjCN (UseA nuovo_A) (UseN strada_N))))))",
    ),
    (
        "silenzio_cambia",
        "UtterS (UseCl (PredNPVP (DetCN theSg_Det (UseN silenzio_N)) (UseV cambiare_V)))",
    ),
    (
        "ogni_distanza_nasce",
        "UtterS (UseCl (PredNPVP (DetCN every_Det (UseN distanza_N)) (UseV nascere_V)))",
    ),
]


def main() -> int:
    OUT.mkdir(exist_ok=True)
    env = os.environ.copy()
    env["GF_LIB_PATH"] = str(RGL)
    pgf = ROOT / "TracegenGram.pgf"
    report = {"pgf": str(pgf), "exists": pgf.exists(), "generations": []}
    if not pgf.exists() or not GF.exists():
        report["blocker"] = "missing gf or pgf"
        (OUT / "GENERATION_CONTROLLED.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        return 2

    cmds = "\n".join([f"linearize {t}" for _, t in TREES] + [""])
    proc = subprocess.run(
        [str(GF), "--run", "TracegenGram.pgf"],
        input=cmds,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=90,
    )
    lines = [ln.strip() for ln in (proc.stdout or "").splitlines() if ln.strip()]
    for i, (name, tree) in enumerate(TREES):
        phrase = lines[i] if i < len(lines) else ""
        report["generations"].append(
            {
                "id": name,
                "abstract_tree": tree,
                "linearized": phrase,
                "note": "Dimostrazione grammaticale; NON aforisma editorialmente certificato",
            }
        )
    report["stdout_tail"] = (proc.stdout or "")[-1500:]
    report["disclaimer"] = (
        "G1 non risolve G2. Validita' sintattica != senso letterario. "
        "Niente pagine libro. Niente certificazione editoriale."
    )
    (OUT / "GENERATION_CONTROLLED.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"n": len(report["generations"]), "samples": [g["linearized"] for g in report["generations"]]}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
