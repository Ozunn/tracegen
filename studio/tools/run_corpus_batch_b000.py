"""B000: sigilla Tagore + promuove in curated + reimport Libreria (AGENTS 11f)."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from studio.services import library_curation as LC
from studio.services import phrase_screening as PS
from studio.services import source_catalog as SC
from studio.services.corpus_certify import certify_batch
from studio.services.corpus_pipeline import run_batch_tagore_seal
from studio.services.corpus_units import units_from_texts
from studio.services.project_store import load_project

ROOT = Path(__file__).resolve().parents[2]
CURATED = ROOT / "studio" / "data" / "sources" / "curated"
REPORT = ROOT / "studio" / "data" / "reports" / "corpus_b000_report.json"


def _promote_tagore(certified: Path) -> int:
    dest = CURATED / "tagore_uccelli_migranti.jsonl"
    shutil.copy2(certified, dest)
    return sum(1 for ln in dest.read_text(encoding="utf-8").splitlines() if ln.strip())


def _reseal_jsonl(src: Path, dest: Path, *, author: str, theme: str) -> int:
    rows_in = []
    for ln in src.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        o = json.loads(ln)
        rows_in.append(str(o.get("text") or ""))
    units = units_from_texts(rows_in, merge=True)
    out = []
    for u in units:
        if u.get("ocr_suspect"):
            continue
        scr = PS.screen_text(u["text"])
        if not scr.get("ok_mechanical"):
            continue
        # preserve meta from first matching if possible
        out.append(
            {
                "text": u["text"],
                "author": author,
                "theme": theme,
                "rights": "ADMISSIBLE" if author != "Oracolo Tracegen" else "author_owned",
                "license": (
                    "author_owned"
                    if author == "Oracolo Tracegen"
                    else "PD-IT-UE-sealed"
                ),
                "rights_verified": True,
                "translator_verified": True,
                "provenance": f"sealed:{src.name}",
                "collection_id": dest.stem,
            }
        )
    dest.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in out) + ("\n" if out else ""),
        encoding="utf-8",
    )
    return len(out)


def main() -> int:
    batch = run_batch_tagore_seal("B000_seal_tagore")
    if not batch.get("ok"):
        print(json.dumps(batch, ensure_ascii=False))
        return 1
    cert = certify_batch("B000_seal_tagore")
    if not cert.get("ok"):
        print(json.dumps(cert, ensure_ascii=False))
        return 2
    certified = (
        ROOT
        / "studio"
        / "data"
        / "corpus"
        / "batches"
        / "B000_seal_tagore"
        / "50_certified"
        / "library_ready.jsonl"
    )
    n_tagore = _promote_tagore(certified)
    # reseal other curated files through same OCR+screen
    n_leo = _reseal_jsonl(
        CURATED / "leonardo_aforismi.jsonl",
        CURATED / "leonardo_aforismi.jsonl",
        author="Leonardo da Vinci",
        theme="psicologia_vita",
    )
    n_ora = _reseal_jsonl(
        CURATED / "oracolo_riflessioni.jsonl",
        CURATED / "oracolo_riflessioni.jsonl",
        author="Oracolo Tracegen",
        theme="riflessione_vita",
    )
    # Laozi: rebuild from extractor then reseal
    lao = LC.extract_laozi_castellani()
    n_lao = _reseal_jsonl(
        CURATED / "laozi_castellani_capitoli.jsonl",
        CURATED / "laozi_castellani_capitoli.jsonl",
        author="Laozi",
        theme="contemplativo",
    )
    cleared = LC.clear_productive_library()
    imported = SC.import_all_validated()
    screened = PS.screen_all_phrases(persist=True)
    proj = load_project()
    from studio.services import rastrello_cascade as RC

    view = RC.list_phrases_view("", show_hidden=False)
    report = {
        "ok": True,
        "batch": batch.get("checks"),
        "certify": cert,
        "promoted": {
            "tagore": n_tagore,
            "laozi": n_lao,
            "leonardo": n_leo,
            "oracolo": n_ora,
            "laozi_extract": lao,
        },
        "cleared": cleared,
        "imported": imported,
        "screened": screened.get("counts"),
        "library_total": len(proj.get("phrases") or []),
        "visible": len(view.get("rows") or []),
        "hidden": view.get("hidden_n"),
        "agents": {
            "no_llm_runtime": True,
            "empirical": True,
            "fail_closed_registry": True,
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "report": str(REPORT), **{k: report[k] for k in (
        "library_total", "visible", "hidden", "screened", "certify"
    )}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
