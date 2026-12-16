import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: pane
    property var page
    property var sources: []

    readonly property var accents: [
        "#7A9A80", "#6A8FA8", "#C4A574", "#9A7A90",
        "#5F9E8C", "#8B7E66", "#7A8FA0", "#A67C6D"
    ]

    function accentFor(i) {
        return accents[i % accents.length]
    }

    function refresh() {
        if (!page || !page.bridge) return
        try {
            var src = JSON.parse(page.bridge.listSources())
            sources = src.rows || []
            page.sources = sources
        } catch (e) {}
    }

    function doImport(id) {
        if (!page || !page.bridge || !id) return
        page.bridge.importCatalogSource(id)
        refresh()
    }

    function doRemove(id) {
        if (!page || !page.bridge || !id) return
        page.bridge.removeCatalogSourceFromLibrary(id)
        refresh()
    }

    function showInList(row) {
        if (!page || !row) return
        page.searchText = row.id || ""
        page.mainTab = 1
        page.persist()
        Qt.callLater(function () { page.refreshPhrases() })
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 10

        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: "Ogni carta e' una fonte. Importa o togli frasi dalla Libreria e vedi subito il conteggio. "
                  + "«Vedi in elenco» apre la scheda Frasi filtrata su quella fonte."
        }

        RowLayout {
            PrimaryButton {
                text: "Importa tutte le validate"
                onClicked: {
                    if (page && page.bridge) {
                        page.bridge.importAllValidatedSources()
                        pane.refresh()
                    }
                }
            }
            GhostButton {
                text: "Aggiorna conteggi"
                onClicked: pane.refresh()
            }
            Item { Layout.fillWidth: true }
        }

        Flickable {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: width
            contentHeight: grid.implicitHeight
            boundsBehavior: Flickable.StopAtBounds

            Column {
                id: grid
                width: parent.width
                spacing: 10

                Repeater {
                    model: pane.sources
                    delegate: Rectangle {
                        required property var modelData
                        required property int index
                        width: grid.width
                        height: body.implicitHeight + 24
                        radius: Theme.radius
                        color: Theme.surface
                        border.color: Theme.border

                        Rectangle {
                            width: 5
                            anchors.left: parent.left
                            anchors.top: parent.top
                            anchors.bottom: parent.bottom
                            anchors.margins: 1
                            radius: 2
                            color: pane.accentFor(index)
                        }

                        ColumnLayout {
                            id: body
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.margins: 12
                            anchors.leftMargin: 16
                            spacing: 6

                            RowLayout {
                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.title || modelData.id
                                    color: Theme.text
                                    font.pixelSize: 15
                                    font.bold: true
                                    elide: Text.ElideRight
                                }
                                StatusChip {
                                    label: (modelData.in_library || 0) + " in Libreria"
                                    tone: (modelData.in_library || 0) > 0 ? "accent" : "neutral"
                                }
                                StatusChip {
                                    label: modelData.exists ? (modelData.rights || "ok") : "file assente"
                                    tone: modelData.exists ? "neutral" : "warn"
                                }
                            }
                            Text {
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                                color: Theme.textDim
                                font.pixelSize: 12
                                text: modelData.description || modelData.provenance || ""
                            }
                            Text {
                                Layout.fillWidth: true
                                elide: Text.ElideMiddle
                                color: Theme.textDim
                                font.pixelSize: 10
                                text: modelData.path || ""
                            }
                            RowLayout {
                                spacing: 8
                                PrimaryButton {
                                    text: "Importa / aggiorna"
                                    enabled: !!modelData.exists
                                    font.pixelSize: 11
                                    padding: 8
                                    onClicked: pane.doImport(modelData.id)
                                }
                                GhostButton {
                                    text: "Vedi in elenco"
                                    font.pixelSize: 11
                                    padding: 8
                                    onClicked: pane.showInList(modelData)
                                }
                                GhostButton {
                                    text: "Cartella"
                                    font.pixelSize: 11
                                    padding: 8
                                    onClicked: page.bridge.openSourcePath(modelData.path || "")
                                }
                                GhostButton {
                                    text: "Togli da Libreria"
                                    font.pixelSize: 11
                                    padding: 8
                                    onClicked: pane.doRemove(modelData.id)
                                }
                                Item { Layout.fillWidth: true }
                            }
                        }
                    }
                }
            }
        }
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(refresh)
    }
}
