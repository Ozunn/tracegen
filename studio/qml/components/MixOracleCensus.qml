import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: box
    property var bridge
    property var report: ({})
    property var neighbors: ({})
    property var choice: ({})
    property var probe: ({})
    property var pilot: ({})
    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border
    implicitHeight: body.implicitHeight + 16

    function measure() {
        if (!bridge)
            return
        report = JSON.parse(bridge.pipelineOp("oracle_24_census", "{}"))
        neighbors = JSON.parse(bridge.pipelineOp("oracle_24_neighbors", "{}"))
        choice = JSON.parse(bridge.pipelineOp("oracle_24_choice", "{}"))
        loadProbe()
    }

    function loadProbe() {
        if (!bridge)
            return
        probe = JSON.parse(bridge.pipelineOp("stanza_probe_report", "{}"))
    }

    function loadPilot() {
        if (!bridge)
            return
        pilot = JSON.parse(bridge.pipelineOp("b001_diagnostic_mix", "{}"))
    }

    onBridgeChanged: {
        loadProbe()
        loadPilot()
    }
    Component.onCompleted: loadPilot()

    ColumnLayout {
        id: body
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 8
        spacing: 6
        Text {
            objectName: "b001MixDoors"
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.text
            font.pixelSize: 13
            text: pilot.plain || "Porte diagnostiche non lette."
        }
        RowLayout {
            Text {
                text: "Candidati delle ventiquattro porte"
                color: Theme.text
                font.pixelSize: 14
                Layout.fillWidth: true
            }
            GhostButton {
                text: "Misura"
                onClicked: box.measure()
            }
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 12
            text: probe.note || "La prova sulla frase intera non è stata letta."
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 12
            text: report.note || "Non ancora misurato. I semi non sono già validi."
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 11
            text: report.seeds
                  ? ("Semi " + report.seeds
                     + " · impronte " + report.seed_hash_ok
                     + " · serbatoio " + report.reservoir_addresses
                     + " posti, " + report.reservoir_distinct + " diversi"
                     + " · porte pronte " + report.ready_doors
                     + " · senso sconosciuto")
                  : ""
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: report.reference_note || ""
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 12
            text: neighbors.relation_swap_pairs
                  ? ("Coppie che cambiano solo il verbo: " + neighbors.relation_swap_pairs
                     + ".\n" + (neighbors.repair_note || "")
                     + "\n" + (neighbors.samples || []).join("\n"))
                  : ""
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: choice.agree
                  ? ("Prova piccola, non è l'italiano: il metodo vecchio tiene "
                     + choice.legacy_kept + " pezzi e non chiude. Gli altri due concordano su "
                     + choice.paths + " frasi. Lo sconosciuto non è buono.\n"
                     + (choice.triple_note || ""))
                  : ""
        }
    }
}
