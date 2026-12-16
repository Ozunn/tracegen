import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: panel
    property var bridge
    property var filterRows: []
    property var flatRows: []
    property var displayRows: []
    property var letters: []
    property var suggestions: []
    property var invariants: []
    property var savedEnabled: []
    property var collapsed: ({})
    property string searchText: ""
    property string letterFilter: ""
    property string blurb: ""
    property string report: ""
    property string previewText: ""
    property int previewGen: 0
    property int filtersOn: 0
    property int previewNew: 0
    property int previewCovered: 0
    property bool busy: false
    property bool previewBusy: false
    property string policyId: ""
    property int blackN: 0
    property int formsN: 0
    property int phrasesHidden: 0
    property int aliasesSuspended: 0
    property int appliedN: 0
    property int jobPct: 0
    property string jobMsg: ""
    signal executed()

    function loadFilters(resetBaseline) {
        if (!bridge) return
        try {
            var raw = JSON.parse(bridge.listRastrelloFilters(panel.searchText, panel.letterFilter))
            filterRows = raw.rows || []
            flatRows = raw.flat || []
            rebuildDisplay()
            letters = raw.letters || []
            suggestions = raw.suggestions || []
            invariants = raw.invariants || []
            blurb = raw.manifesto_blurb || ""
            policyId = raw.policy_id || ""
            blackN = raw.blacklist_n || 0
            formsN = raw.remaining_n != null ? raw.remaining_n : 0
            phrasesHidden = raw.phrases_hidden || 0
            aliasesSuspended = raw.aliases_suspended || 0
            appliedN = (raw.applied || []).length
            if (resetBaseline === true || panel.savedEnabled.length === 0)
                savedEnabled = enabledIds().slice()
            filtersOn = enabledIds().length
            schedulePreview()
        } catch (e) {
            filterRows = []
            flatRows = []
            displayRows = []
            blurb = "Manifesto rastrello non leggibile."
        }
    }

    function enabledIds() {
        var out = []
        for (var i = 0; i < filterRows.length; i++) {
            var r = filterRows[i]
            if (r.checkable && r.enabled) out.push(r.filter_id)
        }
        return out
    }

    function setFilterEnabled(fid, on) {
        var copy = []
        for (var i = 0; i < filterRows.length; i++) {
            var row = Object.assign({}, filterRows[i])
            if (row.filter_id === fid && row.checkable) row.enabled = !!on
            copy.push(row)
        }
        filterRows = copy
        var keepSaved = panel.savedEnabled.slice()
        persistPrefs()
        try {
            var raw = JSON.parse(bridge.listRastrelloFilters(panel.searchText, panel.letterFilter))
            filterRows = raw.rows || []
            flatRows = raw.flat || []
            rebuildDisplay()
            letters = raw.letters || []
            suggestions = raw.suggestions || []
            filtersOn = enabledIds().length
            appliedN = (raw.applied || []).length
        } catch (e) {}
        panel.savedEnabled = keepSaved
        schedulePreview()
    }

    function rebuildDisplay() {
        var out = []
        var hideBelow = -1
        for (var i = 0; i < flatRows.length; i++) {
            var row = flatRows[i]
            var d = row.depth || 0
            if (hideBelow >= 0) {
                if (d > hideBelow) continue
                hideBelow = -1
            }
            out.push(row)
            if (row.row_kind === "group" && panel.collapsed[row.id])
                hideBelow = d
        }
        displayRows = out
    }

    function toggleGroup(gid) {
        var next = Object.assign({}, panel.collapsed)
        next[gid] = !next[gid]
        panel.collapsed = next
        rebuildDisplay()
    }

    function persistPrefs() {
        if (!bridge) return
        bridge.saveRastrelloPrefs(JSON.stringify(enabledIds()))
    }

    function schedulePreview() {
        panel.previewText = "Aggiorno anteprima… (" + enabledIds().length + " filtri)"
        panel.previewGen += 1
        previewTimer.restart()
    }

    function runPreviewLive() {
        if (!bridge || panel.busy) return
        panel.previewBusy = true
        var ids = enabledIds()
        try {
            var raw = JSON.parse(bridge.previewRastrello(JSON.stringify(ids)))
            panel.previewText = raw.message || "Anteprima pronta"
            panel.filtersOn = raw.filters_on != null ? raw.filters_on : ids.length
            panel.previewNew = raw.new_forms_est || 0
            panel.previewCovered = raw.covered_est || 0
            panel.previewGen += 1
        } catch (e) {
            panel.previewText = "Anteprima: errore di lettura"
        }
        panel.previewBusy = false
    }

    function runRastrello() {
        if (!bridge || panel.busy || bridge.busy) return
        panel.busy = true
        panel.jobPct = 0
        panel.jobMsg = "Avvio rastrello…"
        panel.report = "Rastrello in corso in background…"
        persistPrefs()
        try {
            var start = JSON.parse(bridge.runRastrello(JSON.stringify(enabledIds())))
            if (!start.async && start.ok === false) {
                panel.report = start.reason || start.message || "Rastrello non avviato"
                panel.busy = false
            }
        } catch (e) {
            panel.report = "Rastrello: errore di avvio"
            panel.busy = false
        }
    }

    function onRastrelloJobDone(kind) {
        if (!panel.busy) return
        if (kind !== "rastrello" && kind !== "error") return
        panel.busy = false
        panel.jobPct = kind === "error" ? panel.jobPct : 100
        try {
            var raw = JSON.parse(bridge.lastJson)
            panel.report = raw.message || (raw.ok ? "Rastrello completato" : "Rastrello non riuscito")
            if (raw.cancelled) panel.jobMsg = "Interrotto"
            else panel.jobMsg = "Completato"
        } catch (e) {
            panel.report = "Rastrello: esito non leggibile"
        }
        loadFilters(true)
        executed()
    }

    function cancelSelection() {
        previewTimer.stop()
        var want = {}
        for (var s = 0; s < panel.savedEnabled.length; s++)
            want[panel.savedEnabled[s]] = true
        for (var i = 0; i < filterRows.length; i++) {
            if (filterRows[i].checkable)
                filterRows[i].enabled = !!want[filterRows[i].filter_id]
        }
        filterRows = filterRows.slice()
        persistPrefs()
        panel.report = ""
        loadFilters(false)
    }

    function applySearch(text) {
        panel.searchText = text || ""
        loadFilters(false)
    }

    function applyLetter(ltr) {
        panel.letterFilter = (panel.letterFilter === ltr) ? "" : (ltr || "")
        loadFilters(false)
    }

    function pickSuggestion(row) {
        if (!row) return
        panel.searchText = row.label_it || ""
        searchField.text = panel.searchText
        loadFilters(false)
    }

    Timer {
        id: previewTimer
        interval: 280
        repeat: false
        onTriggered: panel.runPreviewLive()
    }
    Timer {
        id: searchTimer
        interval: 220
        repeat: false
        onTriggered: panel.applySearch(searchField.text)
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 8

        Text {
            text: "Rastrello"
            color: Theme.text
            font.pixelSize: 18
            font.bold: true
            Layout.fillWidth: true
        }
        Text {
            text: panel.blurb + (panel.policyId ? (" · " + panel.policyId) : "")
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }
        RowLayout {
            spacing: 6
            StatusChip { label: "Restanti " + panel.formsN; tone: "accent" }
            StatusChip {
                label: "Escluse " + panel.blackN
                tone: panel.blackN ? "fail" : "neutral"
            }
            StatusChip { label: "Filtri ON " + panel.filtersOn; tone: "neutral" }
            StatusChip {
                label: panel.previewBusy ? "Anteprima…" : ("Nuove +" + panel.previewNew)
                tone: panel.previewNew ? "warn" : "neutral"
            }
            StatusChip {
                label: "Gia' applicati " + panel.appliedN
                tone: panel.appliedN ? "accent" : "neutral"
            }
            Item { Layout.fillWidth: true }
        }

        DarkField {
            id: searchField
            Layout.fillWidth: true
            placeholderText: "Cerca filtro (es. imperativo, oscenità, imperfetto)…"
            onTextChanged: searchTimer.restart()
        }
        Flow {
            Layout.fillWidth: true
            spacing: 6
            Repeater {
                model: panel.suggestions
                delegate: Rectangle {
                    required property var modelData
                    width: sugTxt.implicitWidth + 14
                    height: 24
                    radius: 8
                    color: Theme.elevated
                    border.color: Theme.border
                    Text {
                        id: sugTxt
                        anchors.centerIn: parent
                        text: modelData.label_it || ""
                        color: Theme.textDim
                        font.pixelSize: 11
                    }
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: panel.pickSuggestion(modelData)
                    }
                }
            }
        }
        Row {
            Layout.fillWidth: true
            spacing: 4
            Repeater {
                model: panel.letters
                delegate: Rectangle {
                    required property string modelData
                    width: 22
                    height: 22
                    radius: 4
                    color: panel.letterFilter === modelData ? Theme.accentSoft : Theme.input
                    border.color: panel.letterFilter === modelData ? Theme.accent : Theme.border
                    Text {
                        anchors.centerIn: parent
                        text: modelData
                        color: Theme.text
                        font.pixelSize: 11
                    }
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: panel.applyLetter(modelData)
                    }
                }
            }
        }

        // Albero a sinistra (scroll) + anteprima a destra (canvas fisso)
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 10

            ListView {
                id: treeView
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumWidth: 260
                clip: true
                model: panel.displayRows
                spacing: 4
                boundsBehavior: Flickable.StopAtBounds
                ScrollBar.vertical: ScrollBar {
                    policy: ScrollBar.AsNeeded
                }
                delegate: RastrelloTreeNode {
                    required property var modelData
                    width: treeView.width
                    rowData: modelData
                    panelRef: panel
                    groupCollapsed: !!panel.collapsed[modelData.id]
                }
            }

            VocabRastrelloSide {
                Layout.preferredWidth: 340
                Layout.maximumWidth: 400
                Layout.fillHeight: true
                Layout.minimumWidth: 280
                panelRef: panel
            }
        }

        VocabRastrelloFooter {
            Layout.fillWidth: true
            panelRef: panel
            bridge: panel.bridge
        }
    }

    // Non caricare a Component.onCompleted: il pannello esiste anche con tab
    // Elenco (nascosto) e all'avvio faceva listRastrelloFilters + anteprima Morph,
    // congelando l'intera GUI. Carica solo quando la tab Rastrello e' visibile.
    onVisibleChanged: {
        if (visible && filterRows.length === 0)
            Qt.callLater(function () { panel.loadFilters(true) })
    }
}
