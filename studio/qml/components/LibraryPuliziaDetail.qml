import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root
    property var detail: null
    property var page
    signal analyze()
    signal lockClicked()
    signal banClicked()
    signal showInFrasi()

    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 12
        spacing: 8
        Text {
            Layout.fillWidth: true
            text: root.detail ? ("Dettaglio · " + (root.detail.kind || "")) : "Dettaglio"
            color: Theme.text
            font.pixelSize: 14
            font.bold: true
        }
        Flickable {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: width
            contentHeight: dbody.implicitHeight
            Column {
                id: dbody
                width: parent.width
                spacing: 8
                Text {
                    width: parent.width
                    wrapMode: Text.WordWrap
                    color: Theme.text
                    font.pixelSize: 15
                    font.family: Theme.serifFont
                    text: root.detail
                          ? (root.detail.text || root.detail.text_preview || "")
                          : "Seleziona una frase a sinistra."
                }
                Text {
                    width: parent.width
                    visible: !!root.detail
                    wrapMode: Text.WordWrap
                    color: Theme.warn
                    font.pixelSize: 11
                    text: root.detail
                          ? ("Segnali: " + ((root.detail.flags || []).join(", ") || "—"))
                          : ""
                }
            }
        }
        RowLayout {
            visible: !!root.detail
            spacing: 6
            PrimaryButton {
                text: "Analizza OCR"
                font.pixelSize: 11
                padding: 8
                onClicked: root.analyze()
            }
            GhostButton {
                text: root.detail && root.detail.has_library_lock ? "Togli Lock" : "Lock"
                font.pixelSize: 11
                padding: 8
                onClicked: root.lockClicked()
            }
            GhostButton {
                text: "Vedi in Frasi"
                font.pixelSize: 11
                padding: 8
                onClicked: root.showInFrasi()
            }
            IconButton {
                iconName: "trash-2"
                tip: "Elimina (blacklist frasi)"
                danger: true
                onClicked: root.banClicked()
            }
            Item { Layout.fillWidth: true }
        }
    }
}
