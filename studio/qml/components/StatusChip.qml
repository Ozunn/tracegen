import QtQuick

Rectangle {
    id: chip
    property string label: ""
    property string tone: "neutral"

    implicitWidth: Math.max(48, txt.implicitWidth + 16)
    implicitHeight: 22
    radius: height / 2
    color: {
        if (tone === "pass") return Theme.accentSoft
        if (tone === "fail") return "#352825"
        if (tone === "warn") return "#353028"
        if (tone === "accent") return Theme.accentSoft
        return Theme.elevated
    }
    border.width: 1
    border.color: {
        if (tone === "pass") return Theme.accent
        if (tone === "fail") return Theme.fail
        if (tone === "warn") return Theme.warn
        if (tone === "accent") return Theme.accent
        return Theme.border
    }

    Text {
        id: txt
        anchors.centerIn: parent
        text: chip.label
        color: {
            if (tone === "fail") return Theme.fail
            if (tone === "warn") return Theme.warn
            if (tone === "pass" || tone === "accent") return Theme.accent
            return Theme.textDim
        }
        font.pixelSize: 10
        font.family: Theme.uiFont
    }
}