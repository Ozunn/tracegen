import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import "../components"

Item {
    id: page
    property var bridge
    property var rows: []
    property var sources: []
    property var hiddenRows: []
    property var qaFlagIds: ({})
    property int selected: -1
    property int hiddenN: 0
    property int qaFlaggedN: 0
    property int activeN: 0
    // active | hidden | all — default solo attive (ammesse e non blacklist)
    property string visibilityMode: "active"
    property bool onlyQa: false
    property string debugInfo: ""
    property string cascadeMsg: ""
    property string qaMsg: ""
    property bool bootLoaded: false

    function persist() {
        if (!bridge) return
        var id = selected >= 0 && selected < rows.length ? rows[selected].id : ""
        bridge.saveUiPrefs(JSON.stringify({
            library: {
                search: search.text,
                selected_id: id,
                visibility_mode: page.visibilityMode,
                show_hidden: page.visibilityMode !== "active",
                only_qa: page.onlyQa
            }
        }))
    }

    function setVisibility(mode) {
        page.visibilityMode = mode
        refresh()
        persist()
    }

    function refresh() {
        if (!bridge) { rows = []; return }
        try {
            var raw = JSON.parse(bridge.listPhrasesVisibility(search.text, page.visibilityMode))
            var rs = raw.rows || []
            var copy = []
            for (var i = 0; i < rs.length; i++) {
                var pid = rs[i].id || ""
                var qa = !!page.qaFlagIds[pid]
                if (page.onlyQa && !qa) continue
                copy.push({
                    id: pid,
                    n: rs[i].n || (i + 1),
                    text: rs[i].text || "",
                    source: rs[i].source || "",
                    provenance: rs[i].provenance || rs[i].source || "",
                    source_path: rs[i].source_path || "",
                    source_url: rs[i].source_url || "",
                    rights: rs[i].rights || "",
                    black_hits: rs[i].black_hits || [],
                    has_passport: !!rs[i].has_passport || !!rs[i].has_library_lock,
                    cascade_hidden: !!rs[i].cascade_hidden,
                    screen_status: rs[i].screen_status || "",
                    screen_ok: !!rs[i].screen_ok,
                    qa_flags: page.qaFlagIds[pid] || []
                })
            }
            rows = copy
            hiddenN = raw.hidden_n || 0
            activeN = raw.active_n || 0
            hiddenRows = raw.hidden_rows || []
            cascadeMsg = raw.message || ""
            debugInfo = "vista=" + page.visibilityMode + " n=" + rows.length
            var src = JSON.parse(bridge.listSources())
            sources = src.rows || []
            try {
                var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).library || {}
                if (prefs.selected_id) {
                    for (var j = 0; j < rows.length; j++) {
                        if (rows[j].id === prefs.selected_id) { selected = j; break }
                    }
                }
            } catch (e2) {}
        } catch (e) {
            rows = []
            debugInfo = "err " + e
        }
    }

    function loadQaCache() {
        if (!bridge) return
        try {
            var last = JSON.parse(bridge.libraryQaLast())
            var map = {}
            var rr = last.rows || []
            for (var i = 0; i < rr.length; i++) {
                if (rr[i].id) map[rr[i].id] = rr[i].flags || []
            }
            qaFlagIds = map
            qaFlaggedN = rr.length
            var s = last.summary || {}
            if (s.n_flagged !== undefined)
                qaMsg = "Ultima scansione: " + s.n_flagged + " residui ("
                        + (s.visible_flagged || 0) + " ancora in vista)"
        } catch (e) {}
    }

    function runQaScan() {
        if (!bridge) return
        var raw = JSON.parse(bridge.scanLibraryResiduals())
        var map = {}
        var rr = raw.rows || []
        for (var i = 0; i < rr.length; i++) {
            if (rr[i].id) map[rr[i].id] = rr[i].flags || []
        }
        qaFlagIds = map
        qaFlaggedN = rr.length
        qaMsg = (raw.note || "") + " · " + qaFlaggedN + " segnalate ("
                + (raw.visible_flagged || 0) + " visibili)"
        refresh()
    }

    function toggleLock(pid) {
        if (!bridge || !pid) return
        bridge.toggleLibraryLock(pid)
        refresh()
    }

    function selectRow(i) {
        selected = i
        persist()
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
            refresh()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10

        RowLayout {
            Text {
                text: "Libreria pensieri"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            StatusChip {
                label: page.rows.length + " in vista"
                tone: "accent"
            }
            StatusChip {
                label: page.activeN + " attive"
                tone: "neutral"
            }
            StatusChip {
                visible: page.hiddenN > 0
                label: page.hiddenN + " non attive"
                tone: "warn"
            }
            StatusChip {
                visible: page.qaFlaggedN > 0
                label: page.qaFlaggedN + " residui"
                tone: "warn"
            }
            DarkCheckBox {
                text: "Anche non attive"
                checked: page.visibilityMode === "all"
                textColor: Theme.textDim
                Layout.preferredWidth: 150
                onToggled: function (on) {
                    page.setVisibility(on ? "all" : "active")
                }
            }
            DarkCheckBox {
                text: "Solo non attive"
                checked: page.visibilityMode === "hidden"
                textColor: Theme.textDim
                Layout.preferredWidth: 140
                onToggled: function (on) {
                    page.setVisibility(on ? "hidden" : "active")
                }
            }
            DarkCheckBox {
                text: "Solo residui"
                checked: page.onlyQa
                textColor: Theme.textDim
                Layout.preferredWidth: 120
                onToggled: function (on) {
                    page.onlyQa = on
                    refresh(); persist()
                }
            }
            IconButton {
                iconName: "search"
                tip: "Scansiona residui (OCR/garbage) tra le frasi"
                primary: true
                onClicked: page.runQaScan()
            }
            IconButton {
                iconName: "download"
                tip: "Importa file esterni"
                onClicked: openDlg.open()
            }
            IconButton {
                iconName: "plus"
                tip: "Carica tutte le sorgenti validate"
                onClicked: { bridge.importAllValidatedSources(); refresh() }
            }
            IconButton {
                iconName: "refresh-cw"
                tip: "Aggiorna elenco"
                onClicked: refresh()
            }
        }

        Text {
            text: "Di default vedi solo le frasi attive (ammesse e non bloccate). "
                  + "«Anche non attive» le aggiunge; «Solo non attive» mostra soltanto quelle. "
                  + "Lock Libreria salva una frase verso Alias."
                  + (page.cascadeMsg ? (" · " + page.cascadeMsg) : "")
                  + (page.qaMsg ? (" · " + page.qaMsg) : "")
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }

        LibrarySourcesStrip {
            bridge: page.bridge
            sources: page.sources
            onImported: page.refresh()
        }

        LibraryFase7Panel {
            bridge: page.bridge
        }

        DarkField {
            id: search
            placeholderText: "Cerca nel testo o provenienza…"
            Layout.fillWidth: true
            onTextChanged: { refresh(); persist() }
        }

        SplitView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            orientation: Qt.Horizontal
            handle: Rectangle { implicitWidth: 4; color: Theme.border }

            Rectangle {
                SplitView.preferredWidth: parent.width * 0.42
                SplitView.minimumWidth: 240
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ListView {
                    id: list
                    anchors.fill: parent
                    anchors.margins: 6
                    clip: true
                    model: page.rows
                    delegate: Rectangle {
                        required property var modelData
                        required property int index
                        width: list.width
                        height: 54
                        radius: 6
                        color: page.selected === index ? Theme.accentSoft : (index % 2 ? Theme.elevated : "transparent")
                        border.color: page.selected === index ? Theme.accent : "transparent"
                        MouseArea {
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: page.selectRow(index)
                        }
                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 8
                            opacity: modelData.cascade_hidden ? 0.45 : 1.0
                            Text {
                                text: String(modelData.n)
                                color: Theme.accent
                                font.bold: true
                                Layout.preferredWidth: 36
                            }
                            Text {
                                Layout.fillWidth: true
                                text: modelData.text
                                color: modelData.cascade_hidden ? Theme.textDim : Theme.text
                                elide: Text.ElideRight
                                font.pixelSize: 13
                            }
                            StatusChip {
                                visible: (modelData.qa_flags || []).length > 0
                                label: "residuo"
                                tone: "warn"
                            }
                            StatusChip {
                                visible: !!modelData.has_passport
                                label: "lock"
                                tone: "accent"
                            }
                            StatusChip {
                                label: (modelData.provenance || modelData.source || "").slice(0, 16)
                                tone: "neutral"
                            }
                        }
                    }
                }
                Text {
                    anchors.centerIn: parent
                    visible: page.rows.length === 0
                    text: "Nessuna frase.\nCarica una sorgente sopra.\n" + page.debugInfo
                    color: Theme.textDim
                    horizontalAlignment: Text.AlignHCenter
                }
            }

            LibraryPreviewPane {
                SplitView.fillWidth: true
                page: page
            }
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
        refresh()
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
        function onNavigateTo(i, phraseId) {
            if (i !== 1) return
            refresh()
            for (var j = 0; j < rows.length; j++) {
                if (rows[j].id === phraseId) { selectRow(j); break }
            }
        }
    }

    Component.onCompleted: {
        if (bridge) {
            try {
                var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).library || {}
                if (prefs.search) search.text = prefs.search
                // Default sempre "active" se manca; non riaprire "tutte" da vecchio show_hidden
                if (prefs.visibility_mode === "hidden" || prefs.visibility_mode === "all"
                        || prefs.visibility_mode === "active")
                    page.visibilityMode = prefs.visibility_mode
                else
                    page.visibilityMode = "active"
                if (prefs.only_qa) page.onlyQa = !!prefs.only_qa
            } catch (e) {
                page.visibilityMode = "active"
            }
            page.loadQaCache()
        }
        Qt.callLater(ensureBootLoaded)
    }
}
