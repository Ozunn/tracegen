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
    property int selected: -1
    property string debugInfo: ""

    function persist() {
        if (!bridge) return
        var id = selected >= 0 && selected < rows.length ? rows[selected].id : ""
        bridge.saveUiPrefs(JSON.stringify({
            library: { search: search.text, selected_id: id }
        }))
    }

    function refresh() {
        if (!bridge) { rows = []; return }
        try {
            var raw = JSON.parse(bridge.listPhrases(search.text))
            var rs = raw.rows || []
            var copy = []
            for (var i = 0; i < rs.length; i++) {
                copy.push({
                    id: rs[i].id || "",
                    n: rs[i].n || (i + 1),
                    text: rs[i].text || "",
                    source: rs[i].source || "",
                    provenance: rs[i].provenance || rs[i].source || "",
                    source_path: rs[i].source_path || "",
                    source_url: rs[i].source_url || "",
                    rights: rs[i].rights || ""
                })
            }
            rows = copy
            debugInfo = "ok n=" + rows.length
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
            StatusChip { label: page.rows.length + " frasi"; tone: "accent" }
            IconButton {
                iconName: "download"
                tip: "Importa file esterni"
                primary: true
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
            text: "Sorgenti validate (clic = carica). Cartella = Esplora risorse. Lista + anteprima."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 78
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            Flickable {
                anchors.fill: parent
                anchors.margins: 8
                contentWidth: srcRow.width
                clip: true
                Row {
                    id: srcRow
                    spacing: 8
                    Repeater {
                        model: page.sources
                        delegate: Rectangle {
                            width: 230
                            height: 58
                            radius: 8
                            color: srcArea.containsMouse ? Theme.hover : Theme.elevated
                            border.color: modelData.exists ? Theme.accent : Theme.fail
                            opacity: modelData.exists ? 1 : 0.55
                            Column {
                                anchors.fill: parent
                                anchors.margins: 8
                                anchors.rightMargin: 36
                                spacing: 2
                                Text {
                                    text: modelData.title || modelData.id
                                    color: Theme.text
                                    font.pixelSize: 12
                                    elide: Text.ElideRight
                                    width: parent.width
                                }
                                Text {
                                    text: (modelData.provenance || modelData.rights || "").slice(0, 42)
                                    color: Theme.textDim
                                    font.pixelSize: 10
                                    elide: Text.ElideRight
                                    width: parent.width
                                }
                            }
                            MouseArea {
                                id: srcArea
                                anchors.fill: parent
                                anchors.rightMargin: 34
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                enabled: !!modelData.exists
                                onClicked: {
                                    bridge.importCatalogSource(modelData.id)
                                    refresh()
                                }
                            }
                            IconButton {
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                anchors.rightMargin: 4
                                iconName: "folder"
                                tip: "Apri cartella in Esplora risorse"
                                onClicked: bridge.openSourcePath(modelData.path || "")
                            }
                            ToolTip.visible: srcArea.containsMouse
                            ToolTip.text: (modelData.description || "") + "\n" + (modelData.path || "")
                            ToolTip.delay: 400
                        }
                    }
                }
            }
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
                            Text {
                                text: String(modelData.n)
                                color: Theme.accent
                                font.bold: true
                                Layout.preferredWidth: 36
                            }
                            Text {
                                Layout.fillWidth: true
                                text: modelData.text
                                color: Theme.text
                                elide: Text.ElideRight
                                font.pixelSize: 13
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

            Rectangle {
                SplitView.fillWidth: true
                color: Theme.panel
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 10
                    Text {
                        text: page.selected >= 0 ? ("Frase #" + page.rows[page.selected].n) : "Anteprima"
                        color: Theme.text
                        font.pixelSize: 16
                    }
                    ScrollView {
                        id: libPreviewScroll
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        contentWidth: availableWidth
                        Text {
                            width: libPreviewScroll.availableWidth
                            wrapMode: Text.WordWrap
                            text: page.selected >= 0 ? page.rows[page.selected].text : "Seleziona una frase a sinistra"
                            color: Theme.text
                            font.pixelSize: 18
                            font.family: Theme.serifFont
                        }
                    }
                    Text {
                        visible: page.selected >= 0
                        text: "Provenienza: " + (page.rows[page.selected].provenance || page.rows[page.selected].source || "—")
                              + (page.rows[page.selected].rights ? (" · " + page.rows[page.selected].rights) : "")
                        color: Theme.textDim
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                        font.pixelSize: 11
                    }
                    RowLayout {
                        visible: page.selected >= 0
                        IconButton {
                            iconName: "folder"
                            tip: "Apri cartella sorgente"
                            enabled: !!(page.rows[page.selected].source_path)
                            onClicked: bridge.openSourcePath(page.rows[page.selected].source_path)
                        }
                        IconButton {
                            iconName: "link"
                            tip: "Apri questa frase in Alias"
                            primary: true
                            onClicked: bridge.goToStation(2, page.rows[page.selected].id)
                        }
                        IconButton {
                            iconName: "trash-2"
                            tip: "Rimuovi frase"
                            danger: true
                            onClicked: {
                                bridge.removePhrase(page.rows[page.selected].id)
                                selected = -1
                                refresh()
                            }
                        }
                        Item { Layout.fillWidth: true }
                    }
                }
            }
        }
    }

    Connections {
        target: bridge
        function onDataChanged() { refresh() }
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
            } catch (e) {}
        }
        Qt.callLater(refresh)
    }
}
