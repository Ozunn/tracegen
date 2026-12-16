import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property var bridge
    property var rows: []
    property var categories: []
    property int selected: -1
    property int blackN: 0
    property int remainingN: 0
    property int offset: 0
    property int pageSize: 80
    property int listMatchN: 0
    property string italianNote: ""
    property bool panelOpen: false
    property int mainTab: 0
    property bool syncingPageField: false
    property bool bootLoaded: false
    property var cards: ({})

    readonly property int currentPage: Math.floor(offset / pageSize) + 1
    readonly property int pageCount: {
        var n = listMatchN > 0 ? listMatchN : remainingN
        if (n <= 0) return 1
        return Math.max(1, Math.ceil(n / pageSize))
    }

    focus: true
    function loadPoolCounters() {
        if (!bridge) return
        try {
            var st = JSON.parse(bridge.vocabStats())
            if (!st.ok) return
            blackN = st.blacklist_n || 0
            remainingN = st.remaining_n || 0
            italianNote = st.italian_note || italianNote
            if ((st.categories || []).length) categories = st.categories
        } catch (e) {}
    }

    function goToPage(num) {
        var p = parseInt(num, 10)
        if (isNaN(p) || p < 1) p = 1
        if (p > pageCount) p = pageCount
        page.offset = (p - 1) * page.pageSize
        refreshListOnly()
        persist()
        syncPageField()
    }

    function syncPageField() {
        if (!listPanel || !listPanel.pageField) return
        syncingPageField = true
        listPanel.pageField.text = "" + currentPage
        syncingPageField = false
    }

    function blFilterKey() {
        var t = listPanel.blBox.currentText || "Solo restanti"
        if (t.indexOf("Solo escluse") === 0 || t.indexOf("Blacklist") === 0)
            return "blacklisted"
        if (t.indexOf("Solo restanti") === 0 || t.indexOf("Ammesse") === 0)
            return listPanel.showExcluded.checked ? "all" : "allowed"
        // Tutte (ispezione) o legacy
        return "all"
    }

    function kindKey() {
        var t = listPanel.kindBox.currentText || "Solo italiane"
        if (t === "Tutte le tipologie") return ""
        if (t === "Solo italiane") return "italian_word"
        if (t === "Simboli") return "symbols"
        if (t === "Numeri") return "digits"
        if (t === "Emoticon") return "emoticons"
        if (t === "Speciali") return "special"
        if (t === "Non IT") return "non_italian"
        if (t === "Nomi propri") return "proper_names"
        if (t === "Prestiti EN") return "english_ish"
        return "italian_word"
    }

    function persist() {
        if (!bridge) return
        var form = selected >= 0 && selected < rows.length ? rows[selected].form : ""
        bridge.saveUiPrefs(JSON.stringify({
            vocab: {
                search: listPanel.search.text,
                role: listPanel.roleBox.currentText === "Tutti" ? "" : listPanel.roleBox.currentText,
                selected_form: form,
                offset: page.offset,
                panel_open: page.panelOpen,
                bl_filter: blFilterKey(),
                kind: kindKey()
            }
        }))
    }

    function refreshListOnly() {
        if (!bridge) { rows = []; return }
        try {
            var role = listPanel.roleBox.currentText === "Tutti" ? "" : listPanel.roleBox.currentText
            var raw = JSON.parse(bridge.listVocabFiltered(
                role, listPanel.search.text, page.pageSize, page.offset, blFilterKey(), kindKey()
            ))
            rows = raw.rows || []
            // Totale elenco corrente (per pagine); contatori Restanti/Escluse restano da loadPoolCounters
            if (blFilterKey() === "allowed" && kindKey() === "italian_word" && !listPanel.search.text) {
                listMatchN = remainingN
            } else if (raw.filter_n != null) {
                listMatchN = raw.filter_n
            } else if (raw.n_matched_est != null) {
                listMatchN = raw.n_matched_est
            } else {
                listMatchN = rows.length
            }
            if (selected >= rows.length) selected = -1
            // Se offset oltre i risultati, torna a pag. 1
            if (rows.length === 0 && page.offset > 0 && listMatchN > 0) {
                page.offset = 0
                refreshListOnly()
                return
            }
            syncPageField()
        } catch (e) {
            rows = []
            syncPageField()
        }
    }

    function refresh() {
        loadPoolCounters()
        refreshListOnly()
    }

    function selectRow(i) {
        if (i < 0 || i >= rows.length) return
        selected = i
        persist()
    }

    function moveSelection(delta) {
        if (rows.length === 0) return
        if (selected < 0) { selectRow(0); return }
        var ni = selected + delta
        if (ni < 0) {
            if (page.currentPage > 1) {
                goToPage(page.currentPage - 1)
                selectRow(Math.max(0, rows.length - 1))
            }
            return
        }
        if (ni >= rows.length) {
            if (page.currentPage < page.pageCount) {
                goToPage(page.currentPage + 1)
                selectRow(0)
            }
            return
        }
        selectRow(ni)
    }
    function toggleBlack(form, on) {
        bridge.setVocabList(form, on ? "blacklist" : "clear_black")
        loadPoolCounters()
        refreshListOnly()
    }
    function toggleBlackRow(form, isBlack) {
        toggleBlack(form, !isBlack)
    }
    function runCategory(cid, enable) {
        bridge.setVocabList("", enable ? ("cat_on:" + cid) : ("cat_off:" + cid))
        loadPoolCounters()
        refreshListOnly()
    }
    function openLmpSheet(form) {
        page.mainTab = 2
        Qt.callLater(function () {
            profilesPanel.searchField.text = form || ""
            profilesPanel.offset = 0
            profilesPanel.refreshList()
            profilesPanel.loadForm(form || "")
        })
    }

    function onRastrelloDone() {
        loadPoolCounters()
        page.offset = 0
        refreshListOnly()
        if (profilesPanel)
            profilesPanel.refreshList()
    }
    Keys.onPressed: (event) => {
        if (page.mainTab !== 0) return
        if (event.key === Qt.Key_Up) { moveSelection(-1); event.accepted = true }
        else if (event.key === Qt.Key_Down) { moveSelection(1); event.accepted = true }
        else if (event.key === Qt.Key_Left || event.key === Qt.Key_PageUp) {
            if (page.currentPage > 1) {
                goToPage(page.currentPage - 1)
                selectRow(0)
            }
            event.accepted = true
        } else if (event.key === Qt.Key_Right || event.key === Qt.Key_PageDown) {
            if (page.currentPage < page.pageCount) {
                goToPage(page.currentPage + 1)
                selectRow(0)
            }
            event.accepted = true
        } else if (event.key === Qt.Key_B && selected >= 0) {
            toggleBlackRow(rows[selected].form, !!rows[selected].blacklisted); event.accepted = true
        } else if (event.key === Qt.Key_Escape && page.panelOpen) {
            page.panelOpen = false; event.accepted = true
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10
        RowLayout {
            Text {
                text: "Vocabolario"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            StatusChip {
                visible: page.mainTab === 1
                label: doorsPanel.doorInfo || "Porte"
                tone: "accent"
            }
            StatusChip {
                visible: page.mainTab === 3
                label: "Rastrello"
                tone: "accent"
            }
            StatusChip {
                visible: page.mainTab === 0
                label: "Restanti " + page.remainingN
                tip: "Forme italiane ancora usabili (non in blacklist)"
                tone: "accent"
            }
            StatusChip {
                visible: page.mainTab === 0 || page.mainTab === 3
                label: "Escluse " + page.blackN
                tip: "Forme in blacklist"
                tone: page.blackN ? "fail" : "neutral"
            }
            IconButton {
                iconName: "refresh-cw"; tip: "Aggiorna"
                onClicked: {
                    if (page.mainTab === 0) refresh()
                    else if (page.mainTab === 1) doorsPanel.refreshDoors()
                    else if (page.mainTab === 2) {
                        profilesPanel.refreshList()
                        if (profilesPanel.selected >= 0
                            && profilesPanel.rows[profilesPanel.selected])
                            profilesPanel.loadForm(
                                profilesPanel.rows[profilesPanel.selected].form
                            )
                    }
                    else rastrelloPanel.loadFilters()
                }
            }
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 13
            text: cards.card_absent
                  ? ("Verbi senza scheda: " + (cards.verbs_without_card || []).join(", ")
                     + ". Una scheda non verifica il senso.")
                  : ""
        }
        TabBar {
            Layout.fillWidth: true
            currentIndex: page.mainTab
            onCurrentIndexChanged: {
                page.mainTab = currentIndex
                if (currentIndex === 1) doorsPanel.refreshDoors()
                if (currentIndex === 2) profilesPanel.refreshList()
                if (currentIndex === 3) rastrelloPanel.loadFilters()
            }
            TabButton { text: "Elenco parole" }
            TabButton { text: "Porte profilo" }
            TabButton { text: "Schede LMP" }
            TabButton { text: "Rastrello" }
        }

        VocabListPanel {
            id: listPanel
            visible: page.mainTab === 0
            Layout.fillWidth: true
            Layout.fillHeight: true
            pageRef: page
        }

        VocabDoorsPanel {
            id: doorsPanel
            visible: page.mainTab === 1
            Layout.fillWidth: true
            Layout.fillHeight: true
            bridge: page.bridge
        }

        VocabProfilesPanel {
            id: profilesPanel
            visible: page.mainTab === 2
            Layout.fillWidth: true
            Layout.fillHeight: true
            bridge: page.bridge
        }

        VocabRastrelloPanel {
            id: rastrelloPanel
            visible: page.mainTab === 3
            Layout.fillWidth: true
            Layout.fillHeight: true
            bridge: page.bridge
            onExecuted: page.onRastrelloDone()
        }
    }

    BlacklistDrawer {
        anchors.fill: parent
        open: page.panelOpen
        blackN: page.blackN
        categories: page.categories
        onCloseRequested: { page.panelOpen = false; persist() }
        onOpenToggleRequested: { page.panelOpen = !page.panelOpen; persist() }
        onSeedRequested: {
            page.mainTab = 3
            Qt.callLater(function () { rastrelloPanel.loadFilters() })
        }
        onClearRequested: {
            bridge.setVocabList("", "clear_all")
            loadPoolCounters()
            refreshListOnly()
        }
        onCategoryBan: (catId) => page.runCategory(catId, true)
        onCategoryAllow: (catId) => page.runCategory(catId, false)
    }

    Connections {
        target: bridge
        function onDataChanged() {
            if (isStationCurrent())
                refresh()
        }
        function onStationChanged() {
            if (isStationCurrent())
                Qt.callLater(ensureBootLoaded)
        }
        function onJobFinished(kind) { if (kind === "mix" || kind === "quality") refresh() }
        function onNavigateTo(i, phraseId) {
            if (i !== 0)
                return
            var pid = phraseId || ""
            if (pid === "__tab:rastrello" || pid === "__tab:3") {
                page.mainTab = 3
                rastrelloPanel.loadFilters()
            }
        }
    }
    readonly property int stationIndex: 0

    function isStationCurrent() {
        // Usa bridge.station (prefs Python), non parent StackLayout (reparenting Layout).
        return !!(bridge && bridge.station === page.stationIndex)
    }

    function ensureBootLoaded() {
        if (page.bootLoaded || !isStationCurrent())
            return
        page.bootLoaded = true
        refresh()
        page.forceActiveFocus()
    }

    Component.onCompleted: {
        listPanel.kindBox.currentIndex = 1
        listPanel.blBox.currentIndex = 0
        listPanel.showExcluded.checked = false
        page.offset = 0
        page.panelOpen = false
        if (bridge) {
            try {
                var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).vocab || {}
                if (prefs.search) listPanel.search.text = prefs.search
            } catch (e) {}
            cards = JSON.parse(bridge.pipelineOp("oracle_24_seeds", "{}"))
        }
        Qt.callLater(ensureBootLoaded)
    }
}
