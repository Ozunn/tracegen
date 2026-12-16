import QtQuick
import QtQuick.Layouts

Rectangle {
    id: box
    property var bridge
    property var report: ({})
    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border
    implicitHeight: body.implicitHeight + 16

    function loadSeeds() {
        if (!bridge)
            return
        report = JSON.parse(bridge.pipelineOp("oracle_24_seeds", "{}"))
    }

    ColumnLayout {
        id: body
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 8
        spacing: 4
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 13
            text: report.records
                  ? ("Semi in elenco: " + report.records
                     + " · riflessioni " + report.reflections
                     + " · consigli " + report.advice
                     + " · nel libro: 0. Non sono già validi.")
                  : "Semi non ancora letti."
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: report.sample
                  ? ("Esempio, non approvato: " + report.sample
                     + "\nVerbi con scheda: " + report.card_present
                     + ". Senza scheda, chiesti nella richiesta: " + (report.verbs_without_card || []).join(", ")
                     + ". Una scheda non verifica il senso."
                     + "\nComplementi: " + report.object_untyped + " senza tipo, "
                     + report.type_not_covering + " non coperti, "
                     + report.type_name_shared + " con un nome di tipo in comune. Frasi verificate: 0."
                     + (report.wave_b_note ? ("\n" + report.wave_b_note) : ""))
                  : ""
        }
    }

    Component.onCompleted: box.loadSeeds()
}
