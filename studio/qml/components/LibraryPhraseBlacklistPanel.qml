import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: panel
    property var bridge
    property var rows: []
    property var candidates: []
    property string statusText: ""

    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border

    function refresh() {
        if (!bridge) return
        try {
            // Lista leggera subito; scan candidati solo su richiesta o dopo purge.
            var a = JSON.parse(bridge.phraseBlacklistList())
            rows = a.rows || []
            statusText = "In blacklist: " + (a.n || 0)
                    + " · premi Scansiona per i candidati"
        } catch (e) {
            statusText = "err " + e
        }
    }

    function scanOnly() {
        if (!bridge) return
        try {
            var s = JSON.parse(bridge.phraseBlacklistScan())
            candidates = s.purge || []
            statusText = "Candidati: " + (s.purge_n || 0)
                    + " · da riparare (OCR): " + (s.keep_fix_n || 0)
                    + " · in blacklist: " + (rows.length || 0)
        } catch (e) {
            statusText = "err " + e
        }
    }

    function runPurge() {
        if (!bridge) return
        var r = JSON.parse(bridge.phraseBlacklistPurge(true))
        statusText = "Rimossi " + (r.removed || 0) + " · registrati " + (r.blocked || 0)
        refresh()
        scanOnly()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 12
        spacing: 10

        Text {
            text: "Blacklist frasi (non rastrello)"
            color: Theme.text
            font.pixelSize: 16
            font.bold: true
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: "Il rastrello blocca parole. Qui si escludono frasi intere senza senso. "
                  + "«Elimina spazzatura» le toglie dalla Libreria e le registra."
        }
        RowLayout {
            spacing: 8
            PrimaryButton { text: "Scansiona"; onClicked: panel.scanOnly() }
            PrimaryButton { text: "Elimina spazzatura"; onClicked: panel.runPurge() }
            GhostButton { text: "Aggiorna elenco"; onClicked: panel.refresh() }
            Item { Layout.fillWidth: true }
        }
        Text {
            Layout.fillWidth: true
            color: Theme.accent
            wrapMode: Text.Wrap
            text: panel.statusText || "Pronto."
            font.pixelSize: 12
        }

        Text {
            text: "Candidati da eliminare"
            color: Theme.text
            font.pixelSize: 13
            font.bold: true
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 120
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            ListView {
                anchors.fill: parent
                anchors.margins: 4
                clip: true
                model: panel.candidates
                delegate: Rectangle {
                    required property var modelData
                    required property int index
                    width: ListView.view.width
                    height: 34
                    color: index % 2 ? Theme.elevated : "transparent"
                    Text {
                        anchors.fill: parent
                        anchors.margins: 6
                        color: Theme.warn
                        elide: Text.ElideRight
                        font.pixelSize: 12
                        text: (modelData.reasons || []).join(",") + " — " + (modelData.text || "")
                    }
                }
                Text {
                    anchors.centerIn: parent
                    visible: panel.candidates.length === 0
                    color: Theme.textDim
                    text: "Nessun candidato"
                }
            }
        }

        Text {
            text: "Gia' in blacklist"
            color: Theme.text
            font.pixelSize: 13
            font.bold: true
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            ListView {
                anchors.fill: parent
                anchors.margins: 4
                clip: true
                model: panel.rows
                delegate: Rectangle {
                    required property var modelData
                    required property int index
                    width: ListView.view.width
                    height: 38
                    color: index % 2 ? Theme.elevated : "transparent"
                    Text {
                        anchors.fill: parent
                        anchors.margins: 6
                        color: Theme.text
                        elide: Text.ElideRight
                        font.pixelSize: 12
                        text: (modelData.key || "") + " · "
                              + (modelData.evidence || modelData.reason_text || "")
                    }
                }
                Text {
                    anchors.centerIn: parent
                    visible: panel.rows.length === 0
                    color: Theme.textDim
                    text: "Vuota"
                }
            }
        }
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(refresh)
    }
}
