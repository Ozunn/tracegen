"""Esecuzione e anteprima rastrello (job async / cancel / progress)."""
from __future__ import annotations

from typing import Any

from studio.services import exclusion_registry as EX
from studio.services import rastrello_morph as RM
from studio.services import rastrello_prefs as RP
from studio.services import rastrello_service as RST
from studio.services import vocab_blacklist as VB
from studio.services import vocab_sieve as SIEVE
from studio.services.project_store import load_project, save_project


def forms_for_filter(fid: str, meta: dict[str, Any]) -> list[str]:
    if fid.startswith("structural_") or fid in {"proper_names", "english_ish"}:
        cat = str(meta.get("category_id") or "")
        if not cat:
            return []
        return VB.forms_for_category(cat, limit=20000)
    if fid == "morph_tag_noise":
        markers = list(meta.get("morph_markers") or ["ABL", "PON", "SYM", "SENT", "SMI"])
        return VB.forms_for_morph_markers(markers, limit=20000)
    if fid == "morph_interjections":
        return SIEVE.collect_int_forms()
    if fid == "hyphen_compounds":
        return SIEVE.collect_hyphen_forms()
    if meta.get("morph_kind") or meta.get("tag_include"):
        return RM.forms_for_meta(meta)
    return []


def _run_one_filter(
    fid: str,
    meta: dict[str, Any],
    policy: str,
    *,
    project: dict[str, Any] | None = None,
    persist: bool = True,
) -> dict[str, Any]:
    if fid.startswith("structural_") or fid in {"proper_names", "english_ish"}:
        cat = str(meta.get("category_id") or "")
        if not cat:
            return {"id": fid, "ok": False, "added": 0, "reason": "no_category"}
        # Non reloadare project da disco: cancellerebbe le esclusioni
        # gia' accumulate in RAM (persist=False) da filtri precedenti.
        r = VB.apply_category(cat, enable=True, project=project, persist=False)
        return {
            "id": fid,
            "ok": bool(r.get("ok")),
            "added": int(r.get("changed") or 0),
            "candidates": int(r.get("category_forms_est") or 0),
        }
    forms = forms_for_filter(fid, meta)
    if not forms and not meta.get("implemented"):
        return {"id": fid, "ok": False, "added": 0, "reason": "not_implemented"}
    if not forms and fid not in {
        "morph_tag_noise",
        "morph_interjections",
        "hyphen_compounds",
        "lexicon_obscenity",
        "evaluative_vezz_disp",
        "morph_truncated",
    } and not meta.get("tag_include") and meta.get("morph_kind") != "truncated":
        return {"id": fid, "ok": False, "added": 0, "reason": "unknown_filter"}
    bulk = EX.add_exclusions_bulk(
        forms,
        reason_code=fid,
        reason_text=f"Rastrello: {meta.get('label_it') or fid}",
        origin="POLICY",
        rule=policy,
        max_n=int(meta.get("limit") or 25000),
        project=project,
        persist=persist,
    )
    return {
        "id": fid,
        "ok": bool(bulk.get("ok")),
        "added": int(bulk.get("added_blacklist") or 0),
        "candidates": len(forms),
    }


def preview_rastrello(enabled_ids: list[str] | None = None) -> dict[str, Any]:
    reg = RST.load_filter_registry()
    if not reg.get("ok"):
        return reg
    by_id = {str(f.get("filter_id")): f for f in (reg.get("filters") or [])}
    ids = RST.get_saved_enabled() if enabled_ids is None else [str(x) for x in enabled_ids]
    already = EX.active_form_keys()
    details: list[dict[str, Any]] = []
    novel: set[str] = set()
    covered: set[str] = set()
    skipped: list[str] = []
    lines: list[str] = []
    for fid in ids:
        meta = by_id.get(fid)
        if not meta or not meta.get("implemented"):
            skipped.append(fid)
            continue
        forms = forms_for_filter(fid, meta)
        if fid.startswith("structural_") or fid in {"proper_names", "english_ish"}:
            if not forms:
                cat = str(meta.get("category_id") or "")
                forms = VB.forms_for_category(cat, limit=20000) if cat else []
        label = str(meta.get("label_it") or fid)
        if len(forms) > 5000:
            details.append(
                {
                    "id": fid,
                    "label_it": label,
                    "candidates": len(forms),
                    "already_n": 0,
                    "new_est": len(forms),
                    "approx": True,
                }
            )
            lines.append(f"· {label}: ~{len(forms)} (stima rapida; dettaglio a Esegui)")
            continue
        already_n = 0
        new_n = 0
        for f in forms:
            ck = str(f).casefold()
            covered.add(ck)
            if ck in already:
                already_n += 1
            else:
                new_n += 1
                novel.add(ck)
        details.append(
            {
                "id": fid,
                "label_it": label,
                "candidates": len(forms),
                "already_n": already_n,
                "new_est": new_n,
            }
        )
        lines.append(f"· {label}: {len(forms)} (gia {already_n}, nuove {new_n})")
    n_on = len(details)
    approx_new = sum(int(d.get("new_est") or 0) for d in details if d.get("approx"))
    new_est = len(novel) + approx_new
    covered_est = len(covered) + approx_new
    if n_on == 0:
        message = (
            f"Anteprima live · 0 filtri ON. "
            f"Se esegui ora non aggiungi forme. BL resta {len(already)}. "
            f"(Togliere spunte non svuota la BL: ripristino dal registro.)"
        )
    else:
        message = (
            f"Anteprima live · {n_on} filtri ON · "
            f"coprono ~{covered_est} forme "
            f"(gia in BL {max(0, covered_est - new_est)}, nuove ~{new_est}). "
            f"Se esegui: BL {len(already)} → ~{len(already) + new_est}.\n"
            + "\n".join(lines)
            + (
                "\n(Togliere spunte non toglie dalla BL: serve ripristino dal registro.)"
                if new_est == 0
                else ""
            )
        )
    return {
        "ok": True,
        "policy": reg.get("policy_id") or RST.POLICY_FALLBACK,
        "enabled": ids,
        "skipped": skipped,
        "details": details,
        "filters_on": n_on,
        "covered_est": covered_est,
        "new_forms_est": new_est,
        "blacklist_n_now": len(already),
        "blacklist_n_after_est": len(already) + new_est,
        "message": message,
        "confirm_needed": True,
    }


