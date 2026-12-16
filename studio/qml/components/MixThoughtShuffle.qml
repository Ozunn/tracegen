import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: box
    property var bridge
    property var report: ({})
    property int intensity: 1
    property int mixSeed: 7
    property string chosenDoor: "B"
    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border
    implicitHeight: body.implicitHeight + 16

    function run(action) {
        if (!bridge)
            return
        var payload = JSON.stringify({
            action: action,
            intensity: box.intensity,
            seed: box.mixSeed
        })
        report = JSON.parse(bridge.pipelineOp("oracle_24_shuffle", payload))
    }

    ColumnLayout {
        id: body
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 8
        spacing: 6
        Text {
            text: "Mescolamento dei pensieri interi"
            color: Theme.text
            font.pixelSize: 14
            Layout.fillWidth: true
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 12
            text: report.note || "Non ancora misurato."
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.text
            font.pixelSize: 12
            text: report.official_note || ""
        }
        Flow {
            Layout.fillWidth: true
            spacing: 4
            Repeater {
                model: report.doors || []
                delegate: Rectangle {
                    required property var modelData
                    width: 28
                    height: 28
                    radius: 4
                    color: Theme.surface
                    border.color: box.chosenDoor === modelData.letter ? Theme.warn : Theme.border
                    Text {
                        anchors.centerIn: parent
                        text: modelData.letter
                        color: Theme.text
                        font.pixelSize: 11
                    }
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: box.chosenDoor = modelData.letter
                    }
                }
            }
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: {
                var rows = report.doors || []
                for (var i = 0; i < rows.length; i++) {
                    if (rows[i].letter !== box.chosenDoor)
                        continue
                    var after = []
                    var ids = rows[i].ids || []
                    var origins = rows[i].origins || []
                    for (var j = 0; j < ids.length; j++)
                        after.push(ids[j] + " (" + origins[j] + ")")
                    return "Porta " + rows[i].letter
                            + ". Prima: " + (rows[i].before_ids || []).join(", ")
                            + ". Dopo: " + after.join(", ")
                            + ". Il contratto resta della famiglia. Non è validata."
                }
                return "Ventiquattro porte. Nessuna è validata."
            }
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.text
            font.pixelSize: 12
            text: report.thoughts
                  ? ("Disposizione in uso: spostati " + report.moved + " su " + report.thoughts
                     + ". " + (report.size_note || ""))
                  : ""
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: (report.balance || []).join("\n")
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 12
            text: report.stamp_note || ""
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: report.pdf_note || ""
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: "Intensità ufficiale: 100. Non si abbassa. La disposizione è fissa, non un sorteggio."
        }
        RowLayout {
            GhostButton { text: "Mescola"; onClicked: box.run("official") }
            GhostButton { text: "Annulla"; onClicked: box.run("undo") }
            GhostButton { text: "Ripristina"; onClicked: box.run("restore") }
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: {
                if (!report.samples || !report.samples.length)
                    return "Nessun pensiero è stato spostato. La famiglia e la porta coincidono."
                var lines = []
                var shown = Math.min(report.samples.length, 1)
                for (var i = 0; i < shown; i++) {
                    var row = report.samples[i]
                    lines.push(row.id + " · famiglia " + row.editorial
                               + " → porta " + row.physical)
                    var coords = row.coordinates || []
                    for (var j = 0; j < coords.length; j++)
                        lines.push("  pezzo " + coords[j].role + ", porta " + coords[j].door
                                   + ": " + coords[j].text)
                    lines.push("  compatibilità sconosciuta. Non è un via libera.")
                    lines.push(row.text)
                }
                lines.push("Gli altri seguono la stessa regola. Sono 72, nessuno è stato tolto.")
                return lines.join("\n")
            }
        }
    }

    Component.onCompleted: box.run("show")
}
