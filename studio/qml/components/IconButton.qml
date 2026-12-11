import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects

Button {
    id: root
    property string tip: ""
    property bool primary: false
    property bool danger: false
    property string glyph: ""
    property string iconName: ""
    property int iconSize: 18

    flat: true
    implicitWidth: 36
    implicitHeight: 36
    padding: 0
    focusPolicy: Qt.StrongFocus
    ToolTip.visible: hovered && tip.length > 0
    ToolTip.delay: 350
    ToolTip.text: tip

    readonly property url iconUrl: iconName !== ""
        ? Qt.resolvedUrl("../icons/" + iconName + ".svg")
        : ""

    readonly property color ink: {
        if (!root.enabled) return Theme.border
        if (root.danger) return Theme.fail
        if (root.primary || root.checked) return Theme.accent
        return Theme.text
    }

    contentItem: Item {
        anchors.fill: parent
        Image {
            id: srcImg
            anchors.centerIn: parent
            width: root.iconSize
            height: root.iconSize
            source: root.iconUrl
            sourceSize.width: root.iconSize * 2
            sourceSize.height: root.iconSize * 2
            visible: false
            fillMode: Image.PreserveAspectFit
        }
        ColorOverlay {
            anchors.centerIn: parent
            width: root.iconSize
            height: root.iconSize
            source: srcImg
            color: root.ink
            visible: root.iconName !== ""
            opacity: root.down ? 0.8 : 1
        }
        Text {
            anchors.centerIn: parent
            visible: root.iconName === ""
            text: root.glyph !== "" ? root.glyph : root.text
            color: root.ink
            font.pixelSize: 15
            font.family: Theme.uiFont
            opacity: root.down ? 0.8 : 1
        }
    }

    background: Rectangle {
        radius: Theme.radius
        color: {
            if (!root.enabled) return "transparent"
            if (root.down) return Theme.pressed
            if (root.checked) return Theme.accentSoft
            if (root.hovered) return Theme.hover
            return root.primary ? Theme.accentSoft : "transparent"
        }
        border.width: root.primary || root.checked || root.activeFocus ? 1 : (root.hovered ? 1 : 0)
        border.color: {
            if (root.danger) return Theme.fail
            if (root.primary || root.checked || root.activeFocus) return Theme.accent
            if (root.hovered) return Theme.border
            return "transparent"
        }
        Behavior on color { ColorAnimation { duration: Theme.motion } }
        scale: root.down ? 0.94 : (root.hovered ? 1.04 : 1.0)
        Behavior on scale { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }
    }
}
