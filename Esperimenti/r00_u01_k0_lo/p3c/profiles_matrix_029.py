"""Profili Morph-it delle forme operative + matrice continuazioni + singleton."""
from __future__ import annotations

import json
import sqlite3
from collections import defaultdict
from pathlib import Path

from p3c_core_029 import build_successors, continuation_sets, coverage_stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
CAND = ROOT / "p3c" / "candidates"
DB = ROOT / "p3c" / "data" / "morphit_048.sqlite"
EDITORIAL = ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl"
LEX = ROOT / "lexobj" / "data"


def load_sentences() -> list[tuple[str, ...]]:
    rows = []
    for line in EDITORIAL.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        fr = tuple(o.get("forms") or [])
        if len(fr) >= 3 and len(set(fr)) == len(fr):
            rows.append(fr)
    return rows


def morph_readings(form: str, con: sqlite3.Connection | None) -> list[dict]:
    if con is None:
        return []
    cur = con.execute(
        "SELECT lemma, tag FROM morph WHERE form = ? COLLATE NOCASE LIMIT 40",
        (form,),
    )
    return [{"lemma": a, "tag": b, "source": "morphit_048"} for a, b in cur.fetchall()]


def lex_hints(form: str) -> dict:
    """Letture contestuali da LexDB se presenti; non inventa completezza."""
    forms_path = LEX / "FORMS.jsonl"
    if not forms_path.exists():
        return {"status": "UNKNOWN", "readings": []}
    hits = []
    for line in forms_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        if (o.get("form") or "").casefold() == form.casefold():
            hits.append(o)
    if not hits:
        return {"status": "UNKNOWN", "readings": []}
    return {"status": "PARTIAL", "readings": hits[:10]}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    CAND.mkdir(parents=True, exist_ok=True)
    sentences = load_sentences()
    stats = coverage_stats(sentences)
    nxt, closed = build_successors(sentences)
    cont = continuation_sets(sentences)
    con = sqlite3.connect(str(DB)) if DB.exists() else None

    cards = []
    complete = 0
    for form in stats["forms"]:
        morph = morph_readings(form, con)
        lex = lex_hints(form)
        frame = "UNKNOWN"
        sense = "UNKNOWN"
        # se LexDB ha frame/sense, preserva tutte le letture (non solo la prima)
        frames = []
        senses = []
        for r in lex.get("readings") or []:
            if r.get("frame"):
                frames.append(r["frame"])
            if r.get("sense"):
                senses.append(r["sense"])
        if frames:
            frame = frames  # lista, non primo solo
        if senses:
            sense = senses
        policy = {"status": "NOT_RUN"}
        directions = sorted(nxt.get((form,), set()))
        card = {
            "form": form,
            "morph_readings": morph,
            "morph_n": len(morph),
            "morph_n_is_not_frequency": True,
            "contextual_readings": lex,
            "frame": frame,
            "senses": sense,
            "policy": policy,
            "combinatorial_directions": directions,
            "complete": bool(morph) and frame != "UNKNOWN" and sense != "UNKNOWN",
        }
        if card["complete"]:
            complete += 1
        cards.append(card)

    if con:
        con.close()

    (CAND / "PROFILES_EDITORIAL_029.jsonl").write_text(
        "\n".join(json.dumps(c, ensure_ascii=False) for c in cards) + "\n", encoding="utf-8"
    )

    matrix = []
    for pref, succs in sorted(nxt.items(), key=lambda x: (len(x[0]), x[0])):
        if pref in closed:
            continue
        matrix.append({
            "prefix": list(pref),
            "successors": sorted(succs),
            "n": len(succs),
            "singleton": len(succs) == 1,
        })
    (OUT / "PREFIX_SUCCESSOR_MATRIX_029.json").write_text(
        json.dumps(matrix, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # famiglie
    families = defaultdict(list)
    for s in sentences:
        if len(s) >= 3:
            families[tuple(s[:2])].append(s)

    fam_report = []
    for pref, members in families.items():
        succs = sorted({m[2] for m in members if len(m) > 2})
        fam_report.append({
            "prefix": list(pref),
            "members_n": len(members),
            "successors": succs,
            "meanings_n": len(members),
            "new_forms": sorted({w for m in members for w in m}),
        })

    summary = {
        "forms_operative_n": stats["D"],
        "profiles_n": len(cards),
        "profiles_complete_n": complete,
        "profiles_UNKNOWN_frame": sum(1 for c in cards if c["frame"] == "UNKNOWN"),
        "UNKNOWN_not_counted_as_complete": True,
        "continuation_sets_n": len(cont),
        "singletons": stats["S_singletons"],
        "S_n": stats["S_n"],
        "M_min_cover_heuristic": stats["M_min_cover_heuristic"],
        "open_prefixes_n": stats["open_prefixes_n"],
        "families_n": len(fam_report),
        "families_branching": sum(1 for f in fam_report if len(f["successors"]) >= 2),
        "families_sample": sorted(fam_report, key=lambda x: -len(x["successors"]))[:15],
        "catalog_source": "FORMULATIONS_EDITORIAL_029.jsonl",
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "PROFILES_MATRIX_SUMMARY_029.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (OUT / "SINGLETON_ANALYSIS_029.json").write_text(
        json.dumps({
            "singletons": stats["S_singletons"],
            "theorem": "C(s)={w} => w obbligatorio su ogni pagina compatibile",
            "M": stats["M_min_cover_heuristic"],
            "D": stats["D"],
        }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "D": stats["D"],
        "complete": complete,
        "singletons": len(stats["S_singletons"]),
        "M": stats["M_min_cover_heuristic"],
        "branching_families": summary["families_branching"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
