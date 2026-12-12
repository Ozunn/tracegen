import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    property bool open: false
    property int blackN: 0
    property var categories: []
    signal closeRequested()
    signal openToggleRequested()
    signal seedRequested()
    signal clearRequested()
    signal categoryBan(string catId)
    signal categoryAllow(string catId)

    // Maniglia laterale destra
    Rectangle {
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.right: parent.right
        anchors.topMargin: 72
        anchors.bottomMargin: 72
        width: 18
        z: 25
        radius: 8
        color: root.open ? Theme.accentSoft : Theme.elevated
        border.color: root.open ? Theme.accent : Theme.border
        Text {
            anchors.centerIn: parent
            text: root.open ? "‹" : "›"
            color: Theme.accent
            font.pixelSize: 14
            font.bold: true
        }
        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            hoverEnabled: true
            onClicked: root.openToggleRequested()
            ToolTip.visible: containsMouse
            ToolTip.text: root.open ? "Chiudi blacklist" : "Apri blacklist"
            ToolTip.delay: 250
        }
    }

    Rectangle {
        anchors.fill: parent
        color: "#80000000"
        visible: root.open
        z: 20
        MouseArea {
            anchors.fill: parent
            onClicked: root.closeRequested()
        }
    }

    Rectangle {
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.right: parent.right
        width: root.open ? 300 : 0
        color: Theme.panel
        border.color: Theme.border
        z: 21
        clip: true
        Behavior on width { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: root.open ? 12 : 0
            spacing: 8
            opacity: root.open ? 1 : 0
            RowLayout {
                Text { text: "Blacklist"; color: Theme.text; font.pixelSize: 16; font.bold: true; Layout.fillWidth: true }
                IconButton { iconName: "x"; tip: "Chiudi"; onClicked: root.closeRequested() }
            }
            Text {
                text: "Tutto il resto e' ammesso. Gruppi = esclusione in blocco."
                color: Theme.textDim
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
                font.pixelSize: 11
            }
            Text {
                text: "Qui NON vedi i filtri del Rastrello (albero Morph). Quelli stanno nella tab «Rastrello». Qui solo 8 gruppi grossi + conteggio escluse."
                color: Theme.accent
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
                font.pixelSize: 11
            }
            StatusChip { label: root.blackN + " escluse"; tone: root.blackN ? "fail" : "neutral" }
            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                ColumnLayout {
                    width: 276
                    spacing: 8
                    Repeater {
                        model: root.categories
                        delegate: Rectangle {
                            Layout.fillWidth: true
                            height: 64
                            radius: 8
                            color: Theme.surface
                            border.color: Theme.border
                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 8
                                Text {
                                    text: modelData.label || modelData.id
                                    color: Theme.text
                                    font.pixelSize: 12
                                    elide: Text.ElideRight
                                    Layout.fillWidth: true
                                }
                                RowLayout {
                                    IconButton {
                                        iconName: "ban"; tip: "Escludi gruppo"; danger: true
                                        implicitWidth: 30; implicitHeight: 30; iconSize: 14
                                        onClicked: root.categoryBan(modelData.id)
                                    }
                                    IconButton {
                                        iconName: "shield-off"; tip: "Riammetti gruppo"
                                        implicitWidth: 30; implicitHeight: 30; iconSize: 14
                                        onClicked: root.categoryAllow(modelData.id)
                                    }
                                    Item { Layout.fillWidth: true }
                                }
                            }
                        }
                    }
                }
            }
            IconButton {
                iconName: "shield-ban"
                tip: "Apri e esegui Rastrello (filtri manifesto)"
                Layout.fillWidth: true
                onClicked: root.seedRequested()
            }
            Text {
                text: "Icone grigie = pulsanti azione (escludi / riammetti), non «filtro acceso». Filtri manifesto = tab Rastrello."
                color: Theme.textDim
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
                font.pixelSize: 10
            }
            IconButton {
                iconName: "trash-2"; tip: "Svuota blacklist"; danger: true
                Layout.fillWidth: true
                onClicked: root.clearRequested()
            }
        }
    }
}
