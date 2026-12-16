import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: box
    property var bridge
    property var report: ({})
    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border
    implicitHeight: body.implicitHeight + 16

    function loadReport() {
        if (!bridge)
            return
        report = JSON.parse(bridge.pipelineOp("b001_diagnostic_quality", "{}"))
    }

    Component.onCompleted: loadReport()
    onBridgeChanged: loadReport()

    ColumnLayout {
        id: body
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 8
        spacing: 6
        Text {
            text: "Incroci del pilota diagnostico"
            color: Theme.text
            font.pixelSize: 14
            Layout.fillWidth: true
        }
        Flickable {
            Layout.fillWidth: true
            Layout.preferredHeight: 420
            contentWidth: width
            contentHeight: bodyText.implicitHeight
            clip: true
            Text {
                id: bodyText
                objectName: "b001QualityList"
                width: parent.width
                wrapMode: Text.WordWrap
                color: Theme.text
                font.pixelSize: 12
                text: box.report.plain || "Giudizi non letti."
            }
        }
    }
}
