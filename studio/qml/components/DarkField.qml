import QtQuick
import QtQuick.Controls

TextField {
    id: root
    color: Theme.text
    placeholderTextColor: Theme.textDim
    font.family: Theme.uiFont
    font.pixelSize: 13
    selectByMouse: true
    selectedTextColor: Theme.text
    selectionColor: Theme.focus
    background: Rectangle {
        implicitHeight: 36
        radius: Theme.radius
        color: Theme.input
        border.width: 1
        border.color: root.activeFocus ? Theme.accent : (root.hovered ? Theme.hover : Theme.border)
        Behavior on border.color { ColorAnimation { duration: Theme.motion } }
    }
}
