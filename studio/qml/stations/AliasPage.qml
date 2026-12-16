import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import "../components"

Item {
    id: page
    property var bridge
    property var rows: []
    property int selected: -1
    property int hiddenN: 0
    property bool showHidden: false
    property bool editMode: false
    property string draftInfo: ""
    property string previewBody: "Seleziona una riga"
    property string cascadeMsg: ""
    property bool bootLoaded: false
    property var cross: ({})

    function persist() {
        if (!bridge) return
        var id = selected >= 0 && selected < rows.length ? rows[selected].id : ""
        bridge.saveUiPrefs(JSON.stringify({
            alias: { search: search.text, selected_id: id, show_hidden: page.showHidden }
        }))
    }

    function refresh() {
        if (!bridge) { rows = []; return }
        var raw = JSON.parse(bridge.listPairsCascade(search.text, page.showHidden))
        var rs = raw.rows || []
        var copy = []
        for (var i = 0; i < rs.length; i++) {
            copy.push({
                id: rs[i].id || "",
                n: rs[i].n || (i + 1),
                original: rs[i].original || "",
                alias: rs[i].alias || "",
                display: rs[i].display || rs[i].alias || "",
                status: rs[i].status || "",
                linked: !!rs[i].linked,
                locked: !!rs[i].locked,
                too_similar: !!rs[i].too_similar,
                similarity: rs[i].similarity || 0,
                reason: rs[i].reason || "",
                note: rs[i].note || "",
                source_path: rs[i].source_path || "",
                provenance: rs[i].provenance || "",
                black_hits: rs[i].black_hits || [],
                cascade_hidden: !!rs[i].cascade_hidden,
                suspended_black: !!rs[i].suspended_black
            })
        }
        rows = copy
        hiddenN = raw.hidden_n || 0
        cascadeMsg = raw.message || ""
        try {
            var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).alias || {}
            if (prefs.selected_id) {
                for (var j = 0; j < rows.length; j++) {
                    if (rows[j].id === prefs.selected_id) {
                        selected = j
                        previewPane.editAlias.text = rows[j].alias
                        break
                    }
                }
            }
        } catch (e) {}
        if (selected >= rows.length) selected = -1
        if (selected < 0 && rows.length > 0) selectRow(0)
        else if (selected >= 0) {
            previewPane.editAlias.text = rows[selected].alias || ""
            syncPreview()
        } else {
            syncPreview()
        }
    }

    function selectRow(i) {
        selected = i
        page.editMode = false
        if (i >= 0 && i < rows.length) previewPane.editAlias.text = rows[i].alias || ""
        syncPreview()
        persist()
    }

    function syncPreview() {
        if (selected < 0 || selected >= rows.length) {
            previewBody = "Seleziona una riga"
            return
        }
        var r = rows[selected]
        var alias = (r.alias || "").trim()
        // Sempre la frase: alias se c'e', altrimenti originale (anche se Da rivedere)
        previewBody = alias.length > 0 ? alias : (r.original || "")
    }

    function previewText() {
        return previewBody
    }

    function reasonTip(r) {
        if (!r) return ""
        var reason = r.reason || ""
        if (reason === "too_similar_to_source")
            return "Troppo simile all'originale: nessuna bozza automatica. Usa matita o lucchetto."
        if (reason === "troppo_complessa")
            return "Frase troppo complessa per la regola automatica: serve revisione."
        if (reason === "empty")
            return "Testo originale vuoto."
        if (r.note) return r.note
        if (r.too_similar)
            return "Troppo simile all'originale: nessuna bozza automatica."
        if (r.status === "DA_RIVEDERE")
            return "Da rivedere: manca un alias approvato o la bozza non e' affidabile."
        return ""
    }

    function statusTone(st) {
        if (st === "APPROVATO_AUTORE") return "pass"
        if (st === "DA_RIVEDERE" || st === "SOSPESO_BLACK") return "warn"
        if (st === "MISSING" || !st) return "fail"
        return "neutral"
    }

    function statusLabel(st) {
        if (st === "APPROVATO_AUTORE") return "Approvato"
        if (st === "DA_RIVEDERE") return "Da rivedere"
        if (st === "BOZZA") return "Bozza"
        if (st === "MISSING") return "Mancante"
        if (st === "SOSPESO_BLACK") return "Sospeso (black)"
        return st || "—"
    }

    function toggleLock() {
        if (selected < 0) return
        var want = !rows[selected].locked
        bridge.setAliasLocked(rows[selected].id, want)
        refresh()
    }

    FileDialog {
        id: exportDlg
        fileMode: FileDialog.SaveFile
        nameFilters: ["JSONL (*.jsonl)"]
        onAccepted: {
            var p = selectedFile.toString().replace("file:///", "").replace("file://", "")
            bridge.exportAliasBatch(p)
        }
    }
    FileDialog {
        id: importDlg
        fileMode: FileDialog.OpenFile
        nameFilters: ["JSONL (*.jsonl)"]
        onAccepted: {
            var p = selectedFile.toString().replace("file:///", "").replace("file://", "")
            bridge.importAliasBatch(p)
            refresh()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10
        RowLayout {
            Text {
                text: "Alias"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            StatusChip {
                visible: page.hiddenN > 0 || page.showHidden
                label: page.hiddenN + " nascosti"
                tone: page.hiddenN ? "warn" : "neutral"
            }
            DarkCheckBox {
                text: "Mostra nascosti"
                checked: page.showHidden
                textColor: Theme.textDim
                Layout.preferredWidth: 150
                onToggled: function (on) {
                    page.showHidden = on
                    refresh(); persist()
                }
            }
            IconButton {
                iconName: "sparkles"
                tip: "Genera bozze (salta lucchetti; niente troppo-simili)"
                primary: true
                onClicked: {
                    var raw = JSON.parse(bridge.autoDraftAliases())
                    page.draftInfo = raw.message || (
                        "Bozze " + (raw.drafted || 0)
                        + " · da rivedere " + (raw.da_rivedere || 0)
                        + " · troppo simili " + (raw.skipped_too_similar || 0)
                        + " · bloccati " + (raw.skipped_locked || 0)
                    )
                    refresh()
                }
            }
            IconButton { iconName: "upload"; tip: "Esporta batch"; onClicked: exportDlg.open() }
            IconButton { iconName: "download"; tip: "Importa batch"; onClicked: importDlg.open() }
            IconButton { iconName: "refresh-cw"; tip: "Aggiorna"; onClicked: refresh() }
        }
        Text {
            text: "Anteprima come Libreria. Matita = modifica. Lucchetto = non rigenerare e usa questo testo nelle fasi successive."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 13
            text: cross.crossed
                  ? ("I semi non sono alias. Non è ammesso: " + cross.crossed)
                  : ""
        }
        Text {
            visible: page.draftInfo.length > 0
            text: page.draftInfo
            color: Theme.warn
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }
        DarkField {
            id: search
            placeholderText: "Cerca originale o alias…"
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
                        height: 58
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
                            Text {
                                text: String(modelData.n)
                                color: Theme.accent
                                font.bold: true
                                Layout.preferredWidth: 32
                            }
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 2
                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.original
                                    color: Theme.text
                                    elide: Text.ElideRight
                                    font.pixelSize: 12
                                }
                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.alias || (modelData.locked ? "(originale bloccato)" : "(senza alias)")
                                    color: Theme.textDim
                                    elide: Text.ElideRight
                                    font.pixelSize: 11
                                }
                            }
                            StatusChip {
                                visible: modelData.locked
                                label: "lock"
                                tone: "pass"
                            }
                            StatusChip {
                                visible: modelData.too_similar && !modelData.locked
                                label: "~uguale"
                                tone: "warn"
                                tip: page.reasonTip(modelData)
                            }
                            StatusChip {
                                label: page.statusLabel(modelData.status)
                                tone: page.statusTone(modelData.status)
                                tip: page.reasonTip(modelData)
                            }
                        }
                    }
                }
            }

            AliasPreviewPane {
                id: previewPane
                SplitView.fillWidth: true
                page: page
            }
        }
    }

    readonly property int stationIndex: 2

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
            if (i !== 2) return
            refresh()
            for (var j = 0; j < rows.length; j++) {
                if (rows[j].id === phraseId) { selectRow(j); break }
            }
        }
    }

    Component.onCompleted: {
        if (bridge) {
            try {
                var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).alias || {}
                if (prefs.search) search.text = prefs.search
            } catch (e) {}
            cross = JSON.parse(bridge.pipelineOp("oracle_24_cross", "{}"))
        }
        Qt.callLater(ensureBootLoaded)
    }
}