def run_rastrello(
    enabled_ids: list[str] | None = None,
    *,
    cancel: Any = None,
    progress: Any = None,
) -> dict[str, Any]:
    from studio.services import rastrello_cascade as RC

    def _prog(pct: int, msg: str = "") -> None:
        if callable(progress):
            progress(int(pct), str(msg or ""))

    def _cancelled() -> bool:
        return bool(callable(cancel) and cancel())

    reg, ids, by_id = RST._resolve_ids(enabled_ids)
    if not reg.get("ok"):
        return reg
    policy = str(reg.get("policy_id") or RST.POLICY_FALLBACK)
    runnable = [fid for fid in ids if (by_id.get(fid) or {}).get("implemented")]
    skipped = [fid for fid in ids if fid not in runnable]
    details: list[dict[str, Any]] = []
    added_total = 0
    n = max(1, len(runnable))
    proj = load_project()
    for i, fid in enumerate(runnable):
        if _cancelled():
            if added_total > 0:
                save_project(proj)
            return {
                "ok": False,
                "status": "CANCELLED",
                "cancelled": True,
                "committed": added_total > 0,
                "kind": "rastrello",
                "added_total": added_total,
                "details": details,
                "message": f"Rastrello interrotto dopo +{added_total} escluse.",
            }
        meta = by_id[fid]
        label = str(meta.get("label_it") or fid)
        _prog(5 + int(80 * i / n), f"Filtro {i + 1}/{n}: {label}")
        one = _run_one_filter(fid, meta, policy, project=proj, persist=False)
        details.append(one)
        added_total += int(one.get("added") or 0)
    if _cancelled():
        if added_total > 0:
            save_project(proj)
        return {
            "ok": False,
            "status": "CANCELLED",
            "cancelled": True,
            "committed": added_total > 0,
            "kind": "rastrello",
            "added_total": added_total,
            "details": details,
            "message": f"Rastrello interrotto dopo +{added_total} escluse.",
        }
    _prog(88, "Allineo blacklist al registro e salvo…")
    # Radice: registry ACTIVE → blacklist (evita Schede/Spezza/Mix ciechi)
    sync = EX.sync_blacklist_from_registry(project=proj, persist=False)
    vocab = dict(proj.get("vocabulary") or {})
    vocab["rastrello_last_policy"] = policy
    vocab["sieve_oracolo_v1"] = True
    vocab["sieve_last_policy"] = policy
    vocab["rastrello_enabled"] = list(ids)
    vocab["rastrello_schema"] = RST.SCHEMA_VERSION
    applied = set(str(x) for x in (vocab.get("rastrello_applied") or []))
    applied |= set(ids)
    vocab["rastrello_applied"] = sorted(applied)
    proj["vocabulary"] = vocab
    save_project(proj)
    added_total += int(sync.get("added_blacklist") or 0)
    RP.mark_applied(reg, ids)
    _prog(92, "Cascata Libreria/Alias…")
    cascade = RC.apply_after_blacklist()
    try:
        from studio.services import vocab_pool as VP

        VP.clear_cache()
    except Exception:  # noqa: BLE001
        pass
    bl_n = int(cascade.get("blacklist_n") or len(vocab.get("blacklist") or []))
    _prog(100, "Rastrello completato")
    parts = [f"{d.get('id')}+{d.get('added')}" for d in details if d.get("ok")]
    return {
        "ok": True,
        "kind": "rastrello",
        "policy": policy,
        "added_total": added_total,
        "details": details,
        "per_filter": details,
        "skipped": skipped,
        "enabled": ids,
        "blacklist_n": bl_n,
        "cascade": cascade,
        "phrases_hidden": cascade.get("phrases_hidden"),
        "suspended_aliases": cascade.get("suspended_aliases"),
        "invariants": reg.get("invariants") or [],
        "message": (
            f"Rastrello {policy}: +{added_total} escluse "
            f"({', '.join(parts) or 'nessun filtro'}). "
            f"Blacklist {bl_n}; frasi nascoste {cascade.get('phrases_hidden')}; "
            f"alias sospesi {cascade.get('suspended_aliases')}."
        ),
        "note": (
            "Invarianti: niente auto-AMMESSA; Zipf soft; "
            "parole di collegamento conservate. Esclusioni annullabili. "
            "Cascata: black nasconde e non usa."
        ),
    }
