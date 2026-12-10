"""Parsing sintattico reale del corpus pilota (GF probe + FG)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from verifier.g1_engine import verify

LINGUA = ROOT.parent / "r00_lingua"
GF = LINGUA / "gf" / "core" / "gf.exe"
RGL = LINGUA / "gf" / "rgl" / "gf-rgl-20260403" / "alltenses"
PGF = ROOT / "gf" / "TracegenGram.pgf"


def gf_parse(sentence: str) -> dict:
    if not GF.exists() or not PGF.exists():
        return {"status": "NOT_TESTED", "reason": "gf_missing"}
    env = os.environ.copy()
    env["GF_LIB_PATH"] = str(RGL)
    # solo frasi corte nel lessico GF
    cmd = f'parse -cat=Phrase "{sentence.casefold().rstrip(".")}"\n'
    try:
        p = subprocess.run(
            [str(GF), "--run", "TracegenGram.pgf"],
            input=cmd,
            cwd=str(ROOT / "gf"),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=30,
        )
    except Exception as e:
        return {"status": "TIMEOUT", "reason": str(e)}
    out = (p.stdout or "") + (p.stderr or "")
    if "parser failed" in out.lower() or "failed" in out.lower():
        return {"status": "NO_PARSE", "stdout": out[-500:]}
    if "UtterS" in out or "PredNPVP" in out or "u1" in out:
        return {"status": "PARSED", "stdout": out[-800:]}
    return {"status": "UNKNOWN", "stdout": out[-500:]}


def main() -> int:
    pilot = ROOT / "corpus" / "PILOT_LITERARY.jsonl"
    rows = []
    if pilot.exists():
        for line in pilot.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            text = rec.get("text_it") or ""
            # unita' intera: se troppo lunga, segnala
            g1 = verify(text)
            # prova anche prima clausola grezza (non inventare alberi)
            first = text.split(".")[0].strip()
            gf = gf_parse(first) if len(first.split()) <= 12 else {"status": "SKIPPED_LONG"}
            rows.append(
                {
                    "record_id": rec.get("record_id"),
                    "source_id": rec.get("source_id"),
                    "n_words": len(text.split()),
                    "g1_status": g1["status"],
                    "g1_reason": g1.get("reason"),
                    "unanalyzed": g1.get("unanalyzed_words"),
                    "gf_first_clause": gf,
                    "structure_status": (
                        "FULL_FG" if g1["status"] == "PASS"
                        else ("FAIL_IN_DOMAIN" if g1["status"] == "FAIL" else "UNSUPPORTED_OR_OOD")
                    ),
                }
            )
    summary = {
        "n": len(rows),
        "g1_pass": sum(1 for r in rows if r["g1_status"] == "PASS"),
        "g1_fail": sum(1 for r in rows if r["g1_status"] == "FAIL"),
        "g1_ood": sum(1 for r in rows if r["g1_status"] == "OUT_OF_DOMAIN"),
        "g1_unknown": sum(1 for r in rows if r["g1_status"] == "UNKNOWN"),
        "gf_parsed": sum(1 for r in rows if (r.get("gf_first_clause") or {}).get("status") == "PARSED"),
        "note": "Copertura sintattica Level A sul testo intero; letterario spesso OOD/costruzioni mancanti",
    }
    out = ROOT / "results_b"
    out.mkdir(exist_ok=True)
    with (out / "PILOT_SYNTAX.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / "PILOT_SYNTAX_SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
