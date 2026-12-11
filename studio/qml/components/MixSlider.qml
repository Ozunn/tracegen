import QtQuick
import QtQuick.Controls

Slider {
    id: control
    // Backend: from (sinistra) → to (destra). Parte chiara = valore raggiunto da sinistra.
    property real fillRatio: {
        var span = to - from
        if (span <= 0)
            return 0
        return Math.min(1, Math.max(0, (value - from) / span))
    }

    implicitHeight: 28
    leftPadding: 0
    rightPadding: 0

    background: Item {
        x: control.leftPadding
        y: control.topPadding + control.availableHeight / 2 - height / 2
        implicitWidth: 200
        implicitHeight: 6
        width: control.availableWidth
        height: 6

        // Binario intero (scuro a destra / base)
        Rectangle {
            anchors.fill: parent
            radius: 3
            color: Theme.border
        }
        // Riempimento chiaro da sinistra fino al thumb (= valore backend)
        Rectangle {
            anchors.left: parent.left
            anchors.top: parent.top
            anchors.bottom: parent.bottom
            width: parent.width * control.fillRatio
            radius: 3
            color: Theme.text
            Behavior on width { NumberAnimation { duration: Theme.motion; easing.type: Easing.OutCubic } }
        }
    }

    handle: Rectangle {
        x: control.leftPadding + control.visualPosition * (control.availableWidth - width)
        y: control.topPadding + control.availableHeight / 2 - height / 2
        width: 18
        height: 18
        radius: 9
        color: Theme.text
        border.color: Theme.accent
        border.width: 2
        scale: control.pressed ? 0.96 : (control.hovered ? 1.06 : 1.0)
        Behavior on scale { NumberAnimation { duration: 120 } }
    }
}
