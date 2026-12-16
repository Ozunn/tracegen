import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: pane
    property var page
    property alias editAlias: editAlias

    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 10
        RowLayout {
            Text {
                text: page.selected >= 0 ? ("Alias #" + page.rows[page.selected].n) : "Anteprima"
                color: Theme.text
                font.pixelSize: 16
                Layout.fillWidth: true
            }
            StatusChip {
                visible: page.selected >= 0 && page.rows[page.selected].too_similar
                label: "Troppo simile"
                tone: "warn"
                tip: page.selected >= 0 ? page.reasonTip(page.rows[page.selected]) : ""
            }
            StatusChip {
                visible: page.selected >= 0
                label: page.selected >= 0 ? page.statusLabel(page.rows[page.selected].status) : ""
                tone: page.selected >= 0 ? page.statusTone(page.rows[page.selected].status) : "neutral"
                tip: page.selected >= 0 ? page.reasonTip(page.rows[page.selected]) : ""
            }
            IconButton {
                iconName: page.selected >= 0 && page.rows[page.selected].locked ? "lock" : "lock-open"
                tip: page.selected >= 0 && page.rows[page.selected].locked
                     ? "Togli Lock Alias (puo' essere rigenerato / rastrello di nuovo attivo)"
                     : "Lock Alias: cosi' com'e' verso Mix e libro; rastrello non lo sospende"
                enabled: page.selected >= 0
                primary: page.selected >= 0 && page.rows[page.selected].locked
                onClicked: page.toggleLock()
            }
            IconButton {
                iconName: "pencil"
                tip: page.editMode ? "Chiudi modifica" : "Attiva modifica testo"
                enabled: page.selected >= 0
                checked: page.editMode
                onClicked: page.editMode = !page.editMode
            }
        }

        ScrollView {
            id: previewScroll
            visible: !page.editMode
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: availableWidth
            Text {
                width: previewScroll.availableWidth
                wrapMode: Text.WordWrap
                text: page.previewBody
                color: Theme.text
                font.pixelSize: 18
                font.family: Theme.serifFont
            }
        }

        ScrollView {
            visible: page.editMode
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            TextArea {
                id: editAlias
                width: parent ? parent.width : 100
                enabled: page.selected >= 0 && page.editMode
                placeholderText: "Scrivi l'alias…"
                color: Theme.text
                placeholderTextColor: Theme.textDim
                wrapMode: TextArea.Wrap
                font.pixelSize: 16
                font.family: Theme.serifFont
                background: Rectangle {
                    color: Theme.input
                    radius: Theme.radius
                    border.color: editAlias.activeFocus ? Theme.accent : Theme.border
                }
            }
        }

        Text {
            visible: page.selected >= 0
            text: "Provenienza: " + (page.rows[page.selected].provenance || "—")
                  + (page.rows[page.selected].similarity
                     ? (" · similarita' " + page.rows[page.selected].similarity)
                     : "")
                  + (page.rows[page.selected].alias ? "" : " · anteprima = originale (niente bozza)")
            color: Theme.textDim
            font.pixelSize: 11
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
        }
        RowLayout {
            visible: page.editMode
            IconButton {
                iconName: "save"
                tip: "Salva come BOZZA"
                primary: true
                enabled: page.selected >= 0
                onClicked: {
                    page.bridge.setAlias(page.rows[page.selected].id, editAlias.text, "BOZZA")
                    page.editMode = false
                    page.refresh()
                }
            }
            IconButton {
                iconName: "check"
                tip: "Approva"
                enabled: page.selected >= 0
                onClicked: {
                    page.bridge.setAlias(page.rows[page.selected].id, editAlias.text, "APPROVATO_AUTORE")
                    page.editMode = false
                    page.refresh()
                }
            }
            IconButton {
                iconName: "circle-help"
                tip: "Da rivedere"
                enabled: page.selected >= 0
                onClicked: {
                    page.bridge.setAlias(page.rows[page.selected].id, editAlias.text, "DA_RIVEDERE")
                    page.editMode = false
                    page.refresh()
                }
            }
            Item { Layout.fillWidth: true }
        }
        RowLayout {
            IconButton {
                iconName: "folder"
                tip: "Cartella sorgente"
                enabled: page.selected >= 0 && !!(page.rows[page.selected].source_path)
                onClicked: page.bridge.openSourcePath(page.rows[page.selected].source_path)
            }
            IconButton {
                iconName: "book-open"
                tip: "Apri originale in Libreria"
                enabled: page.selected >= 0
                onClicked: page.bridge.goToStation(1, page.rows[page.selected].id)
            }
            Item { Layout.fillWidth: true }
        }
    }
}
