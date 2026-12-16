"""Generazione REALE via GF linearize di alberi astratti (non template f-string)."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GF_DIR = Path(__file__).resolve().parent
LINGUA = ROOT.parent / "r00_lingua"
GF = LINGUA / "gf" / "core" / "gf.exe"
RGL = LINGUA / "gf" / "rgl" / "gf-rgl-20260403" / "alltenses"
OUT = ROOT / "results_c"


def trees() -> list[tuple[str, str, str]]:
    """(generation_id, construction, abstract_tree)."""
    dets = ["theSg_Det", "thePl_Det", "every_Det", "aSg_Det"]
    nouns_sg = ["tempo_N", "silenzio_N", "memoria_N", "dubbio_N", "mondo_N", "quiete_N"]
    nouns_pl = ["ferita_N", "sogno_N", "strada_N", "ricordo_N", "parola_N"]
    v1 = ["cambiare_V", "nascere_V", "pesare_V"]
    v2 = ["curare_V2", "custodire_V2", "aprire_V2", "trasformare_V2", "nascondere_V2"]
    pols = ["PosPol", "NegPol"]
    rows = []
    n = 0
    for pol in pols:
        for d in ("theSg_Det", "every_Det"):
            for noun in nouns_sg:
                for v in v1:
                    n += 1
                    tree = (
                        f"UtterS (UseClPol {pol} (PredNPVP (DetCN {d} (UseN {noun})) (UseV {v})))"
                    )
                    rows.append((f"GF{n:04d}", "C1_NEG_OR_POS_V1" if pol == "NegPol" else "A_V1", tree))
        for d in ("theSg_Det", "thePl_Det"):
            for noun in (nouns_sg if d == "theSg_Det" else ["sogno_N", "ricordo_N"]):
                for v in v2:
                    for od, on in (("thePl_Det", "ferita_N"), ("aPl_Det", "strada_N"), ("theSg_Det", "paura_N")):
                        n += 1
                        tree = (
                            f"UtterS (UseClPol {pol} (PredNPVP (DetCN {d} (UseN {noun})) "
                            f"(ComplV2 {v} (DetCN {od} (UseN {on})))))"
                        )
                        rows.append((f"GF{n:04d}", "A_V2_POL", tree))
                        if n >= 400:
                            return rows
    return rows


def main() -> int:
    OUT.mkdir(exist_ok=True)
    env = os.environ.copy()
    env["GF_LIB_PATH"] = str(RGL)
    report = {"method": "GF_LINEARIZATION", "gf": str(GF), "pgf": None}
    if not GF.exists():
        report["status"] = "NOT_TESTED"
        report["reason"] = "gf_missing"
        (OUT / "GF_GENERATION_BATCH.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 2
    proc = subprocess.run(
        [str(GF), "-make", "-s", "TracegenGramIta.gf"],
        cwd=str(GF_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=120,
    )
    pgf = GF_DIR / "TracegenGram.pgf"
    report["compile_rc"] = proc.returncode
    report["pgf_exists"] = pgf.exists()
    if not pgf.exists():
        report["stderr"] = (proc.stderr or "")[-2000:]
        (OUT / "GF_GENERATION_BATCH.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        return 1
    report["pgf_sha256"] = hashlib.sha256(pgf.read_bytes()).hexdigest()
    report["pgf"] = str(pgf)
    batch = trees()
    # linearize in chunks
    results = []
    chunk = 40
    for i in range(0, len(batch), chunk):
        part = batch[i : i + chunk]
        cmds = "\n".join([f"linearize {t}" for _, _, t in part] + [""])
        p = subprocess.run(
            [str(GF), "--run", "TracegenGram.pgf"],
            input=cmds,
            cwd=str(GF_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=120,
        )
        lines = [ln.strip() for ln in (p.stdout or "").splitlines() if ln.strip()]
        for j, (gid, constr, tree) in enumerate(part):
            surf = lines[j] if j < len(lines) else ""
            results.append(
                {
                    "generation_id": gid,
                    "construction": constr,
                    "abstract_tree": tree,
                    "surface": surf,
                    "method": "GF_LINEARIZATION",
                    "pgf_sha256": report["pgf_sha256"],
                }
            )
    # unique surfaces
    uniq = {}
    for r in results:
        if r["surface"] and r["surface"] not in uniq:
            uniq[r["surface"]] = r
    report["n_trees"] = len(results)
    report["n_unique_surfaces"] = len(uniq)
    report["sample"] = list(uniq.keys())[:12]
    with (OUT / "GF_GENERATION_BATCH.jsonl").open("w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (OUT / "GF_GENERATION_BATCH.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("n_trees", "n_unique_surfaces", "pgf_sha256", "sample")}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
