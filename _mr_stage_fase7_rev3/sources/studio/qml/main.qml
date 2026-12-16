import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "components"
import "stations"

ApplicationWindow {
    id: win
    width: 1366
    height: 800
    minimumWidth: 1100
    minimumHeight: 680
    visible: true
    title: "Tracegen — Editorial Studio"
    color: Theme.canvas
    font.family: Theme.uiFont
    font.pixelSize: 13

    // Radice hang avvio: NON partire da 0 e poi leggere prefs.
    // Bridge ha gia' la stazione da ui_prefs; se StackLayout apre Vocabolario
    // per un attimo, Morph+165k blacklist congelano la GUI (~1.5s+).
    property int station: (bridge && bridge.station !== undefined) ? bridge.station : 0
    property bool settingsOpen: false
    property var api: bridge
    readonly property var stationNames: [
        "Vocabolario", "Libreria", "Alias", "Spezza", "Mix", "Qualita'", "Libro"
    ]

    function applyStation(i) {
        win.settingsOpen = false
        win.station = Math.max(0, Math.min(6, i))
        if (win.api) win.api.setStation(win.station)
    }

    function openSettings() { win.settingsOpen = true }
    function closeSettings() { win.settingsOpen = false }

    Shortcut {
        sequences: ["Esc"]
        onActivated: {
            if (win.settingsOpen) win.closeSettings()
            else win.close()
        }
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0
        StationRail {
            id: stationRail
            Layout.fillHeight: true
            current: win.station
            settingsActive: win.settingsOpen
            onSelected: function (i) { win.applyStation(i) }
            onOpenSettings: win.openSettings()
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0
            visible: !win.settingsOpen
            Rectangle {
                Layout.fillWidth: true
                height: 42
                color: Theme.panel
                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 16
                    anchors.rightMargin: 12
                    Text {
                        text: win.stationNames[win.station] || ""
                        color: Theme.text
                        font.pixelSize: 14
                        font.bold: true
                    }
                    Item { Layout.fillWidth: true }
                    Text {
                        id: statusLab
                        text: "Offline · sperimentale · non certificato"
                        color: Theme.textDim
                        font.pixelSize: 11
                    }
                    IconButton {
                        iconName: "x"
                        tip: "Chiudi Studio (Esc)"
                        danger: true
                        onClicked: win.close()
                    }
                }
            }
            Rectangle {
                Layout.fillWidth: true
                height: 36
                color: Theme.canvas
                Row {
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 16
                    spacing: 8
                    Repeater {
                        model: win.stationNames.length
                        delegate: Rectangle {
                            width: chipText.width + 16
                            height: 24
                            radius: 12
                            color: win.station === index ? Theme.accentSoft : Theme.surface
                            border.color: win.station === index ? Theme.accent : Theme.border
                            Text {
                                id: chipText
                                anchors.centerIn: parent
                                text: (index + 1).toString()
                                color: Theme.text
                                font.pixelSize: 11
                            }
                            MouseArea {
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: win.applyStation(index)
                            }
                        }
                    }
                }
            }
            StackLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: win.station
                VocabularyPage { bridge: win.api }
                LibraryPage { bridge: win.api }
                AliasPage { bridge: win.api }
                SplitPage { bridge: win.api }
                MixPage { bridge: win.api }
                QualityPage { bridge: win.api }
                BookPage { bridge: win.api }
            }
        }
        SettingsPage {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: win.settingsOpen
            bridge: win.api
            onCloseRequested: win.closeSettings()
        }
    }

    Connections {
        target: win.api
        function onStatusMessage(msg) { statusLab.text = msg }
        function onNavigateTo(i, phraseId) {
            win.settingsOpen = false
            win.station = i
            if (win.api)
                win.api.setStation(i)
        }
    }
}
