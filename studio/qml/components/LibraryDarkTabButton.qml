import QtQuick
import QtQuick.Controls

TabButton {
    id: tb
    font.pixelSize: 13
    padding: 10
    contentItem: Text {
        text: tb.text
        font: tb.font
        color: tb.checked ? Theme.text : Theme.textDim
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
    background: Rectangle {
        color: tb.checked ? Theme.accentSoft : (tb.hovered ? Theme.hover : "transparent")
        radius: 8
        border.color: tb.checked ? Theme.accent : "transparent"
        border.width: tb.checked ? 1 : 0
    }
}
