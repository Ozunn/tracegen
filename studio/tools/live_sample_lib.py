"""Helper campionamento Libreria live (sola lettura)."""
from __future__ import annotations

import hashlib
import random
import re
from collections import defaultdict
from typing import Any

from studio.services.library_lock import library_locked_ids
from studio.services.rastrello_cascade import black_keys, text_hits

_APOS = re.compile(r"['\u2019\u2018]")
_ARCH = re.compile(
    r"(?i)\b(p[oò]|cuor|speme|alma|uom|ove|onde|costui|costei|"
    r"egli|ella|ancor|già|desio|core|uomini|virtù)\b"
)
SOURCE_META = {
    "tagore_uccelli_migranti.jsonl": {
        "edition": "Tagore Uccelli migranti — Taglialatela 1918 (curato)",
        "translator": "Taglialatela",
        "rights_policy": "PD-IT APPROVED EDITORIAL_POLICY",
        "evidence_ref": "Evergreen/EDITORIAL_POLICY.md#APPROVED_Tagore",
    },
    "laozi_castellani_capitoli.jsonl": {
        "edition": "Laozi Regola celeste — Castellani (capitoli)",
        "translator": "Castellani",
        "rights_policy": "APPROVED EDITORIAL_POLICY capitoli",
        "evidence_ref": "Evergreen/EDITORIAL_POLICY.md#APPROVED_Laozi",
    },
    "leonardo_aforismi.jsonl": {
        "edition": "Leonardo Aforismi — Wikisource",
        "translator": None,
        "rights_policy": "PD Wikisource APPROVED EDITORIAL_POLICY",
        "evidence_ref": "Evergreen/EDITORIAL_POLICY.md#APPROVED_Leonardo",
    },
    "oracolo_riflessioni.jsonl": {
        "edition": "oracolo_riflessioni author_owned",
        "translator": None,
        "rights_policy": "AUTHOR_OWNED",
        "evidence_ref": "Evergreen/EDITORIAL_POLICY.md#AUTHOR_OWNED_oracolo",
    },
}


def sha256_text(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def norm_group(text: str) -> str:
    t = re.sub(r"\s+", " ", (text or "").casefold()).strip()
    return "grp_" + hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]


def source_key(ph: dict[str, Any]) -> str:
    return str(ph.get("source") or "UNKNOWN")


def build_universe(proj: dict[str, Any]) -> tuple[list[dict], str]:
    black = black_keys()
    lib_locks = library_locked_ids(proj)
    aliases = proj.get("aliases") or {}
    rows: list[dict[str, Any]] = []
    blob_parts: list[str] = []
    for ph in proj.get("phrases") or []:
        pid = str(ph.get("id") or "")
        text = str(ph.get("text") or "")
        hits = text_hits(text, black)
        scr = ph.get("screen") if isinstance(ph.get("screen"), dict) else {}
        ok_mech = bool(scr.get("ok_mechanical")) if scr else False
        black_hide = bool(hits) and pid not in lib_locks
        screen_hide = (not scr) or (not ok_mech)
        hidden = black_hide or screen_hide
        a = aliases.get(pid) if isinstance(aliases, dict) else {}
        a = a if isinstance(a, dict) else {}
        rs = ph.get("rights_screen") if isinstance(ph.get("rights_screen"), dict) else {}
        causes: list[str] = []
        if black_hide:
            causes.append("blacklist")
        if screen_hide:
            causes.append("screen_not_mechanical")
        if rs.get("quarantine"):
            causes.append("rights_quarantine")
        meta = SOURCE_META.get(source_key(ph), {})
        row = {
            "id": pid,
            "n": ph.get("n"),
            "text": text,
            "text_sha256": sha256_text(text),
            "source": source_key(ph),
            "provenance": ph.get("provenance") or "",
            "source_path": ph.get("source_path") or "",
            "source_url": ph.get("source_url") or "",
            "edition": meta.get("edition"),
            "translator": meta.get("translator") or ph.get("author") or None,
            "rights_field": ph.get("rights"),
            "rights_screen": rs,
            "screen": scr,
            "black_hits": hits,
            "library_lock": pid in lib_locks,
            "alias_lock": bool(a.get("locked")),
            "cascade_hidden": hidden,
            "current_place": "NON_ATTIVA" if hidden else "ATTIVA",
            "hidden_causes": causes,
            "group_id": norm_group(text),
            "challenge_tags": [],
        }
        rows.append(row)
        blob_parts.append(f"{pid}|{row['text_sha256']}|{row['current_place']}")
    blob = "\n".join(sorted(blob_parts)) + "\n"
    snap = hashlib.sha256(blob.encode("utf-8")).hexdigest()
    return rows, snap


