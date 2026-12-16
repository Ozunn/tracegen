"""P2 — alias semplificati (no LLM runtime; regole conservative + batch)."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

from studio.services.project_store import load_project, save_project

# Solo intensificatori / ridondanze: NON togliere avverbi di contenuto
# (sempre/lentamente/oggi/…) che alimentano il pool ADV del Mix.
_FILLERS = re.compile(
    r"\b(molto|veramente|davvero|proprio|semplicemente|praticamente|"
    r"assolutamente|completamente|totalmente|certamente|pienamente)\b",
    re.I,
)
_DET = re.compile(
    r"\b(il|lo|la|i|gli|le|un|uno|una|dei|degli|delle|del|dello|della|"
    r"al|allo|alla|ai|agli|alle|dal|dallo|dalla|dai|dagli|dalle|"
    r"nel|nello|nella|nei|negli|nelle|sul|sullo|sulla|sui|sugli|sulle)\b",
    re.I,
)
_CONJ = re.compile(r"\b(e|ed|o|od|ma|che|di|a|da|in|con|su|per|tra|fra)\b", re.I)


def _similarity(a: str, b: str) -> float:
    ta = set((a or "").lower().split())
    tb = set((b or "").lower().split())
    if not ta or not tb:
        return 1.0
    return len(ta & tb) / max(len(ta | tb), 1)


def legacy_deletion_preview(text: str) -> dict[str, Any]:
    """Solo diagnostica G3: mostra cosa faceva la vecchia cancellazione filler.
    Non e' riscrittura semantica e non deve alimentare produzione.
    """
    t = (text or "").strip()
    if not t:
        return {"alias": "", "status": "DA_RIVEDERE", "reason": "empty"}
    words = t.split()
    simplified = _FILLERS.sub(" ", t)
    simplified = _DET.sub(" ", simplified)
    simplified = re.sub(r"\s{2,}", " ", simplified).strip(" ,;.")
    toks = [w for w in simplified.split() if w and not _CONJ.fullmatch(w)]
    if len(toks) > 5:
        mid = toks[len(toks) // 2]
        toks = [toks[0], mid, toks[-2], toks[-1]] if len(toks) > 3 else toks[:4]
        toks = list(dict.fromkeys(toks))[:5]
    if len(toks) < 3:
        base = [w for w in words if not _FILLERS.fullmatch(w)]
        toks = base[:4] if len(base) >= 3 else words[:4]
    alias = " ".join(toks).strip(" ,;.")
    return {
        "alias": alias,
        "status": "DA_RIVEDERE",
        "reason": "legacy_deletion_not_semantic",
        "too_similar": _similarity(t, alias) >= 0.85,
        "not_certified": True,
        "forbidden_as_rewrite": True,
    }


def conservative_simplify(text: str) -> dict[str, Any]:
    """G3 mandato 036: non produrre alias per cancellazione di parole.
    Richiede edit manuale o batch import/export da agente di preparazione.
    """
    t = (text or "").strip()
    if not t:
        return {"alias": "", "status": "DA_RIVEDERE", "reason": "empty"}
    preview = legacy_deletion_preview(t)
    return {
        "alias": "",
        "status": "DA_RIVEDERE",
        "reason": "semantic_rewrite_required",
        "too_similar": False,
        "not_certified": True,
        "note": (
            "La cancellazione di articoli/filler non e' riscrittura semantica. "
            "Usa modifica manuale o export/import batch (ID+versione)."
        ),
        "legacy_deletion_preview": preview.get("alias") or "",
        "source_text": t,
    }


_ALIAS_STATUS = frozenset(
    {
        "BOZZA",
        "DA_RIVEDERE",
        "DA_REVISIONARE",
        "APPROVATO",
        "APPROVATO_AUTORE",
        "RIFIUTATO",
        "UNKNOWN",
    }
)


def set_alias(
    phrase_id: str,
    alias: str,
    status: str = "BOZZA",
    *,
    locked: bool | None = None,
) -> dict[str, Any]:
    proj = load_project()
    ids = {p["id"] for p in proj["phrases"]}
    if phrase_id not in ids:
        return {"ok": False, "reason": "phrase_not_found"}
    st = (status or "BOZZA").strip()
    if st not in _ALIAS_STATUS:
        return {
            "ok": False,
            "reason": "status_invalid",
            "allowed": sorted(_ALIAS_STATUS),
            "got": st,
        }
    prev = dict(proj["aliases"].get(phrase_id) or {})
    text = next((p.get("text") or "" for p in proj["phrases"] if p["id"] == phrase_id), "")
    alias_s = (alias or "").strip()
    sim = _similarity(text, alias_s) if alias_s else 1.0
    too_similar = bool(alias_s) and (sim >= 0.85 or alias_s.lower() == text.lower())
    lock_v = bool(prev.get("locked")) if locked is None else bool(locked)
    proj["aliases"][phrase_id] = {
        "phrase_id": phrase_id,
        "alias": alias_s,
        "status": st,
        "locked": lock_v,
        "too_similar": too_similar,
        "similarity": round(sim, 3),
        "not_certified": st not in {"APPROVATO_AUTORE", "APPROVATO"},
    }
    n_ok = sum(1 for a in proj["aliases"].values() if a.get("alias") or a.get("locked"))
    proj["pipeline"]["P2"] = "ready" if n_ok else "empty"
    proj["tokens"] = [t for t in proj.get("tokens") or [] if t.get("phrase_id") != phrase_id]
    if proj.get("snapshot_id"):
        proj["snapshot_id"] = None
        proj["pipeline"]["P4"] = "stale"
        proj["pipeline"]["P5"] = "stale"
    save_project(proj)
    return {"ok": True, "alias": proj["aliases"][phrase_id]}


def set_locked(phrase_id: str, locked: bool) -> dict[str, Any]:
    """Lucchetto: non rigenerare; se locked senza alias, usa il testo originale nelle fasi successive."""
    proj = load_project()
    phrase = next((p for p in proj["phrases"] if p["id"] == phrase_id), None)
    if not phrase:
        return {"ok": False, "reason": "phrase_not_found"}
    prev = dict(proj["aliases"].get(phrase_id) or {})
    alias = (prev.get("alias") or "").strip()
    if locked and not alias:
        alias = (phrase.get("text") or "").strip()
        prev["status"] = prev.get("status") or "APPROVATO_AUTORE"
        prev["too_similar"] = True
        prev["note"] = "locked_original"
    prev.update(
        {
            "phrase_id": phrase_id,
            "alias": alias,
            "locked": bool(locked),
            "similarity": _similarity(phrase.get("text") or "", alias) if alias else 1.0,
            "too_similar": bool(alias)
            and _similarity(phrase.get("text") or "", alias) >= 0.85,
            "not_certified": (prev.get("status") or "")
            not in {"APPROVATO_AUTORE", "APPROVATO"},
        }
    )
    if "status" not in prev or not prev.get("status"):
        prev["status"] = "DA_RIVEDERE"
    proj["aliases"][phrase_id] = prev
    save_project(proj)
    return {"ok": True, "alias": prev}


def auto_draft_missing(limit: int = 50, *, refresh_similar: bool = True) -> dict[str, Any]:
    proj = load_project()
    done = 0
    review = 0
    skipped_lock = 0
    skipped_similar = 0
    for p in proj["phrases"]:
        if done >= limit:
            break
        pid = p["id"]
        prev = proj["aliases"].get(pid) or {}
        if prev.get("locked"):
            skipped_lock += 1
            continue
        prev_alias = (prev.get("alias") or "").strip()
        if prev_alias and not refresh_similar:
            continue
        if prev_alias and refresh_similar:
            sim = _similarity(p.get("text") or "", prev_alias)
            if sim < 0.85 and prev.get("status") not in {"DA_RIVEDERE", "MISSING"}:
                continue
        r = conservative_simplify(p.get("text") or "")
        if r.get("too_similar"):
            skipped_similar += 1
            proj["aliases"][pid] = {
                "phrase_id": pid,
                "alias": "",
                "status": "DA_RIVEDERE",
                "reason": r.get("reason"),
                "too_similar": True,
                "similarity": r.get("similarity"),
                "locked": False,
                "not_certified": True,
                "note": r.get("note"),
            }
            review += 1
            done += 1
            continue
        proj["aliases"][pid] = {
            "phrase_id": pid,
            "alias": r.get("alias") or "",
            "status": r.get("status") or "DA_RIVEDERE",
            "reason": r.get("reason"),
            "too_similar": False,
            "similarity": r.get("similarity"),
            "locked": False,
            "not_certified": True,
        }
        done += 1
        if r.get("status") == "DA_RIVEDERE":
            review += 1
    n_ok = sum(1 for a in proj["aliases"].values() if a.get("alias") or a.get("locked"))
    proj["pipeline"]["P2"] = "ready" if n_ok else "empty"
    save_project(proj)
    return {
        "ok": True,
        "drafted": done,
        "da_rivedere": review,
        "skipped_locked": skipped_lock,
        "skipped_too_similar": skipped_similar,
        "total_aliases": n_ok,
        "message": (
            f"Bozze {done}: da rivedere {review}, "
            f"troppo simili senza bozza {skipped_similar}, "
            f"bloccati {skipped_lock}."
        ),
    }


def pairs(query: str = "") -> list[dict[str, Any]]:
    proj = load_project()
    q = (query or "").lower().strip()
    out = []
    for p in proj["phrases"]:
        a = proj["aliases"].get(p["id"]) or {}
        alias = a.get("alias") or ""
        original = p.get("text") or ""
        sim = _similarity(original, alias) if alias else 1.0
        row = {
            "id": p["id"],
            "n": p.get("n"),
            "original": original,
            "alias": alias,
            "status": a.get("status") or "MISSING",
            "linked": bool(alias) or bool(a.get("locked")),
            "locked": bool(a.get("locked")),
            "too_similar": bool(a.get("too_similar"))
            or (bool(alias) and sim >= 0.85)
            or (not alias and a.get("status") == "DA_RIVEDERE" and a.get("reason") == "too_similar_to_source"),
            "similarity": round(sim, 3) if alias else (a.get("similarity") or 0),
            "source_path": p.get("source_path") or "",
            "provenance": p.get("provenance") or p.get("source") or "",
            "source_url": p.get("source_url") or "",
            "reason": a.get("reason") or "",
            "note": a.get("note") or "",
            "display": alias or original,
        }
        if q and q not in original.lower() and q not in alias.lower():
            continue
        out.append(row)
    return out


def export_batch_jsonl(path: str) -> dict[str, Any]:
    dest = Path(path)
    rows = []
    for row in pairs():
        rows.append(
            {
                "id": row["id"],
                "n": row["n"],
                "original": row["original"],
                "alias": row["alias"],
                "status": row["status"],
                "instruction": "Riscrivi in italiano semplice preservando soggetto polarita negazione tempo.",
            }
        )
    dest.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
        encoding="utf-8",
    )
    return {"ok": True, "path": str(dest), "n": len(rows)}


def import_batch_jsonl(path: str) -> dict[str, Any]:
    proj = load_project()
    n = 0
    errors = []
    for i, ln in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not ln.strip():
            continue
        try:
            obj = json.loads(ln)
        except json.JSONDecodeError as e:
            errors.append(f"{i}:{e}")
            continue
        pid = obj.get("id") or obj.get("phrase_id")
        if not pid:
            errors.append(f"{i}:missing_id")
            continue
        alias = (obj.get("alias") or "").strip()
        status = obj.get("status") or "BOZZA"
        if alias:
            prev = dict(proj["aliases"].get(pid) or {})
            if prev.get("locked"):
                errors.append(f"{i}:skipped_locked:{pid}")
                continue
            proj["aliases"][pid] = {
                "phrase_id": pid,
                "alias": alias,
                "status": status,
                "locked": bool(prev.get("locked")),
                "not_certified": True,
                "from_batch": True,
                "author": obj.get("author") or "batch_import",
                "version": int(obj.get("version") or 1),
                "note": obj.get("note") or "",
            }
            n += 1
    proj["pipeline"]["P2"] = "ready" if proj["aliases"] else "empty"
    save_project(proj)
    return {"ok": True, "imported": n, "errors": errors[:30]}


def batch_prompt_text() -> str:
    lines = [
        "Riscrivi ogni riga in italiano semplice.",
        "Mantieni soggetto, polarita, negazione, tempo, intenzione.",
        "Restituisci JSONL con campi id, alias, status (BOZZA|APPROVATO|DA_RIVEDERE).",
        "",
    ]
    for row in pairs()[:40]:
        lines.append(json.dumps({"id": row["id"], "original": row["original"]}, ensure_ascii=False))
    return "\n".join(lines)
