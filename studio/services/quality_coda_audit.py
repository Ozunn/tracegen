"""Fase 5 — coda Qualita' meccanica (no LLM).

Controlla sullo snapshot Mix:
- perdite blacklist (forme stampate ancora escluse)
- unificazione percorso LMP su campioni per set
- densita' prodotto (forme distinte) vs target Evergreen
- alert soft frequenza (ranking, non ban)

Giudizio artistico = solo annotazioni umane S0-S3 (quality_service).
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from studio.services import exclusion_registry as EX
from studio.services import lmp_attach as ATT
from studio.services import lmp_unifier as UNI
from studio.services.mix_feasibility import FAMILIES

# Target prodotto (PRODUCT_TARGET_BOOK_SCALE v1.1) — non ridefinire qui.
PRODUCT_DENSITY_TARGET = 300
PRODUCT_PAGES_MIN = 100


def _fam_by_id(fid: str) -> dict[str, Any] | None:
    for f in FAMILIES:
        if f["id"] == fid:
            return f
    return None


def _morph_step(form: str, role: str) -> dict[str, Any]:
    """Arricchisce una forma stampata con Morph + valenza (stesso attach Spezza)."""
    tags: list[str] = []
    lemmas: list[str] = []
    try:
        from symbolic.morph_lock import readings

        for r in readings(form) or []:
            tag = str(r.get("tag") or "")
            if tag:
                tags.append(tag)
            lem = str(r.get("lemma") or "")
            if lem and lem not in lemmas:
                lemmas.append(lem)
    except Exception:  # noqa: BLE001
        pass
    sm = ATT.summary_from_tags(form, tags, lemmas)
    return {
        "form": form,
        "role": role,
        "tags": tags,
        "lemmas": lemmas,
        "lmp_upos": list(sm.get("lmp_upos") or []),
        "lmp_valence": sm.get("lmp_valence"),
        "lmp_ready": bool(sm.get("lmp_ready")),
    }


def audit_blacklist_leak(snap: dict[str, Any]) -> dict[str, Any]:
    bl = EX.active_form_keys()
    hits: list[dict[str, Any]] = []
    for p in snap.get("pages") or []:
        for f in p.get("forms") or []:
            key = str(f).lower()
            if key in bl:
                hits.append(
                    {
                        "form": key,
                        "page_id": p.get("page_id"),
                        "family_id": p.get("family_id"),
                        "station": "Vocabolario/Rastrello",
                    }
                )
    # dedupe form+page
    seen: set[tuple[str, str]] = set()
    uniq: list[dict[str, Any]] = []
    for h in hits:
        k = (str(h["form"]), str(h.get("page_id") or ""))
        if k in seen:
            continue
        seen.add(k)
        uniq.append(h)
    return {
        "ok": len(uniq) == 0,
        "leak_n": len(uniq),
        "samples": uniq[:24],
        "message": None
        if not uniq
        else f"{len(uniq)} forme stampate ancora in blacklist (cascata rotta).",
    }


def audit_path_compose(
    snap: dict[str, Any],
    *,
    max_sets: int = 12,
) -> dict[str, Any]:
    """Per ogni (famiglia, set_index) prova un percorso con 1 forma/ruolo."""
    by_set: dict[tuple[str, int], dict[str, list[str]]] = {}
    for p in snap.get("pages") or []:
        fid = str(p.get("family_id") or "")
        try:
            si = int(p.get("set_index"))
        except (TypeError, ValueError):
            continue
        sym = str(p.get("symbol") or "")
        forms = [str(x) for x in (p.get("forms") or []) if x]
        if not fid or not sym or not forms:
            continue
        bucket = by_set.setdefault((fid, si), {})
        bucket[sym] = forms

    checked = 0
    pass_n = 0
    fail_n = 0
    fail_samples: list[dict[str, Any]] = []
    for (fid, si), sym_forms in list(by_set.items())[: max(1, int(max_sets))]:
        fam = _fam_by_id(fid)
        if not fam:
            continue
        steps: list[dict[str, Any]] = []
        missing = False
        for sym in fam["path"]:
            role = fam["roles"].get(sym)
            flist = sym_forms.get(sym) or []
            if not role or not flist:
                missing = True
                break
            steps.append(_morph_step(flist[0], str(role)))
        if missing or not steps:
            continue
        r = UNI.compose_path(steps)
        checked += 1
        if r.get("ok"):
            pass_n += 1
        else:
            fail_n += 1
            if len(fail_samples) < 8:
                fail_samples.append(
                    {
                        "family_id": fid,
                        "set_index": si,
                        "reason": r.get("reason"),
                        "residual": r.get("obligations_residual") or [],
                        "surface": " ".join(s.get("form") or "" for s in steps),
                        "station": "Spezza/Mix → Qualita'",
                    }
                )
    return {
        "ok": fail_n == 0,
        "checked": checked,
        "pass_n": pass_n,
        "fail_n": fail_n,
        "fail_samples": fail_samples,
        "message": None
        if fail_n == 0
        else f"{fail_n}/{checked} percorsi campione non chiudono obblighi LMP.",
    }


def audit_product_density(snap: dict[str, Any]) -> dict[str, Any]:
    """Densita' prodotto = forme distinte per cella Mix + aggregato per set.

    Nota: densita' motore Mix (1..N forme/simbolo) != target tipografico ~300.
    Qui misuriamo cio' che lo snapshot contiene davvero.
    """
    mix = snap.get("mix") or {}
    dens_engine = int(mix.get("density") or 0)
    pages = list(snap.get("pages") or [])
    per_cell: list[int] = []
    all_forms: set[str] = set()
    by_set: dict[tuple[str, int], set[str]] = {}
    for p in pages:
        forms = [str(x).lower() for x in (p.get("forms") or []) if x]
        per_cell.append(len(set(forms)))
        all_forms.update(forms)
        fid = str(p.get("family_id") or "")
        try:
            si = int(p.get("set_index"))
        except (TypeError, ValueError):
            continue
        by_set.setdefault((fid, si), set()).update(forms)

    set_sizes = [len(v) for v in by_set.values()]
    pages_n = len(pages)
    sets_n = len(by_set)
    cell_avg = (sum(per_cell) / len(per_cell)) if per_cell else 0.0
    set_avg = (sum(set_sizes) / len(set_sizes)) if set_sizes else 0.0
    max_set = max(set_sizes) if set_sizes else 0
    gap_to_target = max(0, PRODUCT_DENSITY_TARGET - max_set)
    scale_honest = {
        "pages_cells_n": pages_n,
        "thought_sets_n": sets_n,
        "distinct_forms_snapshot": len(all_forms),
        "engine_density": dens_engine,
        "max_distinct_per_thought_set": max_set,
        "avg_distinct_per_thought_set": round(set_avg, 2),
        "avg_distinct_per_cell": round(cell_avg, 2),
        "product_density_target": PRODUCT_DENSITY_TARGET,
        "product_pages_min_target": PRODUCT_PAGES_MIN,
        "gap_max_set_to_300": gap_to_target,
        "claims_100x300": False,
        "note": (
            "Cella Mix = un simbolo; thought_set = 4 simboli dello stesso set. "
            "Il target ~300 e' forme distinte per pagina libro tipografica, "
            "non densita' motore storica."
        ),
    }
    # Alert (non PASS finto): se siamo lontani dal target, ok=True ma warn
    warn = dens_engine < PRODUCT_DENSITY_TARGET or max_set < PRODUCT_DENSITY_TARGET
    return {
        "ok": True,
        "warn": warn,
        "scale": scale_honest,
        "message": (
            f"Max forme distinte/set={max_set}; target prodotto={PRODUCT_DENSITY_TARGET}; "
            f"gap={gap_to_target}. Nessuna dichiarazione 100x300."
        ),
    }


def audit_soft_frequency_alerts(
    snap: dict[str, Any],
    *,
    max_alerts: int = 12,
    rare_zipf_lt: float = 2.0,
) -> dict[str, Any]:
    """Ranking soft: zipf basso o UNKNOWN → alert, mai ban."""
    from studio.services import vocab_frequency as VF

    forms: list[str] = []
    for p in snap.get("pages") or []:
        for f in p.get("forms") or []:
            forms.append(str(f).lower())
    counts = Counter(forms)
    alerts: list[dict[str, Any]] = []
    for form, n in counts.most_common(120):
        info = VF.frequency_preference(form)
        zipf = info.get("zipf")
        status = str(info.get("status") or "")
        kind = ""
        if status == "UNKNOWN" or zipf is None:
            kind = "freq_unknown"
        elif isinstance(zipf, (int, float)) and float(zipf) < rare_zipf_lt:
            kind = "freq_rare"
        if not kind:
            continue
        alerts.append(
            {
                "form": form,
                "printed_n": n,
                "kind": kind,
                "zipf": zipf,
                "note": "Preferenza soft; non esclusione.",
            }
        )
        if len(alerts) >= max_alerts:
            break
    return {
        "ok": True,
        "alerts_n": len(alerts),
        "alerts": alerts,
        "message": (
            f"{len(alerts)} alert soft frequenza (non esclusioni)."
            if alerts
            else "Nessun alert soft frequenza."
        ),
    }


def run_coda_audit(snap: dict[str, Any]) -> dict[str, Any]:
    from studio.services.quality_surface_policy import audit_surface_policy

    bl = audit_blacklist_leak(snap)
    path = audit_path_compose(snap)
    dens = audit_product_density(snap)
    soft = audit_soft_frequency_alerts(snap)
    surf = audit_surface_policy(snap)
    # Scala densita' (fase 6): misura onesta, niente 100x300 finto
    from studio.services.product_density_ladder import ladder_probe

    ladder_full = ladder_probe()
    ladder = {
        "max_feasible": ladder_full.get("max_feasible"),
        "first_blocked": ladder_full.get("first_blocked"),
        "product_target": ladder_full.get("product_target"),
        "pool_sizes": ladder_full.get("pool_sizes"),
        "claims_100x300": False,
        "steps_n": len(ladder_full.get("steps") or []),
    }
    hard_ok = bool(bl.get("ok")) and bool(path.get("ok"))
    issues: list[str] = []
    if not bl.get("ok"):
        issues.append("blacklist_leak")
    if not path.get("ok"):
        issues.append("path_compose_fail")
    if dens.get("warn"):
        issues.append("density_below_product_target")
    if int(surf.get("alerts_n") or 0) > 0:
        issues.append("surface_policy_alerts")
    return {
        "ok": hard_ok,
        "issues": issues,
        "blacklist": bl,
        "path_compose": path,
        "product_density": dens,
        "density_ladder": ladder,
        "soft_frequency": soft,
        "surface_policy": surf,
        "editorial_artistic": {
            "auto_pass": False,
            "note": "Giudizio artistico solo annotazioni umane S0-S3; nessun LLM.",
        },
        "station_links": {
            "blacklist_leak": "Vocabolario / Rastrello",
            "path_compose_fail": "Spezza / Mix (valenza-percorso)",
            "density_below_product_target": "Mix densita' + patrimonio",
            "surface_policy_alerts": "Qualita' (screening/temi)",
        },
    }
