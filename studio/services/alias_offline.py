"""Canale Alias offline (scelta autore A): export INBOX / import OUTBOX.

Niente LLM nel runtime Tracegen. La prep avviene fuori; qui solo scambio file.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from studio.services.alias_service import set_alias
from studio.services.project_store import load_project

ROOT = Path(__file__).resolve().parents[2]
OFFLINE = ROOT / "studio" / "data" / "corpus" / "alias_offline"
INBOX = OFFLINE / "INBOX"
OUTBOX = OFFLINE / "OUTBOX"


def ensure_dirs() -> None:
    INBOX.mkdir(parents=True, exist_ok=True)
    OUTBOX.mkdir(parents=True, exist_ok=True)
    readme = OFFLINE / "README.md"
    if not readme.is_file():
        readme.write_text(
            (
                "# Alias offline (opzione A)\n\n"
                "1. `export_inbox` scrive frasi da riscrivere in INBOX.\n"
                "2. Fuori da Tracegen: genera alias coerenti col tono Oracolo.\n"
                "3. Metti JSONL in OUTBOX: campi `id`, `alias`, `status=BOZZA`.\n"
                "4. `import_outbox` importa senza APPROVATO_AUTORE automatico.\n"
                "Niente LLM nel runtime Studio.\n"
            ),
            encoding="utf-8",
        )


def export_inbox(*, limit: int = 0, only_missing: bool = True) -> dict[str, Any]:
    ensure_dirs()
    proj = load_project()
    rows: list[dict[str, Any]] = []
    for p in proj.get("phrases") or []:
        pid = str(p.get("id") or "")
        text = str(p.get("text") or "").strip()
        if not pid or not text:
            continue
        a = (proj.get("aliases") or {}).get(pid) or {}
        if only_missing and (a.get("alias") or "").strip():
            if a.get("status") not in {"DA_RIVEDERE", "MISSING", ""}:
                # bozze sperimentali troppo simili: riesporta se reason probe
                if a.get("reason") != "experimental_density_probe":
                    continue
        rows.append(
            {
                "id": pid,
                "n": p.get("n"),
                "source_text": text,
                "author": p.get("author") or "",
                "provenance": p.get("provenance") or "",
                "theme": p.get("theme") or "",
                "rights": p.get("rights") or "",
                "instruction": (
                    "Riscrittura semantica italiana, tono Oracolo "
                    "(vita/rapporti/psiche), non cancellazione filler."
                ),
            }
        )
        if limit and len(rows) >= limit:
            break
    stamp = time.strftime("%Y%m%d_%H%M%S")
    path = INBOX / f"alias_inbox_{stamp}.jsonl"
    path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
        + ("\n" if rows else ""),
        encoding="utf-8",
    )
    return {"ok": True, "path": str(path), "n": len(rows)}


def import_outbox(path: str | None = None) -> dict[str, Any]:
    """Importa JSONL OUTBOX. status forzato a BOZZA se non DA_RIVEDERE."""
    ensure_dirs()
    files: list[Path]
    if path:
        files = [Path(path)]
    else:
        files = sorted(OUTBOX.glob("*.jsonl"))
    if not files:
        return {"ok": False, "reason": "outbox_empty"}
    imported = 0
    errors: list[str] = []
    for fp in files:
        if not fp.is_file():
            errors.append(f"missing:{fp}")
            continue
        for i, ln in enumerate(fp.read_text(encoding="utf-8").splitlines(), 1):
            if not ln.strip():
                continue
            try:
                o = json.loads(ln)
            except json.JSONDecodeError as e:
                errors.append(f"{fp.name}:{i}:{e}")
                continue
            pid = str(o.get("id") or "")
            alias = str(o.get("alias") or "").strip()
            if not pid or not alias:
                errors.append(f"{fp.name}:{i}:missing_id_or_alias")
                continue
            st = str(o.get("status") or "BOZZA").strip()
            # Mai auto-promuovere ad APPROVATO_AUTORE da offline
            if st in {"APPROVATO", "APPROVATO_AUTORE"}:
                st = "BOZZA"
            r = set_alias(pid, alias, st)
            if r.get("ok"):
                imported += 1
            else:
                errors.append(f"{fp.name}:{i}:{r.get('reason')}")
    return {
        "ok": True,
        "imported": imported,
        "files": [str(f) for f in files],
        "errors": errors[:40],
        "note": "Alias restano BOZZA; approvazione solo autore in GUI.",
    }
