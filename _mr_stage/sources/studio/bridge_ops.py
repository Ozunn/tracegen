"""Operazioni bridge aggiuntive (open folder, KDP, vocab paginato)."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from studio.services import kdp_layout as KDP
from studio.services import lmp_doors as LMPD
from studio.services import vocab_blacklist as VB
from studio.services import vocab_service as VS
from studio.services import rastrello_service as RST
from studio.services.project_store import load_project, save_project


def list_lmp_doors(
    door_class: str = "",
    area: str = "",
    mix_only: bool = False,
    query: str = "",
) -> dict[str, Any]:
    return LMPD.list_doors(
        door_class=door_class,
        area=area,
        mix_only=bool(mix_only),
        query=query,
    )


def lmp_doors_summary() -> dict[str, Any]:
    return LMPD.door_summary()


def profile_lmp_form(form: str) -> dict[str, Any]:
    from studio.services import lmp_profile_card as LPC

    return LPC.profile_form(form or "")


def lmp_sources_status() -> dict[str, Any]:
    from studio.services import lmp_enrich as ENR

    return ENR.source_status()


def run_vocab_sieve(enabled_json: str = "") -> dict[str, Any]:
    ids = None
    raw = (enabled_json or "").strip()
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                ids = [str(x) for x in parsed]
            elif isinstance(parsed, dict) and isinstance(parsed.get("enabled"), list):
                ids = [str(x) for x in parsed["enabled"]]
        except json.JSONDecodeError:
            return {"ok": False, "reason": "enabled_json_invalid"}
    return RST.run_rastrello(ids)


def parse_rastrello_enabled(enabled_json: str = "") -> tuple[list[str] | None, dict[str, Any] | None]:
    """Parse lista filtri; None ids = usa preferenze salvate."""
    raw = (enabled_json or "").strip()
    if not raw:
        return None, None
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [str(x) for x in parsed], None
        if isinstance(parsed, dict) and isinstance(parsed.get("enabled"), list):
            return [str(x) for x in parsed["enabled"]], None
    except json.JSONDecodeError:
        return None, {"ok": False, "reason": "enabled_json_invalid"}
    return None, {"ok": False, "reason": "enabled_json_invalid"}


def run_rastrello_job(ids: list[str] | None, cancel: Any = None, progress: Any = None) -> dict[str, Any]:
    from studio.services import rastrello_run as RR

    return RR.run_rastrello(ids, cancel=cancel, progress=progress)


def list_rastrello_filters(query: str = "", letter: str = "") -> dict[str, Any]:
    return RST.list_filters_for_gui(query=query or "", letter=letter or "")


def preview_rastrello(enabled_json: str = "") -> dict[str, Any]:
    ids = None
    raw = (enabled_json or "").strip()
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                ids = [str(x) for x in parsed]
            elif isinstance(parsed, dict) and isinstance(parsed.get("enabled"), list):
                ids = [str(x) for x in parsed["enabled"]]
        except json.JSONDecodeError:
            return {"ok": False, "reason": "enabled_json_invalid"}
    return RST.preview_rastrello(ids)


def list_phrases_cascade(
    query: str = "",
    show_hidden: bool = False,
    visibility: str | None = None,
) -> dict[str, Any]:
    from studio.services import rastrello_cascade as RC

    return RC.list_phrases_view(
        query,
        show_hidden=bool(show_hidden),
        visibility=visibility,
    )


def list_pairs_cascade(query: str = "", show_hidden: bool = False) -> dict[str, Any]:
    from studio.services import rastrello_cascade as RC

    return RC.list_pairs_view(query, show_hidden=bool(show_hidden))


def grant_phrase_passport(phrase_id: str) -> dict[str, Any]:
    from studio.services import library_lock as LL

    return LL.grant_library_lock(phrase_id)


def revoke_phrase_passport(phrase_id: str) -> dict[str, Any]:
    from studio.services import library_lock as LL

    return LL.revoke_library_lock(phrase_id)


def toggle_library_lock(phrase_id: str) -> dict[str, Any]:
    from studio.services import library_lock as LL

    return LL.toggle_library_lock(phrase_id)


def scan_library_residuals() -> dict[str, Any]:
    from studio.services import library_qa_scan as LQA

    return LQA.scan_library_residuals(persist=True)


def library_qa_last() -> dict[str, Any]:
    from studio.services import library_qa_scan as LQA

    return LQA.last_scan_summary()


def cascade_counters() -> dict[str, Any]:
    from studio.services import rastrello_cascade as RC

    return RC.cascade_counters()


def save_rastrello_prefs(enabled_json: str) -> dict[str, Any]:
    try:
        parsed = json.loads(enabled_json or "[]")
    except json.JSONDecodeError:
        return {"ok": False, "reason": "json_invalid"}
    if isinstance(parsed, dict):
        ids = parsed.get("enabled") or []
    else:
        ids = parsed
    if not isinstance(ids, list):
        return {"ok": False, "reason": "enabled_not_list"}
    return RST.save_rastrello_prefs([str(x) for x in ids])


def vocab_page(
    role: str,
    query: str,
    limit: int = 80,
    offset: int = 0,
    bl_filter: str = "all",
    kind: str = "",
) -> dict[str, Any]:
    return VS.list_cards(
        role,
        query,
        limit=limit,
        offset=offset,
        bl_filter=bl_filter,
        kind=kind,
    )


def vocab_stats() -> dict[str, Any]:
    return VS.stats()


def open_path(path: str) -> dict[str, Any]:
    p = Path(path or "")
    if not p.exists():
        if p.parent.is_dir():
            target = p.parent
        else:
            return {"ok": False, "reason": "path_missing", "path": str(p)}
    else:
        target = p if p.is_dir() else p.parent
    try:
        os.startfile(str(target))  # noqa: S606 — Windows Esplora risorse
        return {"ok": True, "opened": str(target)}
    except OSError as exc:
        return {"ok": False, "reason": "open_failed", "error": str(exc)}


def kdp_presets() -> dict[str, Any]:
    return KDP.list_presets()


def kdp_budget(preset_id: str, n_pages: int) -> dict[str, Any]:
    return KDP.estimate_budget(preset_id or "kdp_6x9", int(n_pages or 8))


def set_kdp_preset(preset_id: str) -> dict[str, Any]:
    proj = load_project()
    mix = dict(proj.get("mix") or {})
    mix["kdp_preset"] = preset_id or "kdp_6x9"
    proj["mix"] = mix
    save_project(proj)
    budget = KDP.estimate_budget(mix["kdp_preset"], int(mix.get("n_pages") or 8))
    return {"ok": True, "mix": mix, "kdp": budget}


def set_vocab_action(form: str, action: str) -> dict[str, Any]:
    act = (action or "").lower()
    if act == "blacklist":
        return VS.set_list_membership(form, black=True)
    if act == "clear_black":
        return VS.set_list_membership(form, black=False)
    if act == "clear_all":
        return VS.clear_lists()
    if act == "seed_noise":
        return VB.seed_book_noise()
    if act in {"sieve", "run_sieve", "setaccia", "rastrello"}:
        return RST.run_rastrello()
    if act.startswith("cat_on:"):
        return VB.apply_category(act.split(":", 1)[1], enable=True)
    if act.startswith("cat_off:"):
        return VB.apply_category(act.split(":", 1)[1], enable=False)
    # whitelist disabilitata
    if act in {"whitelist", "clear_white"}:
        return {"ok": False, "reason": "whitelist_disabled"}
    return {"ok": False, "reason": "action_unknown"}


def ensure_startup_seed() -> dict[str, Any]:
    from studio.services import source_catalog as SC

    return {
        "phrases": SC.ensure_seeded_if_empty(),
        "blacklist": VS.ensure_seeded_blacklist(),
    }


def list_sources() -> dict[str, Any]:
    from studio.services import source_catalog as SC

    return SC.list_sources()


def import_catalog_source(source_id: str) -> dict[str, Any]:
    from studio.services import source_catalog as SC

    return SC.import_source(source_id)


def import_all_validated() -> dict[str, Any]:
    from studio.services import source_catalog as SC

    return SC.import_all_validated()


def dumps(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False)


def mix_update(
    n_pages: int,
    density: int,
    verb: int,
    adv: int,
    adj: int,
    noun: int,
    balance: int,
    *,
    persist: bool,
) -> dict[str, Any]:
    from studio.services import mix_service as MX

    return MX.update_mix(
        n_pages=n_pages,
        density=density,
        verb_bias=verb,
        adv_bias=adv,
        adj_bias=adj,
        noun_bias=noun,
        family_balance=balance,
        persist=persist,
    )


def screen_library() -> dict[str, Any]:
    from studio.services import phrase_screening as PH

    return PH.screen_all_phrases(persist=True)


def library_rights_report() -> dict[str, Any]:
    from studio.services import phrase_screening as PH

    return PH.library_rights_report()


def list_exclusions(object_type: str = "", query: str = "") -> dict[str, Any]:
    from studio.services import exclusion_registry as EX

    return EX.list_exclusions(object_type=object_type, query=query)


def add_exclusion(object_type: str, key: str, reason_code: str, reason_text: str = "") -> dict[str, Any]:
    from studio.services import exclusion_registry as EX

    return EX.add_exclusion(
        object_type=object_type,
        key=key,
        reason_code=reason_code,
        reason_text=reason_text,
        origin="MANUALE",
        persist=True,
    )


def restore_exclusion(exclusion_id: str) -> dict[str, Any]:
    from studio.services import exclusion_registry as EX

    return EX.restore_exclusion(exclusion_id, persist=True)


def pipeline_op(kind: str, payload_json: str = "{}") -> dict[str, Any]:
    """Dispatch operazioni 036 (screening/esclusioni) senza gonfiare bridge.py."""
    try:
        payload = json.loads(payload_json) if payload_json else {}
    except json.JSONDecodeError:
        return {"ok": False, "reason": "bad_json"}
    if not isinstance(payload, dict):
        payload = {}
    k = (kind or "").strip()
    if k == "screen_library":
        return screen_library()
    if k == "library_rights_report":
        return library_rights_report()
    if k == "list_exclusions":
        return list_exclusions(
            str(payload.get("object_type") or ""),
            str(payload.get("query") or ""),
        )
    if k == "add_exclusion":
        return add_exclusion(
            str(payload.get("object_type") or "forma"),
            str(payload.get("key") or ""),
            str(payload.get("reason_code") or "manual"),
            str(payload.get("reason_text") or ""),
        )
    if k == "restore_exclusion":
        return restore_exclusion(str(payload.get("id") or ""))
    if k in {"preview_mix", "commit_mix"}:
        from studio.services import mix_service as MX

        keys = (
            "n_pages",
            "density",
            "words_per_page",
            "max_occ",
            "verb_bias",
            "adv_bias",
            "adj_bias",
            "noun_bias",
            "family_balance",
        )
        kw = {x: int(payload[x]) for x in keys if x in payload and payload[x] is not None}
        if "kdp_preset" in payload and payload.get("kdp_preset"):
            kw["kdp_preset"] = str(payload["kdp_preset"])
        return MX.update_mix(persist=(k == "commit_mix"), **kw)
    if k == "classify_sample":
        from studio.services import editorial_classify as EC

        return EC.classify_inventory_sample(
            limit=int(payload.get("limit") or 5000),
            offset=int(payload.get("offset") or 0),
        )
    if k == "guardian_check":
        from studio.services import guardian as GU

        return GU.check_project_consistency()
    if k == "guardian_book":
        from studio.services import guardian as GU

        return GU.check_snapshot_book(payload.get("snapshot_id"))
    if k == "trace_form":
        from studio.services import provenance as PV

        return PV.trace_form(str(payload.get("form") or ""), snapshot_id=payload.get("snapshot_id"))
    if k == "quality_list_annotations":
        from studio.services import quality_service as QS

        return QS.list_annotations(
            snapshot_id=str(payload.get("snapshot_id") or ""),
            limit=int(payload.get("limit") or 200),
        )
    if k == "quality_export_annotations":
        from studio.services import quality_service as QS

        return QS.export_annotations(str(payload.get("path") or ""))
    if k == "quality_import_annotations":
        from studio.services import quality_service as QS

        return QS.import_annotations(str(payload.get("path") or ""))
    return {"ok": False, "reason": "op_unknown", "got": k}
