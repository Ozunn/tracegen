import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    property bool checked: false
    property bool checkable: true
    property string text: ""
    property color textColor: Theme.text
    property int leftPad: 0
    signal toggled(bool checked)

    // Altezze implicite stabili: niente anchors.fill sul contenuto
    // (evita collasso a 0 e sovrapposizione in Column/Repeater).
    width: parent ? parent.width : row.implicitWidth
    implicitWidth: row.implicitWidth + leftPad
    implicitHeight: Math.max(22, row.implicitHeight)
    opacity: root.checkable ? 1.0 : 0.55

    RowLayout {
        id: row
        x: root.leftPad
        width: Math.max(0, root.width - root.leftPad)
        spacing: 10

        Rectangle {
            id: box
            Layout.preferredWidth: 18
            Layout.preferredHeight: 18
            Layout.alignment: Qt.AlignTop
            radius: 4
            color: {
                if (!root.checkable) return Theme.elevated
                if (root.checked) return Theme.accentSoft
                return Theme.input
            }
            border.color: root.checked ? Theme.accent : Theme.border
            border.width: 1

            Image {
                anchors.centerIn: parent
                width: 12
                height: 12
                visible: root.checked
                source: Qt.resolvedUrl("../icons/check.svg")
                fillMode: Image.PreserveAspectFit
            }
        }

        Text {
            id: label
            Layout.fillWidth: true
            text: root.text
            color: root.textColor
            wrapMode: Text.WordWrap
            font.pixelSize: 13
            font.family: Theme.uiFont
        }
    }

    MouseArea {
        anchors.fill: parent
        enabled: root.checkable
        cursorShape: Qt.PointingHandCursor
        onClicked: root.toggled(!root.checked)
    }
}
