"""Catena di prova su una copia temporanea. Non tocca la libreria viva ne' CURRENT."""
from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from studio.services import closure_models as CM
from studio.services.closed_corpus_parse import INPUT_DIR, load_txt_lines, validate_rows
from studio.services.pack_console import ingest_rows
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
    write_snapshot,
)
from studio.services.split_service import rebuild_tokens


def run_chain() -> dict[str, Any]:
    rows = CM.load_rows()
    check = validate_rows(rows, load_txt_lines(INPUT_DIR / "P001.txt"))
    if not check["ok"]:
        return {"ok": False, "reason": "preflight", "issues": check["issues"], "certified": False}
    tmp = Path(tempfile.mkdtemp(prefix="tg_closure_"))
    with temporary_data_dir(tmp):
        save_project(empty_project())
        added = ingest_rows("P001", rows, INPUT_DIR / "P001_symboli.csv")
        if not added.get("ok"):
            return {"ok": False, "reason": "ingest", "detail": added, "certified": False}
        rebuild_tokens()
        proj = load_project()
        tokens = [t for t in proj.get("tokens") or [] if isinstance(t, dict)]
        upos: dict[str, set[str]] = {}
        for tok in tokens:
            form = str(tok.get("form") or "")
            for role in tok.get("lmp_upos") or []:
                upos.setdefault(form, set()).add(str(role))
        measured = CM.measure(rows)
        pages = []
        for block in measured["blocks"]:
            for index, column in enumerate(block["domains"]):
                pages.append(
                    {
                        "forms": column,
                        "symbol": block["signature"][index],
                        "block_id": block["block_id"],
                        "mark": block["mark"],
                        "lmp_upos": {word: sorted(upos.get(word, [])) for word in column},
                    }
                )
        note = (
            "Esperimento di chiusura. La scheda porta solo la categoria osservata. "
            "Non toglie combinazioni che il gruppo visibile lascia comporre. Non certifica."
        )
        snap = write_snapshot(
            {
                "kind": "closure_experiment",
                "pages": pages,
                "book_valid": False,
                "note": note,
                "doors_used": ["morphology.upos"],
            }
        )
        proj = load_project()
        proj["snapshot_id"] = snap["snapshot_id"]
        proj["CERTIFIED_BOOK"] = False
        proj.setdefault("quality", {})["last_report"] = {
            "CERTIFIED_BOOK": False,
            "quality_gate": False,
            "kind": "closure_experiment",
            "doors_used": ["morphology.upos"],
            "combinations_removed": 0,
        }
        save_project(proj)
        rights = sorted({str(p.get("rights") or "") for p in proj.get("phrases") or []})
        token_forms = {str(t.get("form") or "").casefold() for t in tokens}
        removed_forms = [
            word
            for page in pages
            for word in page["forms"]
            if word.casefold() not in token_forms
        ]
        return {
            "ok": measured["ok"] and added["added"] == 1000 and not removed_forms,
            "certified": False,
            "current_touched": False,
            "definitive": False,
            "added": added["added"],
            "rights": rights,
            "tokens": len(tokens),
            "forms_with_upos": len(upos),
            "doors_used": ["morphology.upos"],
            "combinations_removed": len(removed_forms),
            "pages": len(pages),
            "snapshot_id": snap["snapshot_id"],
            "groups_closed": measured["groups_closed"],
            "plain": (
                f"Catena di prova, fuori dalla libreria vera. Frasi {added['added']}. "
                f"Token dopo Spezza: {len(tokens)}. "
                f"Forme con una categoria letta dalla scheda: {len(upos)}. "
                f"Pagine del modello C: {len(pages)}. Nessuna forma del gruppo e' stata tolta. "
                "Diritti non segnati come dell'autore. Non certificato."
            ),
        }
