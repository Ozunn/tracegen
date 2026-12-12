import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property var bridge
    // Apre sulla guida Schede LMP (DEFERRED / diciture)
    property int section: 2
    signal closeRequested()

    readonly property var sections: [
        { title: "Percorso 1→7", hint: "Come muoversi nello Studio" },
        { title: "Ruoli (VERB…)", hint: "Etichette grammaticali" },
        { title: "Schede LMP", hint: "DEFERRED e diciture" },
        { title: "Blacklist", hint: "Escludere parole" },
        { title: "Mix", hint: "Densita' e A/B" }
    ]

    Rectangle {
        anchors.fill: parent
        color: Theme.canvas
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 12

        RowLayout {
            spacing: 10
            IconButton {
                iconName: "chevron-left"
                tip: "Torna allo Studio"
                onClicked: page.closeRequested()
            }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 2
                Text {
                    text: "Impostazioni e guide"
                    color: Theme.text
                    font.pixelSize: 24
                    font.family: Theme.serifFont
                    font.bold: true
                }
                Text {
                    text: "Guide rapide · non tocca CURRENT ne' i libri certificati"
                    color: Theme.textDim
                    font.pixelSize: 13
                }
            }
            IconButton {
                iconName: "x"
                tip: "Chiudi"
                danger: true
                onClicked: page.closeRequested()
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 14

            Rectangle {
                Layout.preferredWidth: Math.min(240, page.width * 0.22)
                Layout.minimumWidth: 200
                Layout.fillHeight: true
                radius: Theme.radius
                color: Theme.panel
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 8
                    Text {
                        text: "Indice"
                        color: Theme.accent
                        font.pixelSize: 13
                        font.bold: true
                    }
                    Repeater {
                        model: page.sections
                        delegate: Rectangle {
                            required property var modelData
                            required property int index
                            Layout.fillWidth: true
                            implicitHeight: navCol.implicitHeight + 16
                            radius: 8
                            color: page.section === index
                                   ? Theme.accentSoft
                                   : (navMa.containsMouse ? Theme.hover : Theme.surface)
                            border.color: page.section === index ? Theme.accent : Theme.border
                            border.width: page.section === index ? 2 : 1
                            ColumnLayout {
                                id: navCol
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                anchors.leftMargin: 10
                                anchors.rightMargin: 10
                                spacing: 2
                                Text {
                                    text: modelData.title
                                    color: Theme.text
                                    font.pixelSize: 14
                                    font.bold: true
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                }
                                Text {
                                    text: modelData.hint
                                    color: Theme.textDim
                                    font.pixelSize: 12
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                }
                            }
                            MouseArea {
                                id: navMa
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: page.section = index
                            }
                        }
                    }
                    Item { Layout.fillHeight: true }
                    Rectangle {
                        Layout.fillWidth: true
                        implicitHeight: resetCol.implicitHeight + 14
                        radius: 8
                        color: Theme.surface
                        border.color: Theme.border
                        ColumnLayout {
                            id: resetCol
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.margins: 8
                            spacing: 6
                            Text {
                                text: "Preferenze UI"
                                color: Theme.text
                                font.pixelSize: 12
                                font.bold: true
                            }
                            RowLayout {
                                IconButton {
                                    iconName: "rotate-ccw"
                                    tip: "Ripristina preferenze UI"
                                    onClicked: if (bridge) bridge.resetUiPrefs()
                                }
                                Text {
                                    Layout.fillWidth: true
                                    wrapMode: Text.WordWrap
                                    color: Theme.textDim
                                    font.pixelSize: 11
                                    text: "Ripristina layout. Non cancella frasi o blacklist."
                                }
                            }
                        }
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: Theme.radius
                color: Theme.panel
                border.color: Theme.border
                ScrollView {
                    id: bodyScroll
                    anchors.fill: parent
                    anchors.margins: 4
                    clip: true
                    contentWidth: availableWidth
                    ColumnLayout {
                        width: Math.max(320, bodyScroll.availableWidth - 8)
                        spacing: 0

                        SettingsStudioGuide {
                            visible: page.section !== 2
                            Layout.fillWidth: true
                            Layout.margins: 16
                            section: page.section
                            canvasWidth: bodyScroll.availableWidth
                        }

                        SettingsLmpGuide {
                            visible: page.section === 2
                            Layout.fillWidth: true
                            Layout.margins: 16
                        }

                        Item { height: 20; Layout.fillWidth: true }
                    }
                }
            }
        }
    }
}
