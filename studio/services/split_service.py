"""P3 — scomposizione alias + Morph-it (letture, non certificazione)."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from studio.services.identity_pool import alias_eligible_for_productive_pool
from studio.services.project_store import load_project, save_project

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
if str(_LAB) not in sys.path:
    sys.path.insert(0, str(_LAB))

_TOKEN = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ']+")


def _morph_readings(form: str) -> list[dict[str, Any]]:
    try:
        from symbolic.morph_lock import readings

        return list(readings(form) or [])
    except Exception:  # noqa: BLE001
        return []


_APPROVED = frozenset({"APPROVATO_AUTORE", "APPROVATO"})
_EXPERIMENTAL = frozenset({"BOZZA", "DA_RIVEDERE", "DA_REVISIONARE", "UNKNOWN"})


def _roles_from_tags(tags: list[str]) -> set[str]:
    roles: set[str] = set()
    for t in tags:
        if "VER:" in t:
            roles.add("VERB")
        elif t.startswith("ADV") or " ADV" in f" {t}":
            roles.add("ADV")
        elif "ADJ:" in t:
            roles.add("ADJ")
        elif "NOUN" in t:
            roles.add("NOUN")
        elif "PRO:" in t or "DET:" in t:
            roles.add("FUNC")
    return roles


def _guess_role(tags: list[str]) -> str:
    """Non promuove VERB solo perche' esiste una lettura verbale tra altre."""
    roles = _roles_from_tags(tags)
    content = roles & {"VERB", "ADV", "ADJ", "NOUN"}
    if len(content) == 1:
        return next(iter(content))
    if len(content) > 1:
        return "UNKNOWN"
    if "FUNC" in roles:
        return "FUNC"
    return "UNKNOWN"


def rebuild_tokens(
    *,
    only_approved: bool = False,
    experimental_drafts: bool = False,
) -> dict[str, Any]:
    """only_approved esclude BOZZA. experimental_drafts consente esperimenti espliciti."""
    proj = load_project()
    tokens: list[dict[str, Any]] = []
    ambig = 0
    skipped_draft = 0
    skipped_bl = 0
    skipped_identity = 0
    for p in proj["phrases"]:
        a = proj["aliases"].get(p["id"]) or {}
        alias = (a.get("alias") or "").strip()
        if not alias:
            continue
        if not alias_eligible_for_productive_pool(a):
            skipped_identity += 1
            continue
        st = a.get("status") or "UNKNOWN"
        if only_approved and st not in _APPROVED:
            if experimental_drafts and st in _EXPERIMENTAL:
                pass
            else:
                skipped_draft += 1
                continue
        if not only_approved and not experimental_drafts and st in {"RIFIUTATO"}:
            continue
        forms = _TOKEN.findall(alias)
        vocab = proj.get("vocabulary") if isinstance(proj.get("vocabulary"), dict) else {}
        blacklist = {str(x).lower() for x in (vocab.get("blacklist") or [])}
        for i, form in enumerate(forms):
            fk = form.lower()
            if fk in blacklist:
                skipped_bl += 1
                continue
            rs = _morph_readings(form.lower()) or _morph_readings(form)
            tags = [str(r.get("tag") or "") for r in rs if isinstance(r, dict)]
            lemmas = sorted(
                {
                    str(r.get("lemma") or "")
                    for r in rs
                    if isinstance(r, dict) and r.get("lemma")
                }
            )
            role = _guess_role(tags)
            readings_n = len(rs)
            if readings_n > 1 or role == "UNKNOWN":
                ambig += 1
            from studio.services import lmp_attach as LATT

            lmp = LATT.summary_from_tags(form, tags, lemmas)
            tokens.append(
                {
                    "token_id": f"{p['id']}_t{i}",
                    "phrase_id": p["id"],
                    "n_phrase": p.get("n"),
                    "pos": i,
                    "form": form,
                    "alias": alias,
                    "original": p.get("text"),
                    "alias_status": st,
                    "lemmas": lemmas,
                    "tags": tags[:8],
                    "role": role,
                    "readings": [
                        {"lemma": r.get("lemma"), "tag": r.get("tag")}
                        for r in rs[:6]
                        if isinstance(r, dict)
                    ],
                    "ambiguous": readings_n > 1,
                    "unknown_morph": readings_n == 0,
                    "provenance": "alias+" + st,
                    "lmp_ready": lmp.get("lmp_ready"),
                    "lmp_observed_n": lmp.get("lmp_observed_n"),
                    "lmp_upos": lmp.get("lmp_upos") or [],
                    "lmp_note": lmp.get("lmp_note") or "",
                }
            )
    proj["tokens"] = tokens
    mode = "approved" if only_approved and not experimental_drafts else (
        "experimental_drafts" if experimental_drafts else "all_non_rejected"
    )
    proj["split_mode"] = mode
    proj["pipeline"]["P3"] = "ready" if tokens else "empty"
    if tokens:
        proj["pipeline"]["P4"] = "stale"
        proj["pipeline"]["P5"] = "stale"
    save_project(proj)
    roles: dict[str, int] = {}
    lmp_ready_n = 0
    for t in tokens:
        roles[t["role"]] = roles.get(t["role"], 0) + 1
        if t.get("lmp_ready"):
            lmp_ready_n += 1
    return {
        "ok": True,
        "n_tokens": len(tokens),
        "ambiguous": ambig,
        "skipped_non_approved": skipped_draft,
        "skipped_identity_unreviewed": skipped_identity,
        "skipped_blacklist": skipped_bl,
        "lmp_ready_n": lmp_ready_n,
        "lmp_not_ready_n": len(tokens) - lmp_ready_n,
        "mode": mode,
        "roles": roles,
        "note": "Morph-it + LMP lite su token; blacklist esclude; Mix ignora lmp_ready=False",
    }


