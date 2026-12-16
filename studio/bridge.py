"""Bridge Python ↔ QML (nessuna regola linguistica in QML). Job async annullabili."""
from __future__ import annotations

import json
from typing import Any, Callable

from PySide6.QtCore import Property, QObject, Signal, Slot

from studio.jobs import StudioJob
from studio.bridge_jobs import BridgeJobHost
from studio import bridge_ops as BOP
from studio.services import alias_service as AS
from studio.services import book_service as BS
from studio.services import mix_service as MX
from studio.services import phrase_library as PL
from studio.services import quality_service as QS
from studio.services import split_service as SP
from studio.services import ui_prefs as UP
from studio.services.project_store import load_project

class StudioBridge(BridgeJobHost, QObject):
    dataChanged = Signal()
    stationChanged = Signal()
    statusMessage = Signal(str)
    jobFinished = Signal(str)
    jobProgress = Signal(int, str)
    navigateTo = Signal(int, str)

    def __init__(self) -> None:
        super().__init__()
        self._station = 0
        self._busy = False
        self._progress = 0
        self._last_json = "{}"
        self._cancel = [False]
        self._job: StudioJob | None = None
        self._focus_phrase = ""
        try:
            boot = BOP.ensure_startup_seed()
            ph, bl = boot.get("phrases") or {}, boot.get("blacklist") or {}
            if ph.get("seeded"):
                self.statusMessage.emit(f"Sorgenti caricate: {ph.get('total')} frasi")
            if bl.get("seeded"):
                self.statusMessage.emit(f"Blacklist rumore: +{bl.get('added')} forme")
            self._station = int(UP.get_prefs().get("station") or 0)
        except Exception:  # noqa: BLE001
            self._station = 0  # prefs assenti al primo boot

    def _json_out(self, payload: dict, *, notify: bool = False) -> str:
        self._last_json = text = json.dumps(payload, ensure_ascii=False)
        if notify:
            self.dataChanged.emit()
        return text

    def _emit_json(self, payload: dict) -> str:
        return self._json_out(payload, notify=True)

    @Property(int, notify=stationChanged)
    def station(self) -> int:
        return self._station

    @Slot(int)
    def setStation(self, i: int) -> None:
        ni = max(0, min(6, int(i)))
        if ni == self._station:
            return
        self._station = ni
        UP.update_prefs({"station": self._station})
        self.stationChanged.emit()

    @Slot(int, str)
    def goToStation(self, i: int, phrase_id: str = "") -> None:
        self._focus_phrase = phrase_id or ""
        self.setStation(i)
        self.navigateTo.emit(self._station, self._focus_phrase)

    @Slot(result=str)
    def focusPhraseId(self) -> str:
        return self._focus_phrase

    @Slot(result=str)
    def listSources(self) -> str:
        return self._json_out(BOP.list_sources())

    @Slot(str, result=str)
    def removeCatalogSourceFromLibrary(self, source_id: str) -> str:
        r = BOP.remove_catalog_source_from_library(source_id)
        self.statusMessage.emit(
            f"Rimossi {r.get('removed') or 0} da {r.get('title') or source_id}"
        )
        return self._emit_json(r)

    @Slot(str, result=str)
    def importCatalogSource(self, source_id: str) -> str:
        r = BOP.import_catalog_source(source_id)
        self.statusMessage.emit(
            f"Sorgente {source_id}: +{r.get('added')} (tot {r.get('total')})"
        )
        return self._emit_json(r)

    @Slot(result=str)
    def importAllValidatedSources(self) -> str:
        r = BOP.import_all_validated()
        self.statusMessage.emit(f"Sorgenti validate: +{r.get('added')} (tot {r.get('total')})")
        return self._emit_json(r)

    @Slot(result=str)
    def getUiPrefs(self) -> str:
        return self._json_out({"ok": True, "ui_prefs": UP.get_prefs()})

    @Slot(str, result=str)
    def saveUiPrefs(self, patch_json: str) -> str:
        # Preferenze UI: MAI dataChanged — altrimenti Libreria fa refresh completo
        # a ogni click/tab/lettera (ciclo persist → emit → refresh).
        try:
            patch = json.loads(patch_json) if patch_json else {}
        except json.JSONDecodeError:
            return self._json_out({"ok": False, "reason": "bad_json"})
        if not isinstance(patch, dict):
            return self._json_out({"ok": False, "reason": "not_object"})
        return self._json_out(UP.update_prefs(patch))

    @Slot(result=str)
    def resetUiPrefs(self) -> str:
        r = UP.reset_prefs()
        self._station = 0
        self.dataChanged.emit()
        self.statusMessage.emit("Impostazioni UI ripristinate")
        return self._emit_json(r)

    @Slot(str, str, result=str)
    def listVocab(self, role: str, query: str) -> str:
        return self._json_out(BOP.vocab_page(role, query))

    @Slot(str, str, int, int, str, str, result=str)
    def listVocabFiltered(
        self, role: str, query: str, limit: int, offset: int, bl_filter: str, kind: str
    ) -> str:
        return self._json_out(
            BOP.vocab_page(role, query, limit=limit, offset=offset, bl_filter=bl_filter, kind=kind)
        )

    @Slot(result=str)
    def vocabStats(self) -> str:
        return self._json_out(BOP.vocab_stats())

    @Slot(str, str, bool, str, result=str)
    def listLmpDoors(
        self, door_class: str, area: str, mix_only: bool, query: str
    ) -> str:
        return self._json_out(
            BOP.list_lmp_doors(door_class, area, mix_only, query)
        )

    @Slot(result=str)
    def lmpDoorsSummary(self) -> str:
        return self._json_out(BOP.lmp_doors_summary())

    @Slot(str, result=str)
    def profileLmpForm(self, form: str) -> str:
        return self._json_out(BOP.profile_lmp_form(form or ""))

    @Slot(str, result=str)
    def openSourcePath(self, path: str) -> str:
        return self._emit_json(BOP.open_path(path))

    @Slot(result=str)
    def kdpPresets(self) -> str:
        return self._json_out(BOP.kdp_presets())

    @Slot(str, int, result=str)
    def kdpBudget(self, preset_id: str, n_pages: int) -> str:
        return self._json_out(BOP.kdp_budget(preset_id, n_pages))

    @Slot(str, result=str)
    def setKdpPreset(self, preset_id: str) -> str:
        return self._emit_json(BOP.set_kdp_preset(preset_id))

    @Slot(str, str, result=str)
    def setVocabList(self, form: str, action: str) -> str:
        return self._emit_json(BOP.set_vocab_action(form, action))

    @Slot(result=str)
    def runVocabSieve(self) -> str:
        return self._emit_json(BOP.run_vocab_sieve(""))

    @Slot(str, result=str)
    def runRastrello(self, enabled_json: str) -> str:
        ids, err = BOP.parse_rastrello_enabled(enabled_json or "")
        if err is not None:
            return self._emit_json(err)

        def work(cancel: Callable[[], bool], progress=None) -> dict[str, Any]:
            return BOP.run_rastrello_job(ids, cancel, progress)

        return self._start_job("rastrello", work)

    @Slot(str, result=str)
    def previewRastrello(self, enabled_json: str) -> str:
        return self._json_out(BOP.preview_rastrello(enabled_json or ""))

    @Slot(str, str, result=str)
    def listRastrelloFilters(self, query: str, letter: str) -> str:
        return self._json_out(BOP.list_rastrello_filters(query or "", letter or ""))

    @Slot(result=str)
    def cascadeCounters(self) -> str:
        return self._json_out(BOP.cascade_counters())

    @Slot(str, result=str)
    def saveRastrelloPrefs(self, enabled_json: str) -> str:
        return self._emit_json(BOP.save_rastrello_prefs(enabled_json or "[]"))

    @Property(bool, notify=dataChanged)
    def busy(self) -> bool:
        return self._busy

    @Property(int, notify=dataChanged)
    def progress(self) -> int:
        return self._progress

    @Property(str, notify=dataChanged)
    def lastJson(self) -> str:
        return self._last_json

    @Slot(result=str)
    def pipelineStates(self) -> str:
        p = load_project().get("pipeline") or {}
        return json.dumps(p, ensure_ascii=False)

    @Slot(result=str)
    def currentHash(self) -> str:
        return BS.current_hash()

    @Slot(str, result=str)
    def importFiles(self, paths_json: str) -> str:
        try:
            paths = json.loads(paths_json)
        except json.JSONDecodeError:
            return self._emit_json({"ok": False, "reason": "bad_paths"})
        if not isinstance(paths, list):
            paths = [str(paths_json)]
        r = PL.import_paths([str(x) for x in paths])
        self.statusMessage.emit(f"Import: +{r.get('added')} (tot {r.get('total')})")
        return self._emit_json(r)

    @Slot(str, result=str)
    def listPhrases(self, query: str) -> str:
        # cascata: nasconde frasi con token black (default)
        return self._json_out(BOP.list_phrases_cascade(query, False))

    @Slot(str, bool, result=str)
    def listPhrasesCascade(self, query: str, show_hidden: bool) -> str:
        return self._json_out(BOP.list_phrases_cascade(query, show_hidden))

    @Slot(str, str, result=str)
    def listPhrasesVisibility(self, query: str, visibility: str) -> str:
        return self._json_out(
            BOP.list_phrases_cascade(query, visibility=(visibility or "active"))
        )

    @Slot(str, result=str)
    def grantPhrasePassport(self, phrase_id: str) -> str:
        return self._emit_json(BOP.grant_phrase_passport(phrase_id))

    @Slot(str, result=str)
    def revokePhrasePassport(self, phrase_id: str) -> str:
        return self._emit_json(BOP.revoke_phrase_passport(phrase_id))

    @Slot(str, result=str)
    def toggleLibraryLock(self, phrase_id: str) -> str:
        return self._emit_json(BOP.toggle_library_lock(phrase_id))

    @Slot(result=str)
    def scanLibraryResiduals(self) -> str:
        r = BOP.scan_library_residuals()
        self.statusMessage.emit(
            f"Scansione libreria: {r.get('n_flagged') or 0} residui "
            f"({r.get('visible_flagged') or 0} visibili)"
        )
        # Report esterno: non serve ricaricare tutta la Libreria (niente dataChanged).
        return self._json_out(r)

    @Slot(result=str)
    def libraryQaLast(self) -> str:
        return self._json_out(BOP.library_qa_last())

    @Slot(result=str)
    def scanLibraryAnomalies(self) -> str:
        r = BOP.scan_library_anomalies()
        self.statusMessage.emit(
            f"Anomalie libreria: {r.get('n_anomalies') or 0} "
            f"su {r.get('n_phrases') or 0}"
        )
        # Report esterno: niente dataChanged (non congelare Frasi).
        return self._json_out(r)

    @Slot(result=str)
    def libraryAnomaliesLast(self) -> str:
        return self._json_out(BOP.library_anomalies_last())

    @Slot(result=str)
    def phraseBlacklistList(self) -> str:
        return self._json_out(BOP.phrase_blacklist_list())

    @Slot(result=str)
    def phraseBlacklistScan(self) -> str:
        return self._json_out(BOP.phrase_blacklist_scan())

    @Slot(bool, result=str)
    def phraseBlacklistPurge(self, hard_remove: bool) -> str:
        r = BOP.phrase_blacklist_purge(bool(hard_remove))
        self.statusMessage.emit(
            f"Blacklist frasi: rimossi {r.get('removed') or 0} "
            f"(candidati {r.get('candidates') or 0})"
        )
        return self._emit_json(r)

    @Slot(str, str, result=str)
    def phraseBlacklistAdd(self, phrase_id: str, text: str) -> str:
        return self._emit_json(BOP.phrase_blacklist_add(phrase_id, text))

    @Slot(str, result=str)
    def phraseBlacklistRemove(self, phrase_id: str) -> str:
        return self._emit_json(BOP.phrase_blacklist_remove(phrase_id))

    @Slot(str, result=str)
    def removePhrase(self, phrase_id: str) -> str:
        return self._emit_json(PL.remove_phrase(phrase_id))

    @Slot(str, result=str)
    def listPairs(self, query: str) -> str:
        return self._json_out(BOP.list_pairs_cascade(query, False))

    @Slot(str, bool, result=str)
    def listPairsCascade(self, query: str, show_hidden: bool) -> str:
        return self._json_out(BOP.list_pairs_cascade(query, show_hidden))

    @Slot(str, str, str, result=str)
    def setAlias(self, phrase_id: str, alias: str, status: str) -> str:
        return self._emit_json(AS.set_alias(phrase_id, alias, status or "BOZZA"))

    @Slot(str, bool, result=str)
    def setAliasLocked(self, phrase_id: str, locked: bool) -> str:
        return self._emit_json(AS.set_locked(phrase_id, locked))

    @Slot(result=str)
    def autoDraftAliases(self) -> str:
        r = AS.auto_draft_missing(500, refresh_similar=True)
        self.statusMessage.emit(r.get("message") or f"Bozze: {r.get('drafted')}")
        return self._emit_json(r)

    @Slot(str, result=str)
    def exportAliasBatch(self, path: str) -> str:
        return self._emit_json(AS.export_batch_jsonl(path))

    @Slot(str, result=str)
    def importAliasBatch(self, path: str) -> str:
        return self._emit_json(AS.import_batch_jsonl(path))

    @Slot(result=str)
    def aliasPrompt(self) -> str:
        return AS.batch_prompt_text()

    def _rebuild(self, only_approved: bool, experimental: bool = False) -> str:
        r = SP.rebuild_tokens(only_approved=bool(only_approved), experimental_drafts=bool(experimental))
        self.statusMessage.emit(f"Token: {r.get('n_tokens')} ({r.get('mode')})")
        return self._emit_json(r)

    @Slot(result=str)
    def rebuildTokens(self) -> str:
        return self._rebuild(False, False)

    @Slot(bool, bool, result=str)
    def rebuildTokensMode(self, only_approved: bool, experimental: bool) -> str:
        return self._rebuild(only_approved, experimental)

    @Slot(str, str, result=str)
    def listTokens(self, role: str, query: str) -> str:
        return self._json_out({"ok": True, "rows": SP.list_tokens(role, query)})

    @Slot(str, result=str)
    def listSplitPanels(self, query: str) -> str:
        return self._json_out(SP.list_split_panels(query))

    @Slot(int, int, int, int, int, int, int, result=str)
    def updateMix(self, n_pages: int, density: int, verb: int, adv: int, adj: int, noun: int, balance: int) -> str:
        return self._json_out(BOP.mix_update(n_pages, density, verb, adv, adj, noun, balance, persist=True), notify=True)

    @Slot(int, int, int, int, int, int, int, result=str)
    def previewMix(self, n_pages: int, density: int, verb: int, adv: int, adj: int, noun: int, balance: int) -> str:
        return self._json_out(BOP.mix_update(n_pages, density, verb, adv, adj, noun, balance, persist=False), notify=False)

    @Slot(str, str, result=str)
    def pipelineOp(self, kind: str, payload_json: str) -> str:
        # f7_ui_poll: mai dataChanged (altrimenti refresh Libreria ogni 400ms)
        k = (kind or "").strip()
        result = BOP.pipeline_op(k, payload_json or "{}")
        if k in ("f7_ui_poll", "ui_poll"):
            # idle: silenzioso; grant_lock: refresh lista (chip lock)
            notify = (not result.get("idle")) and result.get("cmd") == "grant_lock"
            return self._json_out(result, notify=notify)
        return self._emit_json(result)

    @Slot(result=str)
    def feasibility(self) -> str:
        return self._emit_json(MX.preview_feasibility())

    @Slot(int, result=str)
    def buildSnapshot(self, seed: int) -> str:
        seed_i = int(seed or 35)
        return self._start_job(
            "mix", lambda cancel: MX.build_snapshot(seed=seed_i, cancel=cancel, commit=True)
        )

    @Slot(result=str)
    def runQuality(self) -> str:
        return self._start_job("quality", lambda cancel: QS.run_quality(cancel=cancel))

    @Slot(str, str, str, result=str)
    def annotate(self, phrase_id: str, grade: str, note: str) -> str:
        return self._emit_json(QS.add_annotation(phrase_id, grade, note))

    @Slot(result=str)
    def loadBook(self) -> str:
        return self._json_out(BS.load_oracle_book())

    @Slot(result=str)
    def lastQualityReport(self) -> str:
        return self._json_out(BOP.last_quality_report())

    @Slot(result=str)
    def currentMix(self) -> str:
        return self._json_out(BOP.current_mix_payload())

    @Slot(str, str, str, result=str)
    def validateChoice(self, seq_json: str, page_json: str, form: str) -> str:
        return self._emit_json(BOP.validate_choice_payload(seq_json, page_json, form))

    @Slot(str, result=str)
    def exportBook(self, path: str) -> str:
        return self._emit_json(BS.export_oracle_pdf(path))

    @Slot(result=str)
    def promoteCurrent(self) -> str:
        return self._emit_json(BS.promote_current_blocked())

    @Slot()
    def cancelJob(self) -> None:
        self.cancel_job()

    def shutdown(self) -> None:
        self.shutdown_jobs()
