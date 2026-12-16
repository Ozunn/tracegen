"""Dispatch Fase 7 REV.3 (sanify / review / pilastri) — fuori da bridge_ops gonfio."""
from __future__ import annotations

from typing import Any


def run(kind: str, payload: dict[str, Any]) -> dict[str, Any]:
    k = (kind or "").strip()
    if k in ("f7_sanify_propose", "sanify_propose"):
        from studio.services.sanify_service import propose_sanify

        return propose_sanify(str(payload.get("text") or ""), unit_id=str(payload.get("id") or ""))
    if k in ("f7_sanify_batch", "sanify_batch"):
        from studio.services.sanify_service import propose_batch

        texts = payload.get("texts") or []
        if not isinstance(texts, list):
            return {"ok": False, "reason": "texts_not_list"}
        return propose_batch([str(t) for t in texts])
    if k in ("f7_sanify_session_create", "sanify_session_create"):
        from studio.services import sanify_session as SES

        rows = payload.get("rows") or []
        if not isinstance(rows, list):
            return {"ok": False, "reason": "rows_not_list"}
        return SES.create_session(rows, label=str(payload.get("label") or ""))
    if k in ("f7_sanify_session_load", "sanify_session_load"):
        from studio.services import sanify_session as SES

        return SES.load_session(str(payload.get("session_id") or ""))
    if k in ("f7_sanify_session_approve", "sanify_session_approve"):
        from studio.services import sanify_session as SES

        return SES.approve_rows(
            str(payload.get("session_id") or ""),
            list(payload.get("decisions") or []),
        )
    if k in ("f7_sanify_session_apply", "sanify_session_apply"):
        from studio.services import sanify_session as SES

        return SES.apply_session(str(payload.get("session_id") or ""))
    if k in ("f7_sanify_session_revert", "sanify_session_revert"):
        from studio.services import sanify_session as SES

        return SES.revert_session(str(payload.get("session_id") or ""))
    if k in ("f7_review_measure", "review_measure"):
        from studio.services import library_review as LR

        lim_raw = payload.get("limit", 0)
        lim = int(lim_raw) if lim_raw is not None else 0
        return LR.measure_library(
            visibility=str(payload.get("visibility") or "all"),
            limit=lim,
            label=str(payload.get("label") or ""),
            prefer_defects=bool(payload.get("prefer_defects", True)),
        )
    if k in ("f7_review_load", "review_load"):
        from studio.services import library_review as LR

        return LR.load_review(str(payload.get("session_id") or ""))
    if k in ("f7_review_approve", "review_approve"):
        from studio.services import library_review as LR

        return LR.approve_review(
            str(payload.get("session_id") or ""),
            list(payload.get("decisions") or []),
        )
    if k in ("f7_review_apply", "review_apply"):
        from studio.services import library_review as LR

        return LR.apply_review(str(payload.get("session_id") or ""))
    if k in ("f7_pilastro_import", "pilastro_import"):
        from studio.services import pilastro_import as PI

        path = str(payload.get("path") or "") or str(PI.default_p000_path())
        return PI.import_pilastri_staging(
            path,
            mark_original_ready=bool(payload.get("mark_original_ready")),
            into_project_aliases=bool(payload.get("into_project")),
        )
    if k in ("f7_pilastro_report", "pilastro_report"):
        from studio.services import pilastro_import as PI
        from studio.services import pilastro_report as PR

        path = str(payload.get("path") or "")
        if not path:
            stage = PI.STAGE
            files = sorted(stage.glob("pilastri_*.jsonl")) if stage.is_dir() else []
            if not files:
                return {"ok": False, "reason": "no_staging_report"}
            path = str(files[-1])
        return PR.report_jsonl(path)
    if k in ("f7_ui_poll", "ui_poll"):
        from studio.services import fase7_ui_cmd as UIC

        return UIC.poll_cmd()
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
        if payload.get("kdp_preset"):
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
