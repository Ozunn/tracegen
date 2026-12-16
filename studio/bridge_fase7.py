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
    if k in ("pack_status", "pack_ingest", "pack_remove", "pack_fill", "pack_restore", "pack_choose"):
        from studio.services import pack_console as PK

        if k == "pack_status":
            return PK.list_packs()
        if k == "pack_ingest":
            return PK.ingest(str(payload.get("id") or payload.get("pack_id") or ""))
        if k == "pack_remove":
            return PK.remove(str(payload.get("id") or payload.get("pack_id") or ""))
        if k == "pack_fill":
            from studio.services import pack_pages as PP

            return PP.fill_pages(str(payload.get("id") or payload.get("pack_id") or ""))
        if k == "pack_restore":
            from studio.services import pack_pages as PP

            return PP.restore_previous()
        from PySide6.QtWidgets import QFileDialog

        chosen, _filt = QFileDialog.getOpenFileName(None, "Scegli il pack", str(PK.ROOT), "Pack (*.csv)")
        if not chosen:
            return {"ok": False, "reason": "annullato", "plain": "Nessun file scelto."}
        return PK.register_csv(chosen)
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
    if k == "closure_brief":
        from studio.services import closure_report as CR

        return CR.brief()
    if k == "closure_hidden":
        from studio.services import closure_report as CR

        return CR.hidden_report(str(payload.get("id") or "P001"))
    if k == "closure_scale":
        from studio.services import closure_scale as CS

        return CS.run_scale()
    if k == "closure_chain":
        from studio.services import closure_pipeline as CP

        return CP.run_chain()
    if k == "closure_pick":
        from studio.services import closure_models as CM

        rows = CM.load_rows()
        words = [str(w) for w in (payload.get("words") or [])]
        model = str(payload.get("model") or "C")
        block_id = str(payload.get("block_id") or "")
        found = next((b for b in CM.measure(rows)["blocks"] if b["block_id"] == block_id), {})
        block = {
            "block_id": block_id,
            "signature": payload.get("signature") or found.get("signature") or [],
            "domains": found.get("domains") or [],
        }
        allowed = CM.allows(model, block, words, rows)
        inside = CM.in_corpus(rows, words)
        return {
            "ok": True,
            "allowed": allowed,
            "in_corpus": inside,
            "intruder": bool(allowed and not inside),
            "certified": False,
            "plain": (
                "Nel corpus."
                if inside
                else ("Componibile sul foglio, ma non e' nel corpus." if allowed else "Questo modello non lascia comporre questa frase.")
            ),
        }
    if k == "quality_import_annotations":
        from studio.services import quality_service as QS

        return QS.import_annotations(str(payload.get("path") or ""))
    if k == "oracle_brief":
        from studio.services import oracle_edition as OD

        return OD.brief()
    if k == "oracle_d1":
        from studio.services import oracle_edition as OD

        if payload.get("addr_a") or payload.get("addr_b"):
            return OD.d1_addresses(str(payload.get("addr_a") or ""), str(payload.get("addr_b") or ""))
        if payload.get("key"):
            return OD.d1_key(str(payload.get("key") or ""))
        return OD.d1_picks(str(payload.get("first") or ""), str(payload.get("second") or ""))
    if k == "oracle_d3":
        from studio.services import oracle_edition as OD

        return OD.d3_picks(str(payload.get("card") or ""), str(payload.get("a") or ""), str(payload.get("b") or ""))
    if k == "oracle_d2":
        from studio.services import oracle_edition as OD

        measured = OD.d2_measures()
        hops = measured["lookups_d2_words"]
        measured["plain"] = (
            f"Indice di {measured['index_rows']} righe e {measured['forms']} forme. "
            f"Sulle parole servono circa {hops:.1f} ricerche, sui pezzi {measured['lookups_d2_chunks']}. "
            "D1 ne chiede 2, D3 ne chiede 3 sulla stessa scheda. D2 non è la regola."
        )
        return measured
    if k == "oracle_scale":
        from studio.services import oracle_scale as OScale

        return OScale.run_scale()
    if k == "oracle_pdf":
        from studio.services import oracle_print as OP

        return OP.write_books()
    if k == "oracle_d4_brief":
        from studio.services import oracle_d4 as D4

        return D4.brief()
    if k == "oracle_d4_page":
        from studio.services import oracle_d4 as D4

        return D4.choice_page(
            int(payload.get("bank") or 1),
            int(payload.get("screen") or 0),
            int(payload.get("per") or 60),
        )
    if k == "oracle_d4_read":
        from studio.services import oracle_d4 as D4

        return D4.read_choice(list(payload.get("ids") or []))
    if k == "oracle_d4_limits":
        from studio.services import oracle_d4_lang as Lang

        found = Lang.echoes()
        found["plain"] = Lang.plain()
        found["curated"] = Lang.curated()
        return found
    if k == "oracle_d4_pdf":
        from studio.services import oracle_d4_print as Print

        return Print.write_book()
    if k == "oracle_d4b_brief":
        from studio.services import oracle_d4_revb as RevB

        return RevB.brief()
    if k == "oracle_d4b_page":
        from studio.services import oracle_d4_revb as RevB

        return RevB.choice_page(str(payload.get("letter") or "A"))
    if k == "oracle_d4b_read":
        from studio.services import oracle_d4_revb as RevB

        return RevB.read_local(
            str(payload.get("letter") or ""),
            payload.get("square"),
            payload.get("triangle"),
            payload.get("circle"),
        )
    if k == "oracle_d4b_limits":
        from studio.services import oracle_d4_revb as RevB

        found = RevB.limits()
        from studio.services import oracle_d4_revb_cards as Cards

        found["cards"] = Cards.summarize()
        found["cards"].pop("cards", None)
        return found
    if k == "oracle_d4b_pdf":
        from studio.services import oracle_d4_revb_print as PrintB

        return PrintB.write_book()
    if k == "oracle_porte_brief":
        from studio.services import oracle_porte as Porte

        return Porte.brief()
    if k == "oracle_porte_page":
        from studio.services import oracle_porte as Porte

        return Porte.choice_page(str(payload.get("letter") or "A"))
    if k == "oracle_porte_read":
        from studio.services import oracle_porte as Porte

        return Porte.read_local(
            str(payload.get("letter") or ""),
            payload.get("square"),
            payload.get("triangle"),
            payload.get("circle"),
        )
    if k == "oracle_porte_limits":
        from studio.services import oracle_porte as Porte

        return Porte.limits()
    if k == "oracle_porte_pdf":
        from studio.services import oracle_porte_print as PrintP

        return PrintP.write_book()
    if k == "oracle_porte_revd_page":
        from studio.services import oracle_porte_revd as RevD

        return RevD.choice_page(str(payload.get("letter") or "A"))
    if k == "oracle_porte_revd_read":
        from studio.services import oracle_porte_revd as RevD

        return RevD.read_local(
            str(payload.get("letter") or ""),
            payload.get("square"),
            payload.get("triangle"),
            payload.get("circle"),
        )
    if k == "oracle_porte_revd_pdf":
        from studio.services import oracle_porte_revd_print as PrintD

        return PrintD.write_book()
    if k == "oracle_24_census":
        from studio.services.oracle_24_census import census

        return census()
    if k == "oracle_24_choice":
        from studio.services.oracle_24_choice import selection_choice

        return selection_choice()
    if k == "oracle_24_split_guard":
        from studio.services.oracle_24_select import seed_split_guard

        return seed_split_guard()
    if k == "oracle_24_cross":
        from studio.services.oracle_24_select import cross_example

        return cross_example()
    if k == "oracle_24_seeds":
        from studio.services.oracle_24_library import stage_seeds

        return stage_seeds()
    if k == "oracle_24_neighbors":
        from studio.services.oracle_24_frames import relation_swaps

        return relation_swaps()
    if k == "oracle_24_shuffle":
        from studio.services.oracle_24_shuffle import shuffle_report

        return shuffle_report(
            str(payload.get("action") or "show"),
            int(payload.get("intensity") or 0),
            int(payload.get("seed") or 1),
        )
    if k == "stanza_probe_report":
        from studio.services.stanza_probe_report import report

        return report()
    if k == "b001_diagnostic_mix":
        from studio.services.alias_b001_diagnostic import mix_view

        return mix_view()
    if k == "b001_diagnostic_quality":
        from studio.services.alias_b001_diagnostic import quality_view

        return quality_view()
    return {"ok": False, "reason": "op_unknown", "got": k}
