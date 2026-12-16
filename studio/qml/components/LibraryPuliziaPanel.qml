import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: panel
    property var bridge
    property var page
    property string focusId: ""
    property string focusText: ""
    property int focusTick: 0
    property var anomalies: []
    property var selectedMap: ({})
    property int selectedCount: 0
    property int detailIndex: -1
    property string statusText: ""
    property string kindFilter: "tutte"
    property bool scanning: false
    property bool advancedOpen: false
    property bool readyOnce: false

    readonly property var detail: {
        if (detailIndex < 0 || detailIndex >= anomalies.length)
            return null
        return anomalies[detailIndex]
    }

    function recountSelected() {
        var n = 0
        var m = selectedMap || {}
        for (var k in m) {
            if (m[k]) n++
        }
        selectedCount = n
    }

    function setChecked(pid, on) {
        var m = Object.assign({}, selectedMap || {})
        if (on) m[pid] = true
        else delete m[pid]
        selectedMap = m
        recountSelected()
    }

    function clearChecks() {
        selectedMap = ({})
        selectedCount = 0
    }

    function selectAllVisible() {
        var m = Object.assign({}, selectedMap || {})
        for (var i = 0; i < anomalies.length; i++) {
            var r = anomalies[i]
            if (kindFilter !== "tutte" && r.kind !== kindFilter)
                continue
            m[r.id] = true
        }
        selectedMap = m
        recountSelected()
    }

    function loadLast() {
        if (!bridge) return
        try {
            var o = JSON.parse(bridge.libraryAnomaliesLast())
            anomalies = o.rows || []
            statusText = anomalies.length
                    ? ("Ultima scansione: " + anomalies.length + " anomale")
                    : "Nessuna scansione ancora. Premi Scansiona libreria."
        } catch (e) {
            statusText = "err " + e
        }
    }

    function runScan() {
        if (!bridge || scanning) return
        scanning = true
        statusText = "Scansione in corso su tutta la Libreria…"
        Qt.callLater(function () {
            try {
                var o = JSON.parse(bridge.scanLibraryAnomalies())
                anomalies = o.rows || []
                clearChecks()
                detailIndex = anomalies.length ? 0 : -1
                statusText = "Trovate " + (o.n_anomalies || 0)
                        + " anomale su " + (o.n_phrases || 0) + " frasi."
            } catch (e) {
                statusText = "err " + e
            }
            scanning = false
        })
    }

    function ensureReady() {
        if (!readyOnce) {
            readyOnce = true
            loadLast()
        }
        applyFocusFromFrasi()
    }

    function applyFocusFromFrasi() {
        if (!focusId && !focusText)
            return
        var found = -1
        for (var i = 0; i < anomalies.length; i++) {
            if (anomalies[i].id === focusId) {
                found = i
                break
            }
        }
        if (found >= 0) {
            detailIndex = found
        } else if (focusText) {
            anomalies = [{
                id: focusId || "focus",
                n: "?",
                text: focusText,
                text_preview: focusText.slice(0, 220),
                flags: ["da_frasi"],
                kind: "manuale",
                black_hits: [],
                has_library_lock: false,
                screen_ok: true,
                cascade_hidden: false,
                provenance: "",
                rights: ""
            }].concat(anomalies)
            detailIndex = 0
            statusText = "Frase da Frasi pronta. Analizza o scansiona tutta."
        }
        if (focusText && fase7)
            Qt.callLater(function () { fase7.prefill(focusText) })
    }

    onFocusTickChanged: applyFocusFromFrasi()

    function analyzeDetail() {
        if (!detail || !bridge) return
        var t = detail.text || detail.text_preview || ""
        advancedOpen = true
        if (fase7) {
            fase7.prefill(t)
            fase7.runAnalizza()
        }
    }

    function banOne(pid, text) {
        if (!bridge || !pid) return
        bridge.phraseBlacklistAdd(pid, text || "")
        bridge.removePhrase(pid)
        dropIds([pid])
    }

    function lockOne(pid) {
        if (!bridge || !pid) return
        bridge.toggleLibraryLock(pid)
        statusText = "Lock aggiornato"
    }

    function dropIds(ids) {
        var drop = {}
        for (var i = 0; i < ids.length; i++) drop[ids[i]] = true
        var next = []
        for (var j = 0; j < anomalies.length; j++) {
            if (!drop[anomalies[j].id])
                next.push(anomalies[j])
        }
        anomalies = next
        clearChecks()
        detailIndex = anomalies.length ? Math.min(Math.max(0, detailIndex), anomalies.length - 1) : -1
    }

    function selectedIds() {
        var out = []
        var m = selectedMap || {}
        for (var i = 0; i < anomalies.length; i++) {
            if (m[anomalies[i].id]) out.push(anomalies[i].id)
        }
        return out
    }

    function bulkBan() {
        var ids = selectedIds()
        if (!ids.length) return
        for (var i = 0; i < ids.length; i++) {
            var id = ids[i]
            var txt = ""
            for (var j = 0; j < anomalies.length; j++) {
                if (anomalies[j].id === id) {
                    txt = anomalies[j].text || anomalies[j].text_preview || ""
                    break
                }
            }
            bridge.phraseBlacklistAdd(id, txt)
            bridge.removePhrase(id)
        }
        dropIds(ids)
        statusText = "Rimosse " + ids.length + " frasi."
    }

    function bulkLock() {
        var ids = selectedIds()
        for (var i = 0; i < ids.length; i++)
            bridge.toggleLibraryLock(ids[i])
        statusText = "Lock su " + ids.length + " frasi."
        clearChecks()
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 8

        RowLayout {
            spacing: 8
            Text {
                text: "Pulizia"
                color: Theme.text
                font.pixelSize: 18
                font.bold: true
            }
            StatusChip {
                label: anomalies.length + " in elenco"
                tone: anomalies.length ? "warn" : "neutral"
            }
            StatusChip {
                visible: selectedCount > 0
                label: selectedCount + " selezionate"
                tone: "accent"
            }
            Item { Layout.fillWidth: true }
            PrimaryButton {
                text: scanning ? "Scansione…" : "Scansiona libreria"
                enabled: !scanning && !!bridge
                font.pixelSize: 12
                padding: 10
                onClicked: panel.runScan()
            }
            GhostButton {
                text: advancedOpen ? "Nascondi OCR" : "Strumenti OCR"
                font.pixelSize: 11
                padding: 8
                onClicked: advancedOpen = !advancedOpen
            }
        }

        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: statusText || "Scansiona tutta la Libreria. Poi decidi una per una o in gruppo."
        }

        RowLayout {
            visible: anomalies.length > 0
            spacing: 6
            Repeater {
                model: [
                    { k: "tutte", l: "Tutte" },
                    { k: "ocr", l: "OCR" },
                    { k: "dialogo", l: "Dialogo" },
                    { k: "screen", l: "Screen" }
                ]
                delegate: GhostButton {
                    required property var modelData
                    text: modelData.l
                    font.pixelSize: 11
                    padding: 6
                    onClicked: panel.kindFilter = modelData.k
                }
            }
            Item { Layout.fillWidth: true }
            GhostButton {
                text: "Seleziona filtrate"
                font.pixelSize: 11
                padding: 6
                onClicked: panel.selectAllVisible()
            }
            GhostButton {
                text: "Pulisci selezione"
                font.pixelSize: 11
                padding: 6
                onClicked: panel.clearChecks()
            }
            PrimaryButton {
                text: "Elimina selezionate"
                enabled: selectedCount > 0
                font.pixelSize: 11
                padding: 6
                onClicked: panel.bulkBan()
            }
            GhostButton {
                text: "Lock selezionate"
                enabled: selectedCount > 0
                font.pixelSize: 11
                padding: 6
                onClicked: panel.bulkLock()
            }
        }

        SplitView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            orientation: Qt.Horizontal
            handle: Rectangle { implicitWidth: 4; color: Theme.border }

            LibraryPuliziaList {
                SplitView.preferredWidth: parent.width * 0.42
                SplitView.minimumWidth: 240
                SplitView.fillHeight: true
                anomalies: panel.anomalies
                kindFilter: panel.kindFilter
                selectedMap: panel.selectedMap
                detailIndex: panel.detailIndex
                onRowClicked: function (i) { panel.detailIndex = i }
                onCheckToggled: function (pid, on) { panel.setChecked(pid, on) }
            }

            LibraryPuliziaDetail {
                SplitView.fillWidth: true
                SplitView.minimumWidth: 280
                SplitView.fillHeight: true
                detail: panel.detail
                page: panel.page
                onAnalyze: panel.analyzeDetail()
                onLockClicked: if (panel.detail) panel.lockOne(panel.detail.id)
                onBanClicked: if (panel.detail)
                    panel.banOne(panel.detail.id, panel.detail.text || "")
                onShowInFrasi: {
                    if (!panel.detail || !panel.page) return
                    panel.page.mainTab = 1
                    Qt.callLater(function () {
                        panel.page.refreshPhrases()
                        panel.page.restoreSelection(panel.detail.id)
                    })
                }
            }
        }

        LibraryFase7Panel {
            id: fase7
            visible: advancedOpen
            Layout.fillWidth: true
            Layout.preferredHeight: advancedOpen ? 280 : 0
            bridge: panel.bridge
            compact: true
        }
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(ensureReady)
    }
}
