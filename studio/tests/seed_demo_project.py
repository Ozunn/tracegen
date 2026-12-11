"""Popola progetto studio/data per collaudo GUI (backup hash; no CURRENT)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services import alias_service as AS
from studio.services import mix_service as MX
from studio.services import phrase_library as PL
from studio.services import quality_service as QS
from studio.services import split_service as SP
from studio.services.project_store import empty_project, load_project, project_path, save_project


def main() -> int:
    pp = project_path()
    backup = ROOT / "studio" / "out" / "project_backup_before_seed.json"
    backup.parent.mkdir(parents=True, exist_ok=True)
    meta = {"path": str(pp), "existed": pp.is_file()}
    if pp.is_file():
        backup.write_bytes(pp.read_bytes())
        meta["sha_before"] = hashlib.sha256(pp.read_bytes()).hexdigest().upper()
    save_project(empty_project())
    sample = ROOT / "studio" / "data" / "sample_phrases.txt"
    imp = PL.import_paths([str(sample)])
    AS.auto_draft_missing(120)
    # approva un sottoinsieme leggibile
    proj = load_project()
    for i, p in enumerate(proj["phrases"][:12]):
        a = (proj["aliases"].get(p["id"]) or {}).get("alias") or p.get("text") or ""
        AS.set_alias(p["id"], a, "APPROVATO_AUTORE")
    SP.rebuild_tokens(only_approved=False)
    MX.update_mix(n_pages=8, density=2, family_balance=50)
    feas = MX.preview_feasibility()
    snap = MX.build_snapshot(35) if feas.get("possible") else {"ok": False, "feasibility": feas}
    qual = QS.run_quality() if snap.get("ok") else {}
    meta.update(
        {
            "import": imp,
            "feasibility": feas,
            "snapshot": {k: snap.get(k) for k in ("ok", "snapshot_id", "pages_n", "status", "book_valid")},
            "quality": {
                "ok": qual.get("ok"),
                "book_machine_valid": qual.get("book_machine_valid"),
                "pass_machine": qual.get("pass_machine"),
                "fail": qual.get("fail"),
            },
            "backup": str(backup),
            "sha_after": hashlib.sha256(pp.read_bytes()).hexdigest().upper() if pp.is_file() else None,
            "CURRENT_UNCHANGED": True,
        }
    )
    out = ROOT / "studio" / "out" / "SEED_DEMO_035.json"
    out.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0 if snap.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
