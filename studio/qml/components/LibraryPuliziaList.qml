import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root
    property var anomalies: []
    property string kindFilter: "tutte"
    property var selectedMap: ({})
    property int detailIndex: -1
    signal rowClicked(int index)
    signal checkToggled(string pid, bool on)

    color: Theme.surface
    radius: Theme.radius
    border.color: Theme.border

    ListView {
        id: alist
        anchors.fill: parent
        anchors.margins: 6
        clip: true
        model: root.anomalies
        delegate: Rectangle {
            required property var modelData
            required property int index
            width: alist.width
            height: (root.kindFilter === "tutte" || modelData.kind === root.kindFilter) ? 58 : 0
            visible: height > 0
            radius: 6
            color: root.detailIndex === index ? Theme.accentSoft
                  : (index % 2 ? Theme.elevated : "transparent")
            border.color: root.detailIndex === index ? Theme.accent : "transparent"
            RowLayout {
                anchors.fill: parent
                anchors.margins: 6
                spacing: 6
                DarkCheckBox {
                    checked: !!(root.selectedMap[modelData.id])
                    text: ""
                    Layout.preferredWidth: 28
                    onToggled: function (on) { root.checkToggled(modelData.id, on) }
                }
                MouseArea {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.rowClicked(index)
                    Column {
                        anchors.fill: parent
                        spacing: 2
                        Text {
                            width: parent.width
                            text: modelData.text_preview || modelData.text || ""
                            color: Theme.text
                            elide: Text.ElideRight
                            font.pixelSize: 12
                        }
                        Text {
                            width: parent.width
                            text: (modelData.kind || "") + " · "
                                  + ((modelData.flags || []).join(",") || "—")
                            color: Theme.textDim
                            font.pixelSize: 10
                            elide: Text.ElideRight
                        }
                    }
                }
            }
        }
    }
    Text {
        anchors.centerIn: parent
        visible: root.anomalies.length === 0
        color: Theme.textDim
        text: "Elenco vuoto.\nPremi «Scansiona libreria»."
        horizontalAlignment: Text.AlignHCenter
    }
}
