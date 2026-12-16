import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import "../components"
import "libraryPhraseFilter.js" as PhraseFilter

Item {
    id: page
    objectName: "libraryPage"
    property var bridge
    property var rows: []
    property var sources: []
    property var hiddenRows: []
    property var qaFlagIds: ({})
    property var current: null
    property string currentId: ""
    property int selected: -1
    property int hiddenN: 0
    property int qaFlaggedN: 0
    property int activeN: 0
    property string visibilityMode: "active"
    property bool onlyQa: false
    property string debugInfo: ""
    property string qaIdBlob: ""
    property int qaInView: 0
    property string viewNote: ""
    property string searchText: ""
    property bool bootLoaded: false
    property bool prefsReady: false
    // 0 Sorgenti · 1 Frasi · 2 Pulizia · 3 Blacklist
    property int mainTab: 1
    // Salto Frasi → Pulizia con frase precaricata
    property string puliziaFocusId: ""
    property string puliziaFocusText: ""
    property int puliziaFocusTick: 0

    function persist() {
        if (!prefsReady || !bridge) return
        var id = page.currentId || ""
        bridge.saveUiPrefs(JSON.stringify({
            library: {
                search: page.searchText,
                selected_id: id,
                visibility_mode: page.visibilityMode,
                show_hidden: page.visibilityMode !== "active",
                only_qa: page.onlyQa,
                main_tab: page.mainTab
            }
        }))
    }

    function setVisibility(mode) {
        page.visibilityMode = mode
        refresh()
        persist()
    }

    function clearSelection() {
        selected = -1
        current = null
        currentId = ""
        if (browsePane)
            browsePane.presentSelection()
        persist()
    }

    function selectRow(i) {
        if (i < 0 || i >= rows.length) {
            clearSelection()
            return
        }
        current = Object.assign({}, rows[i])
        currentId = current.id || ""
        selected = i
        if (browsePane)
            browsePane.presentSelection()
        persist()
    }

    function restoreSelection(preferredId) {
        var want = preferredId || page.currentId || ""
        if (want) {
            for (var j = 0; j < rows.length; j++) {
                if (rows[j].id === want) {
                    selectRow(j)
                    return
                }
            }
        }
        if (rows.length > 0)
            selectRow(0)
        else
            clearSelection()
    }

    function openInPulizia(pid, text) {
        page.puliziaFocusId = pid || ""
        page.puliziaFocusText = text || ""
        page.puliziaFocusTick = page.puliziaFocusTick + 1
        page.mainTab = 2
        page.persist()
    }

    function refreshSources() {
        if (!bridge) return
        try {
            var src = JSON.parse(bridge.listSources())
            sources = src.rows || []
        } catch (e) {}
    }

    function refreshPhrases() {
        if (!bridge) { rows = []; return }
        var keepId = page.currentId || ""
        try {
            var raw = JSON.parse(bridge.listPhrasesVisibility(page.searchText, page.visibilityMode))
            var got = PhraseFilter.takeRows(
                raw.rows || [], page.qaIdBlob, page.qaFlagIds, page.onlyQa
            )
            rows = got.rows
            hiddenN = raw.hidden_n || 0
            activeN = raw.active_n || 0
            hiddenRows = raw.hidden_rows || []
            qaInView = got.qaHit
            viewNote = PhraseFilter.viewNote(
                page.visibilityMode, page.onlyQa, rows.length,
                activeN, hiddenN, qaFlaggedN, got.qaHit
            )
            if (raw.diagnostic_note)
                viewNote = viewNote + " " + raw.diagnostic_note
            debugInfo = viewNote
            restoreSelection(keepId)
        } catch (e) {
            rows = []
            qaInView = 0
            viewNote = "Elenco non letto"
            debugInfo = viewNote
        }
    }

    function refresh() {
        // Carica solo cio' che serve alla scheda corrente (niente doppio lavoro UI).
        if (page.mainTab === 1)
            refreshPhrases()
        else
            refreshSources()
    }

    function refreshAfterMutation() {
        // Dopo import/delete: invalida entrambe le viste.
        refreshSources()
        if (page.mainTab === 1 || page.mainTab === 3)
            refreshPhrases()
    }

    function loadQaCache() {
        if (!bridge) return
        try {
            var last = JSON.parse(bridge.libraryQaLast())
            var packed = PhraseFilter.packQa(last.rows || [])
            qaFlagIds = packed.map
            qaIdBlob = packed.blob
            qaFlaggedN = packed.n
        } catch (e) {}
    }

    function runQaScan() {
        if (!bridge) return
        var raw = JSON.parse(bridge.scanLibraryResiduals())
        var packed = PhraseFilter.packQa(raw.rows || [])
        qaFlagIds = packed.map
        qaIdBlob = packed.blob
        qaFlaggedN = packed.n
        refreshPhrases()
    }

    function toggleLock(pid) {
        if (!bridge || !pid) return
        // dataChanged dal bridge aggiorna la lista (niente secondo refresh).
        bridge.toggleLibraryLock(pid)
    }

    function banPhrase(pid, text) {
        if (!bridge || !pid) return
        bridge.phraseBlacklistAdd(pid, text || "")
        bridge.removePhrase(pid)
        clearSelection()
    }

    FileDialog {
        id: openDlg
        title: "Importa libreria frasi"
        fileMode: FileDialog.OpenFiles
        nameFilters: ["Testo/JSONL/CSV (*.txt *.jsonl *.csv *.json *.md)"]
        onAccepted: {
            var paths = []
            for (var i = 0; i < selectedFiles.length; i++)
                paths.push(selectedFiles[i].toString().replace("file:///", "").replace("file://", ""))
            bridge.importFiles(JSON.stringify(paths))
            refreshAfterMutation()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 8

        RowLayout {
            Text {
                text: "Libreria pensieri"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            StatusChip { label: page.rows.length + " in vista"; tone: "accent" }
            StatusChip { label: page.activeN + " ammesse"; tone: "neutral" }
            StatusChip {
                visible: page.hiddenN > 0
                label: page.hiddenN + " non attive"
                tone: "warn"
            }
            StatusChip {
                visible: page.qaFlaggedN > 0
                label: page.qaInView + "/" + page.qaFlaggedN + " residui"
                tone: "warn"
            }
            IconButton {
                iconName: "download"
                tip: "Importa file esterni"
                onClicked: openDlg.open()
            }
            IconButton {
                iconName: "plus"
                tip: "Importa tutte le sorgenti validate"
                onClicked: { bridge.importAllValidatedSources(); refreshAfterMutation() }
            }
        }

        LibrarySeedBanner {
            Layout.fillWidth: true
            bridge: page.bridge
        }

        TabBar {
            id: tabs
            Layout.fillWidth: true
            currentIndex: page.mainTab
            onCurrentIndexChanged: {
                page.mainTab = currentIndex
                if (!page.prefsReady) return
                if (currentIndex === 0)
                    Qt.callLater(function () { sourcesPane.refresh() })
                else if (currentIndex === 1)
                    Qt.callLater(function () { page.refreshPhrases() })
                else if (currentIndex === 2)
                    Qt.callLater(function () { puliziaPane.ensureReady() })
                else if (currentIndex === 3)
                    Qt.callLater(function () { blPanel.refresh() })
                page.persist()
            }
            background: Rectangle {
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
            }
            LibraryDarkTabButton { text: "Sorgenti" }
            LibraryDarkTabButton { text: "Frasi" }
            LibraryDarkTabButton { text: "Pulizia" }
            LibraryDarkTabButton { text: "Blacklist frasi" }
        }

        LibrarySourcesPane {
            id: sourcesPane
            visible: page.mainTab === 0
            Layout.fillWidth: true
            Layout.fillHeight: true
            page: page
        }

        LibraryBrowsePane {
            id: browsePane
            objectName: "libraryBrowse"
            visible: page.mainTab === 1
            Layout.fillWidth: true
            Layout.fillHeight: true
            page: page
        }

        LibraryPuliziaPanel {
            id: puliziaPane
            visible: page.mainTab === 2
            Layout.fillWidth: true
            Layout.fillHeight: true
            bridge: page.bridge
            page: page
            focusId: page.puliziaFocusId
            focusText: page.puliziaFocusText
            focusTick: page.puliziaFocusTick
        }

        LibraryPhraseBlacklistPanel {
            id: blPanel
            visible: page.mainTab === 3
            Layout.fillWidth: true
            Layout.fillHeight: true
            bridge: page.bridge
        }
    }

    readonly property int stationIndex: 1

    function isStationCurrent() {
        return !!(bridge && bridge.station === page.stationIndex)
    }

    function ensureBootLoaded() {
        if (page.bootLoaded || !isStationCurrent())
            return
        page.bootLoaded = true
        if (page.mainTab === 1)
            Qt.callLater(refreshPhrases)
        else
            Qt.callLater(function () { sourcesPane.refresh() })
    }

    Connections {
        target: bridge
        function onDataChanged() {
            if (!isStationCurrent())
                return
            // Differisci: evita cascata sync su UI thread durante i job.
            Qt.callLater(function () {
                if (page.mainTab === 1)
                    page.refreshPhrases()
                else if (page.mainTab === 0)
                    page.refreshSources()
            })
        }
        function onStationChanged() {
            if (isStationCurrent())
                Qt.callLater(ensureBootLoaded)
        }
        function onNavigateTo(i, phraseId) {
            if (i !== 1) return
            page.mainTab = 1
            Qt.callLater(function () {
                page.refreshPhrases()
                page.restoreSelection(phraseId)
            })
        }
    }

    Component.onCompleted: {
        if (bridge) {
            try {
                var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).library || {}
                if (prefs.selected_id) page.currentId = String(prefs.selected_id)
                if (prefs.search) page.searchText = prefs.search
                if (prefs.visibility_mode === "hidden" || prefs.visibility_mode === "all"
                        || prefs.visibility_mode === "active")
                    page.visibilityMode = prefs.visibility_mode
                else
                    page.visibilityMode = "active"
                if (prefs.only_qa) page.onlyQa = !!prefs.only_qa
                if (prefs.main_tab !== undefined)
                    page.mainTab = Math.max(0, Math.min(3, prefs.main_tab | 0))
                else
                    page.mainTab = 1
            } catch (e) {
                page.visibilityMode = "active"
                page.mainTab = 1
            }
            page.loadQaCache()
        }
        page.prefsReady = true
        Qt.callLater(ensureBootLoaded)
    }
}
