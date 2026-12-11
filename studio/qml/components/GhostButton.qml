import QtQuick
import QtQuick.Controls

Button {
    id: root
    flat: true
    padding: 10
    font.family: Theme.uiFont
    font.pixelSize: 12
    contentItem: Text {
        text: root.text
        color: Theme.textDim
        font: root.font
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
    background: Rectangle {
        radius: Theme.radius - 2
        color: root.hovered ? Theme.surface : "transparent"
        border.color: Theme.border
        border.width: root.hovered ? 1 : 0
        Behavior on color { ColorAnimation { duration: Theme.motion } }
    }
}
