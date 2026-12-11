import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: rail
    property int current: 0
    property bool settingsActive: false
    signal selected(int index)
    signal openSettings()
    color: Theme.panel
    width: 196
    focus: true
    activeFocusOnTab: true

    readonly property var labels: [
        "Vocabolario", "Libreria", "Alias", "Spezza", "Mix", "Qualita'", "Libro"
    ]
    readonly property var hints: [
        "Parole", "Frasi", "Alias", "Token", "Componi", "Verifica", "Prova"
    ]

    function step(delta) {
        var n = rail.labels.length
        var i = Math.max(0, Math.min(n - 1, rail.current + delta))
        if (i !== rail.current)
            rail.selected(i)
    }

    HoverHandler {
        onHoveredChanged: {
            if (hovered)
                rail.forceActiveFocus()
        }
    }

    WheelHandler {
        // Rotella ovunque sulla sidebar (anche sopra le voci)
        onWheel: (event) => {
            if (event.angleDelta.y > 0)
                rail.step(-1)
            else if (event.angleDelta.y < 0)
                rail.step(1)
        }
    }

    Keys.onPressed: (event) => {
        if (event.key === Qt.Key_Up || event.key === Qt.Key_Left) {
            rail.step(-1)
            event.accepted = true
        } else if (event.key === Qt.Key_Down || event.key === Qt.Key_Right) {
            rail.step(1)
            event.accepted = true
        } else if (event.key === Qt.Key_Home) {
            rail.selected(0)
            event.accepted = true
        } else if (event.key === Qt.Key_End) {
            rail.selected(rail.labels.length - 1)
            event.accepted = true
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 12
        spacing: 4
        Text {
            text: "Tracegen"
            color: Theme.text
            font.family: Theme.uiFont
            font.pixelSize: 15
            font.bold: true
        }
        Text {
            text: "Editorial Studio"
            color: Theme.textDim
            font.pixelSize: 11
            Layout.bottomMargin: 8
        }
        Repeater {
            model: rail.labels.length
            delegate: Item {
                Layout.fillWidth: true
                height: 42
                Rectangle {
                    anchors.fill: parent
                    radius: Theme.radius
                    color: rail.current === index ? Theme.accentSoft : (area.containsMouse ? Theme.hover : "transparent")
                    border.color: rail.current === index ? Theme.accent : "transparent"
                    border.width: 1
                    Behavior on color { ColorAnimation { duration: Theme.motion } }
                    Column {
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 10
                        spacing: 1
                        Text {
                            text: (index + 1) + "  " + rail.labels[index]
                            color: Theme.text
                            font.pixelSize: 12
                        }
                        Text {
                            text: rail.hints[index]
                            color: Theme.textDim
                            font.pixelSize: 10
                        }
                    }
                    MouseArea {
                        id: area
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            rail.forceActiveFocus()
                            rail.selected(index)
                        }
                    }
                }
            }
        }
        Item { Layout.fillHeight: true }
        IconButton {
            iconName: "settings"
            tip: "Impostazioni e guide"
            Layout.alignment: Qt.AlignHCenter
            primary: rail.settingsActive
            checked: rail.settingsActive
            onClicked: rail.openSettings()
        }
        IconButton {
            iconName: "rotate-ccw"
            tip: "Ripristina impostazioni UI"
            Layout.alignment: Qt.AlignHCenter
            onClicked: {
                if (typeof bridge !== "undefined" && bridge)
                    bridge.resetUiPrefs()
            }
        }
        Text {
            text: "R00 · sperimentale"
            color: Theme.textDim
            font.pixelSize: 10
        }
    }
}