def list_tokens(role: str = "", query: str = "") -> list[dict[str, Any]]:
    proj = load_project()
    rows = list(proj.get("tokens") or [])
    if role:
        rows = [t for t in rows if t.get("role") == role]
    q = (query or "").lower().strip()
    if q:
        rows = [t for t in rows if q in (t.get("form") or "").lower()]
    return rows


def list_split_panels(query: str = "") -> dict[str, Any]:
    """Due pannelli Spezza: frasi spezzate + forme uniche A-Z (con flag blacklist)."""
    proj = load_project()
    vocab = proj.get("vocabulary") if isinstance(proj.get("vocabulary"), dict) else {}
    bl = {str(x).lower() for x in (vocab.get("blacklist") or [])}
    q = (query or "").lower().strip()
    tokens = list(proj.get("tokens") or [])
    phrases: dict[str, dict[str, Any]] = {}
    forms: dict[str, dict[str, Any]] = {}
    for t in tokens:
        form = str(t.get("form") or "")
        fk = form.lower()
        if not fk:
            continue
        if q and q not in fk and q not in str(t.get("alias") or "").lower():
            continue
        pid = str(t.get("phrase_id") or "")
        if pid not in phrases:
            phrases[pid] = {
                "id": pid,
                "n": t.get("n_phrase"),
                "alias": t.get("alias") or "",
                "original": t.get("original") or "",
                "alias_status": t.get("alias_status") or "",
                "tokens": [],
            }
        phrases[pid]["tokens"].append(
            {"form": form, "role": t.get("role") or "?", "pos": t.get("pos")}
        )
        card = forms.get(fk)
        if card is None:
            forms[fk] = {
                "form": form,
                "role": t.get("role") or "?",
                "count": 1,
                "blacklisted": fk in bl,
                "lmp_ready": bool(t.get("lmp_ready")),
                "lmp_observed_n": t.get("lmp_observed_n"),
            }
        else:
            card["count"] = int(card.get("count") or 0) + 1
            if t.get("lmp_ready"):
                card["lmp_ready"] = True
    phrase_rows = sorted(
        phrases.values(),
        key=lambda r: int(r.get("n") or 0),
    )
    for pr in phrase_rows:
        pr["tokens"] = sorted(pr["tokens"], key=lambda x: int(x.get("pos") or 0))
        pr["tokens_line"] = " · ".join(x["form"] for x in pr["tokens"])
    form_rows = sorted(forms.values(), key=lambda r: (r.get("form") or "").lower())
    return {
        "ok": True,
        "phrases": phrase_rows,
        "forms": form_rows,
        "n_phrases": len(phrase_rows),
        "n_forms": len(form_rows),
        "blacklist_n": len(bl),
    }
