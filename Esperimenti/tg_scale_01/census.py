"""Funnel dell'intero patrimonio locale. Non approva e non importa."""
from __future__ import annotations

import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Esperimenti" / "tg_scale_01" / "evidence"


def _canon(text: str) -> str:
    folded = unicodedata.normalize("NFC", text).casefold().replace("’", "'")
    return " ".join(folded.split())


def _read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _step(name: str, incoming: int, outgoing: int, cause: str, recover: str) -> dict:
    dropped = incoming - outgoing
    ratio = round(100 * outgoing / incoming, 2) if incoming else None
    return {
        "step": name,
        "input": incoming,
        "output": outgoing,
        "dropped": dropped,
        "yield_percent": ratio,
        "cause": cause,
        "recoverable": recover,
    }


def main() -> None:
    import sys
    sys.path.insert(0, str(ROOT))
    from studio.services.oracle_24_render import PACKAGE
    from studio.services.oracle_24_reference import reference_measure

    project_path = ROOT / "studio" / "data" / "project.json"
    live_sha = hashlib.sha256(project_path.read_bytes()).hexdigest()
    proj = json.loads(project_path.read_text(encoding="utf-8"))
    phrases = [row for row in proj.get("phrases") or [] if isinstance(row, dict)]
    texts = [_canon(str(row.get("text") or "")) for row in phrases]
    distinct = len(set(texts))
    by_status = Counter(str(row.get("status")) for row in phrases)
    staging = [row for row in phrases if row.get("staging_lot") == "alias_b001_01"]
    imported = [row for row in phrases if row.get("status") == "imported"]
    verified = [row for row in phrases if row.get("rights_verified") is True]
    declared = [
        row for row in phrases
        if row.get("rights") == "SOURCE_DECLARED_ADMISSIBLE_RECHECK_REQUIRED"
    ]
    recomposed = []
    for row in staging:
        parts = row.get("parts_proposal")
        if isinstance(parts, list) and len(parts) == 3 and " ".join(str(p) for p in parts) == row.get("text"):
            recomposed.append(row)
    aliases = proj.get("aliases") or {}
    alias_status = Counter()
    if isinstance(aliases, dict):
        for item in aliases.values():
            if isinstance(item, dict):
                alias_status[str(item.get("status"))] += 1
    seeds = _read_jsonl(PACKAGE / "editoriale" / "seed_anchors.jsonl")
    reserve = _read_jsonl(ROOT / "Esperimenti" / "alias_b001_02" / "data" / "alias_output.jsonl")
    seed_text = {_canon(str(row.get("text") or "")) for row in seeds}
    reserve_text = {_canon(str(row.get("text") or row.get("alias") or "")) for row in reserve}
    stage_text = {_canon(str(row.get("text") or "")) for row in staging}
    library_text = set(texts)
    reference = reference_measure()
    funnel = [
        _step("pensieri", len(phrases), len(phrases), "tutte le schede della Libreria", "nessuno scarto"),
        _step("testi_distinti", len(phrases), distinct, "stesso testo ripetuto", "tenere una scheda"),
        _step("diritti_verificati", len(phrases), len(verified), "rights_verified vero", "verifica umana dei diritti"),
        _step("staging_b001_01", len(phrases), len(staging), "solo il lotto vivo alias_b001_01", "non sono il resto della Libreria"),
        _step("tagli_che_ricompongono", len(staging), len(recomposed), "parts_proposal di tre pezzi uguale al testo", "taglio alternativo"),
        _step("ammessi_al_libro", len(phrases), 0, "nessuna decisione umana e nessun permesso di stampa", "decisione dell'autore, non un automatismo"),
    ]
    report = {
        "live_project_sha256": live_sha,
        "phrases": len(phrases),
        "distinct_texts": distinct,
        "status": dict(by_status),
        "rights_verified_true": len(verified),
        "rights_declared_recheck": len(declared),
        "staging_122": len(staging),
        "imported_rest": len(imported),
        "recomposed_staging": len(recomposed),
        "aliases": len(aliases) if isinstance(aliases, dict) else None,
        "alias_status": dict(alias_status),
        "tokens": len(proj.get("tokens") or []),
        "vocabulary_blacklist": len((proj.get("vocabulary") or {}).get("blacklist") or []),
        "exclusion_registry": len(proj.get("exclusion_registry") or []),
        "seeds": len(seeds),
        "reserve_42_rows": len(reserve),
        "overlap": {
            "seeds_in_library_texts": len(seed_text & library_text),
            "reserve_in_library_texts": len(reserve_text & library_text),
            "reserve_in_staging_texts": len(reserve_text & stage_text),
            "seeds_in_staging_texts": len(seed_text & stage_text),
            "note": "Questi insiemi si sovrappongono. Non vanno sommati.",
        },
        "admitted": 0,
        "funnel": funnel,
        "reference_not_adopted": {
            "paths": reference.get("paths"),
            "distinct_forms": reference.get("distinct_forms"),
            "forms_mean": reference.get("forms_mean"),
            "adopted": reference.get("adopted"),
        },
        "not_measured": [
            "frammenti eleggibili per contratto sull'intera Libreria: le 1951 schede importate non hanno un taglio in tre pezzi",
            "candidati grammaticalmente profilati fuori dai 122: il campo formal_status non c'e' sulle schede importate",
        ],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "funnel.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "phrases": report["phrases"],
        "distinct": distinct,
        "staging": len(staging),
        "seeds": len(seeds),
        "reserve": len(reserve),
        "overlap_seeds": report["overlap"]["seeds_in_library_texts"],
        "reference_paths": reference.get("paths"),
        "live": live_sha[:16],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
