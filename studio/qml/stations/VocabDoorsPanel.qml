import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: panel
    property var bridge
    property var doorRows: []
    property string doorInfo: ""
    property bool doorsMixOnly: true

    function refreshDoors() {
        if (!bridge) { doorRows = []; doorInfo = ""; return }
        try {
            var raw = JSON.parse(bridge.listLmpDoors(
                "", "", panel.doorsMixOnly, doorSearch.text || ""
            ))
            doorRows = raw.rows || []
            doorInfo = (raw.note || "")
                       + " · porte " + (raw.n || 0)
                       + " / " + (raw.total_doors || 0)
                       + " · Mix day-1 " + (raw.day1_mix_n || 0)
        } catch (e) {
            doorRows = []
            doorInfo = "Porte non leggibili"
        }
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 10

        Text {
            text: "Domande-porte del profilo (da LMP_FIELDS). Soft = preferenza; policy = setaccio/Qualita; math = libro. Nessun fatto inventato."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }
        RowLayout {
            CheckBox {
                id: mixOnlyBox
                text: "Solo porte Mix day-1"
                checked: panel.doorsMixOnly
                onCheckedChanged: {
                    panel.doorsMixOnly = checked
                    refreshDoors()
                }
                contentItem: Text {
                    text: mixOnlyBox.text
                    color: Theme.text
                    leftPadding: mixOnlyBox.indicator.width + 8
                    verticalAlignment: Text.AlignVCenter
                }
            }
            DarkField {
                id: doorSearch
                placeholderText: "Cerca field_id o domanda…"
                Layout.fillWidth: true
                onTextChanged: refreshDoors()
            }
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            ListView {
                id: doorList
                anchors.fill: parent
                anchors.margins: 6
                clip: true
                model: panel.doorRows
                delegate: Rectangle {
                    required property var modelData
                    required property int index
                    width: doorList.width
                    height: doorCol.implicitHeight + 14
                    color: index % 2 ? Theme.elevated : "transparent"
                    radius: 4
                    Column {
                        id: doorCol
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 7
                        spacing: 2
                        Text {
                            width: parent.width
                            wrapMode: Text.WordWrap
                            color: Theme.text
                            font.pixelSize: 13
                            text: modelData.field_id + "  ·  " + (modelData.door_class || "")
                        }
                        Text {
                            width: parent.width
                            wrapMode: Text.WordWrap
                            color: Theme.textDim
                            font.pixelSize: 12
                            text: (modelData.meaning_it || "")
                                  + "\nRisposta: " + (modelData.answer_kind || "")
                                  + "\nStazione: " + (modelData.consumer_station || "")
                                  + " · osserva: " + (modelData.observe_path || "")
                        }
                    }
                }
            }
        }
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(refreshDoors)
    }
}
