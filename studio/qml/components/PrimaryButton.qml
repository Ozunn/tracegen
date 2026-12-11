import QtQuick
import QtQuick.Controls

Button {
    id: root
    property bool danger: false
    flat: true
    padding: 12
    font.family: Theme.uiFont
    font.pixelSize: 13
    font.weight: Font.DemiBold
    contentItem: Text {
        text: root.text
        color: Theme.text
        font: root.font
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        opacity: root.down ? 0.85 : 1
    }
    background: Rectangle {
        radius: Theme.radius
        color: root.danger ? Theme.fail : (root.hovered ? "#355040" : Theme.accentSoft)
        border.color: root.danger ? Theme.fail : Theme.accent
        border.width: 1
        Behavior on color { ColorAnimation { duration: Theme.motion } }
        scale: root.down ? 0.98 : (root.hovered ? 1.02 : 1.0)
        Behavior on scale { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
    }
}
