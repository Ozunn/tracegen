import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: panel
    property var bridge
    property var rows: []
    property int selected: -1
    property int offset: 0
    property int pageSize: 60
    property int matchN: 0
    property var sheet: ({})
    property string status: ""
    property bool busy: false
    property alias searchField: searchField

    readonly property int currentPage: Math.floor(offset / pageSize) + 1
    readonly property int pageCount: {
        var n = matchN > 0 ? matchN : rows.length
        if (n <= 0) return 1
        return Math.max(1, Math.ceil(n / pageSize))
    }

    function refreshList() {
        if (!bridge) { rows = []; return }
        try {
            var raw = JSON.parse(bridge.listVocabFiltered(
                "", searchField.text || "", pageSize, offset, "allowed", "italian_word"
            ))
            rows = raw.rows || []
            if (raw.filter_n != null) matchN = raw.filter_n
            else if (raw.n_matched_est != null) matchN = raw.n_matched_est
            else matchN = rows.length
            if (selected >= rows.length) selected = -1
            // Offset fuori range (es. dopo errore) → riparti da pag. 1
            if (rows.length === 0 && offset > 0 && matchN > 0) {
                offset = 0
                refreshList()
                return
            }
            if (rows.length === 0 && matchN === 0 && offset > 0) {
                offset = 0
                refreshList()
            }
        } catch (e) {
            rows = []
            matchN = 0
            offset = 0
            sheet = ({})
            status = "Elenco non disponibile (errore lettura)"
        }
    }

    function loadForm(form) {
        if (!bridge || !form) return
        panel.busy = true
        panel.status = "Carico scheda…"
        try {
            var raw = JSON.parse(bridge.profileLmpForm(form))
            panel.sheet = raw
            panel.status = raw.ok
                  ? ("noti " + (raw.observed_n || 0)
                     + " · N/A " + (raw.not_applicable_n || 0)
                     + " · differite " + (raw.deferred_n || 0)
                     + " · UNKNOWN " + (raw.unknown_n || 0)
                     + " · porte " + (raw.doors_n || 0))
                  : (raw.reason || "Scheda non disponibile")
        } catch (e) {
            panel.sheet = {}
            panel.status = "Errore lettura scheda"
        }
        panel.busy = false
    }

    function selectRow(i) {
        if (i < 0 || i >= rows.length) return
        selected = i
        loadForm(rows[i].form || "")
    }

    function goToPage(num) {
        var p = parseInt(num, 10)
        if (isNaN(p) || p < 1) p = 1
        if (p > pageCount) p = pageCount
        offset = (p - 1) * pageSize
        refreshList()
    }

    function applySearch() {
        offset = 0
        refreshList()
        if ((searchField.text || "").trim().length > 0 && rows.length > 0)
            selectRow(0)
        else if ((searchField.text || "").trim().length > 0)
            loadForm(searchField.text.trim())
    }

    // Come Rastrello: non caricare Morph a boot se la tab Schede non e' attiva.
    onVisibleChanged: {
        if (visible && rows.length === 0)
            Qt.callLater(refreshList)
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 8

        Text {
            text: "Schede LMP"
            color: Theme.text
            font.pixelSize: 18
            font.bold: true
            Layout.fillWidth: true
        }
        Text {
            text: "Sinistra: stesse forme del Vocabolario, solo restanti (non in blacklist). Clic = anteprima scheda a destra."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 10

            // --- Elenco restanti (sx) ---
            Rectangle {
                Layout.preferredWidth: parent.width * 0.38
                Layout.fillHeight: true
                Layout.minimumWidth: 220
                radius: 8
                color: Theme.panel
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 8
                    spacing: 6
                    RowLayout {
                        Layout.fillWidth: true
                        DarkField {
                            id: searchField
                            Layout.fillWidth: true
                            placeholderText: "Filtra forma…"
                            onAccepted: panel.applySearch()
                            onTextChanged: {
                                panel.offset = 0
                                panel.refreshList()
                            }
                        }
                        IconButton {
                            iconName: "search"
                            tip: "Cerca"
                            onClicked: panel.applySearch()
                        }
                    }
                    Text {
                        text: "Restanti " + panel.matchN + " · pag. " + panel.currentPage + "/" + panel.pageCount
                        color: Theme.textDim
                        font.pixelSize: 11
                        Layout.fillWidth: true
                    }
                    ListView {
                        id: listView
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        model: panel.rows
                        currentIndex: panel.selected
                        delegate: Rectangle {
                            required property var modelData
                            required property int index
                            width: listView.width
                            height: 36
                            color: {
                                if (index === panel.selected) return Theme.accentSoft
                                if (rowMa.containsMouse) return Theme.hover
                                return "transparent"
                            }
                            border.color: index === panel.selected ? Theme.accent : "transparent"
                            radius: 4
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                anchors.left: parent.left
                                anchors.leftMargin: 8
                                anchors.right: parent.right
                                anchors.rightMargin: 8
                                elide: Text.ElideRight
                                color: Theme.text
                                font.pixelSize: 13
                                text: modelData.form || ""
                            }
                            MouseArea {
                                id: rowMa
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: panel.selectRow(index)
                            }
                        }
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        IconButton {
                            iconName: "chevron-left"
                            tip: "Pagina precedente"
                            enabled: panel.currentPage > 1
                            onClicked: panel.goToPage(panel.currentPage - 1)
                        }
                        Item { Layout.fillWidth: true }
                        IconButton {
                            iconName: "chevron-right"
                            tip: "Pagina successiva"
                            enabled: panel.currentPage < panel.pageCount
                            onClicked: panel.goToPage(panel.currentPage + 1)
                        }
                    }
                }
            }

            // --- Anteprima scheda (dx) ---
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: 8
                color: Theme.panel
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 10
                    spacing: 6
                    Text {
                        visible: !panel.sheet.form
                        text: panel.busy ? "Carico…" : "Clicca una forma a sinistra per aprire la scheda."
                        color: Theme.textDim
                        font.pixelSize: 13
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        visible: panel.status.length > 0
                        text: panel.status
                        color: Theme.accent
                        font.pixelSize: 12
                        Layout.fillWidth: true
                    }
                    Text {
                        visible: panel.sheet.enrichment != null && panel.sheet.enrichment.ok === true
                        text: {
                            var h = (panel.sheet.enrichment && panel.sheet.enrichment.hits) || {}
                            return "Fonti: OMW " + (h.omw_n || 0)
                                   + " · Wiki " + (h.wiki_n || 0)
                                   + " · UniMorph " + (h.unimorph_n || 0)
                                   + " · T-PAS " + (h.tpas_n || 0)
                                   + " · CompL " + (h.complit_n || 0)
                                   + " · UD " + (h.ud_lexit_n || 0)
                        }
                        color: Theme.textDim
                        font.pixelSize: 11
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        visible: panel.sheet.form != null
                        text: panel.sheet.form || ""
                        color: Theme.text
                        font.pixelSize: 22
                        font.family: Theme.serifFont
                        Layout.fillWidth: true
                    }
                    Text {
                        visible: (panel.sheet.note || "").length > 0
                        text: panel.sheet.note || ""
                        color: Theme.textDim
                        wrapMode: Text.WordWrap
                        font.pixelSize: 11
                        Layout.fillWidth: true
                    }
                    ScrollView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        contentWidth: availableWidth
                        Column {
                            width: parent.width
                            spacing: 6
                            Repeater {
                                model: panel.sheet.doors || []
                                delegate: Rectangle {
                                    required property var modelData
                                    width: parent.width
                                    height: col.implicitHeight + 12
                                    radius: 6
                                    color: doorMa.containsMouse ? Theme.hover : Theme.surface
                                    border.color: doorMa.containsMouse
                                                  ? Theme.accent
                                                  : ((modelData.status === "OBSERVED"
                                                      || modelData.status === "VALIDATED_SOURCE")
                                                     ? Theme.accent : Theme.border)
                                    border.width: doorMa.containsMouse ? 2 : 1
                                    Behavior on color { ColorAnimation { duration: Theme.motion } }
                                    Behavior on border.color { ColorAnimation { duration: Theme.motion } }
                                    Column {
                                        id: col
                                        anchors.left: parent.left
                                        anchors.right: parent.right
                                        anchors.top: parent.top
                                        anchors.margins: 8
                                        spacing: 2
                                        Text {
                                            width: parent.width
                                            wrapMode: Text.WordWrap
                                            color: Theme.text
                                            font.pixelSize: 12
                                            font.bold: true
                                            text: (modelData.field_id || "")
                                                  + (modelData.meaning_it
                                                     ? (" — " + modelData.meaning_it)
                                                     : "")
                                        }
                                        Text {
                                            width: parent.width
                                            wrapMode: Text.WordWrap
                                            color: (modelData.status === "OBSERVED"
                                                    || modelData.status === "VALIDATED_SOURCE")
                                                   ? Theme.accent
                                                   : (modelData.status === "UNKNOWN")
                                                     ? Theme.fail : Theme.textDim
                                            font.pixelSize: 12
                                            text: (modelData.status || "?")
                                                  + " = "
                                                  + (modelData.value != null
                                                     ? ("" + modelData.value) : "—")
                                                  + (modelData.source
                                                     ? (" · src=" + modelData.source) : "")
                                                  + (modelData.note
                                                     ? (" · " + modelData.note) : "")
                                        }
                                    }
                                    MouseArea {
                                        id: doorMa
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        acceptedButtons: Qt.NoButton
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
