import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Rectangle {
    id: strip
    property var bridge
    property var sources: []
    signal imported()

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
                model: strip.sources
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
                            strip.bridge.importCatalogSource(modelData.id)
                            strip.imported()
                        }
                    }
                    IconButton {
                        anchors.right: parent.right
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.rightMargin: 4
                        iconName: "folder"
                        tip: "Apri cartella in Esplora risorse"
                        onClicked: strip.bridge.openSourcePath(modelData.path || "")
                    }
                    ToolTip.visible: srcArea.containsMouse
                    ToolTip.text: (modelData.description || "") + "\n" + (modelData.path || "")
                    ToolTip.delay: 400
                }
            }
        }
    }
}