def proportional(pool: list[dict], n: int, rng: random.Random) -> list[dict]:
    if n <= 0 or not pool:
        return []
    if len(pool) <= n:
        return list(pool)
    by_src: dict[str, list[dict]] = defaultdict(list)
    for r in pool:
        by_src[r["source"]].append(r)
    for src in by_src:
        rng.shuffle(by_src[src])
    total = len(pool)
    items = sorted(by_src.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    quotas: dict[str, int] = {}
    assigned = 0
    for i, (src, lst) in enumerate(items):
        if i == len(items) - 1:
            q = n - assigned
        else:
            q = int(round(n * (len(lst) / total)))
            q = max(0, min(len(lst), q))
            assigned += q
        quotas[src] = max(0, min(len(lst), q))
    while sum(quotas.values()) < n:
        progressed = False
        for src, lst in items:
            if quotas[src] < len(lst):
                quotas[src] += 1
                progressed = True
                if sum(quotas.values()) >= n:
                    break
        if not progressed:
            break
    while sum(quotas.values()) > n:
        progressed = False
        for src, _lst in items:
            if quotas[src] > 0:
                quotas[src] -= 1
                progressed = True
                if sum(quotas.values()) <= n:
                    break
        if not progressed:
            break
    out: list[dict] = []
    for src, lst in items:
        out.extend(lst[: quotas[src]])
    chosen = {r["id"] for r in out}
    rest = [r for r in pool if r["id"] not in chosen]
    rng.shuffle(rest)
    while len(out) < n and rest:
        out.append(rest.pop())
    return out[:n]


def tag_challenges(rows: list[dict], residual_ids: set[str]) -> None:
    for r in rows:
        tags: list[str] = []
        t = r["text"]
        if r["id"] in residual_ids:
            tags.append("residual_qa")
        if r["library_lock"] or r["alias_lock"]:
            tags.append("author_lock")
        if _APOS.search(t):
            tags.append("apostrophe")
        if _ARCH.search(t):
            tags.append("archaism")
        if len(r.get("black_hits") or []) >= 3:
            tags.append("multi_blacklist_hits")
        if len(r.get("hidden_causes") or []) >= 2:
            tags.append("multi_exclusion_causes")
        if t.count('"') + t.count("\u201c") + t.count("\u201d") >= 2:
            tags.append("dialogue_or_quote")
        if r["current_place"] == "ATTIVA" and len((t or "").split()) <= 6:
            tags.append("short_active_ambiguous")
        r["challenge_tags"] = tags


def pick_challenges(
    universe: list[dict],
    already: set[str],
    residual_ids: set[str],
    rng: random.Random,
) -> list[dict]:
    by_id = {r["id"]: r for r in universe}
    picked: list[dict] = []

    def add(r: dict, stratum: str) -> None:
        if r["id"] in already:
            return
        x = dict(r)
        x["sampling_stratum"] = stratum
        x["inclusion_probability"] = None
        x["sample_role"] = "challenge"
        picked.append(x)
        already.add(r["id"])

    for rid in sorted(residual_ids):
        if rid in by_id:
            add(by_id[rid], "challenge_residual")
    for r in universe:
        if r["library_lock"] or r["alias_lock"]:
            add(r, "challenge_lock")
    want = {
        "challenge_apostrophe": ("apostrophe", 12),
        "challenge_archaism": ("archaism", 12),
        "challenge_multi_hits": ("multi_blacklist_hits", 10),
        "challenge_multi_causes": ("multi_exclusion_causes", 8),
        "challenge_dialogue": ("dialogue_or_quote", 8),
        "challenge_short_active": ("short_active_ambiguous", 6),
    }
    for stratum, (tag, k) in want.items():
        cand = [r for r in universe if tag in r["challenge_tags"] and r["id"] not in already]
        rng.shuffle(cand)
        for r in cand[:k]:
            add(r, stratum)
    return picked


def export_row(r: dict[str, Any], snap: str, observed_at: str) -> dict[str, Any]:
    meta = SOURCE_META.get(r["source"], {})
    rs = r.get("rights_screen") or {}
    transfer_text = r["source"] in SOURCE_META
    return {
        "schema_version": "live_library_sample_1.0",
        "id": r["id"],
        "n": r.get("n"),
        "text": r["text"] if transfer_text else None,
        "text_sha256": r["text_sha256"],
        "text_transferred": bool(transfer_text),
        "source_revision": snap,
        "source": r["source"],
        "provenance": r["provenance"],
        "edition": r.get("edition") or meta.get("edition"),
        "translator": r.get("translator"),
        "source_locator": r.get("source_path") or r.get("source_url") or None,
        "source_url": r.get("source_url") or None,
        "rights_status": "VERIFIED" if transfer_text else "RIGHTS_UNKNOWN",
        "rights_policy_note": meta.get("rights_policy"),
        "rights_evidence_ref": meta.get("evidence_ref"),
        "rights_runtime": {
            "field": r.get("rights_field"),
            "effective": rs.get("effective"),
            "quarantine": bool(rs.get("quarantine")),
            "reason": rs.get("reason"),
            "productive_corpus": rs.get("productive_corpus"),
            "edition_verified": rs.get("edition_verified"),
        },
        "current_place": r["current_place"],
        "hidden_causes": list(r.get("hidden_causes") or []),
        "black_hits": list(r.get("black_hits") or []),
        "library_lock": bool(r.get("library_lock")),
        "alias_lock": bool(r.get("alias_lock")),
        "screen_status": (r.get("screen") or {}).get("status"),
        "screen_ok_mechanical": bool((r.get("screen") or {}).get("ok_mechanical")),
        "screen_reasons": list((r.get("screen") or {}).get("reasons") or []),
        "group_id": r["group_id"],
        "sampling_stratum": r.get("sampling_stratum"),
        "inclusion_probability": r.get("inclusion_probability"),
        "sample_role": r.get("sample_role"),
        "challenge_tags": list(r.get("challenge_tags") or []),
        "snapshot_hash": snap,
        "observed_at": observed_at,
        "label_status": "UNLABELED_LIVE_EXPORT",
        "notes": "Nessuna etichetta gold assegnata da Cursor.",
    }
