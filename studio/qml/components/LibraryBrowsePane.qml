import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: pane
    objectName: "libraryBrowse"
    property var page
    property int phraseOffset: 0
    readonly property int pageSize: 20
    property int matchN: 0
    property var viewRows: []
    property var pageChips: [1]
    property string shownId: ""
    property bool syncingPageField: false

    readonly property int pageCount: matchN <= 0 ? 1 : Math.ceil(matchN / pageSize)
    readonly property int currentPage: Math.floor(phraseOffset / pageSize) + 1

    function buildChips(pages, cur) {
        var out = []
        var i
        if (pages <= 12) {
            for (i = 1; i <= pages; i++)
                out.push(i)
            return out
        }
        var start = Math.max(1, cur - 3)
        var end = Math.min(pages, start + 6)
        start = Math.max(1, end - 6)
        if (start > 1)
            out.push(1)
        for (i = start; i <= end; i++) {
            if (!out.length || out[out.length - 1] !== i)
                out.push(i)
        }
        if (!out.length || out[out.length - 1] !== pages)
            out.push(pages)
        return out
    }

    function syncPageField() {
        if (!nav || !nav.pageField)
            return
        syncingPageField = true
        nav.pageField.text = "" + currentPage
        syncingPageField = false
    }

    function rebuildView() {
        var src = (page && page.rows) ? page.rows : []
        matchN = src.length
        var pages = src.length <= 0 ? 1 : Math.ceil(src.length / pageSize)
        var maxOff = (pages - 1) * pageSize
        if (phraseOffset > maxOff)
            phraseOffset = maxOff
        if (phraseOffset < 0)
            phraseOffset = 0
        viewRows = src.slice(phraseOffset, phraseOffset + pageSize)
        pageChips = buildChips(pages, Math.floor(phraseOffset / pageSize) + 1)
        syncPageField()
    }

    function presentSelection() {
        var src = (page && page.rows) ? page.rows : []
        if (!page || page.selected < 0 || page.selected >= src.length) {
            shownId = ""
            rebuildView()
            preview.showPhrase(null)
            return
        }
        var i = page.selected
        var off = Math.floor(i / pageSize) * pageSize
        if (phraseOffset !== off)
            phraseOffset = off
        shownId = page.currentId || ""
        var row = src[i]
        rebuildView()
        preview.showPhrase(row)
        var local = i - phraseOffset
        if (local >= 0 && local < viewRows.length)
            list.positionViewAtIndex(local, ListView.Contain)
    }

    function goToPage(num) {
        var src = (page && page.rows) ? page.rows : []
        var pages = src.length <= 0 ? 1 : Math.ceil(src.length / pageSize)
        var p = parseInt(num, 10)
        if (isNaN(p) || p < 1)
            p = 1
        if (p > pages)
            p = pages
        var off = (p - 1) * pageSize
        if (!src.length || !page) {
            phraseOffset = 0
            rebuildView()
            preview.showPhrase(null)
            return
        }
        var target = off
        if (page.selected >= off && page.selected < off + pageSize && page.selected < src.length)
            target = page.selected
        page.selectRow(target)
    }

    function moveSelection(delta) {
        var src = (page && page.rows) ? page.rows : []
        if (!src.length || !page)
            return
        var i = page.selected < 0 ? phraseOffset : page.selected + delta
        if (i < 0)
            i = 0
        if (i >= src.length)
            i = src.length - 1
        page.selectRow(i)
    }

    function keysFree() {
        return pane.visible && !search.activeFocus && !nav.pageField.activeFocus
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 8

        RowLayout {
            DarkCheckBox {
                text: "Anche non attive"
                checked: page.visibilityMode === "all"
                textColor: Theme.textDim
                Layout.preferredWidth: 150
                onToggled: function (on) { page.setVisibility(on ? "all" : "active") }
            }
            DarkCheckBox {
                text: "Solo non attive"
                checked: page.visibilityMode === "hidden"
                textColor: Theme.textDim
                Layout.preferredWidth: 140
                onToggled: function (on) { page.setVisibility(on ? "hidden" : "active") }
            }
            DarkCheckBox {
                text: "Solo residui"
                checked: page.onlyQa
                textColor: Theme.textDim
                Layout.preferredWidth: 120
                onToggled: function (on) {
                    page.onlyQa = on
                    page.refreshPhrases()
                    page.persist()
                }
            }
            Item { Layout.fillWidth: true }
            IconButton {
                iconName: "search"
                tip: "Scansiona residui (OCR/garbage)"
                primary: true
                onClicked: page.runQaScan()
            }
            IconButton {
                iconName: "refresh-cw"
                tip: "Aggiorna elenco"
                onClicked: page.refreshPhrases()
            }
        }

        Text {
            objectName: "libraryViewNote"
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: "Solo frasi ammesse, 20 per pagina. Lock salva una frase dal rastrello (parole), "
                  + "non dalla blacklist frasi."
                  + (page.viewNote ? (" · " + page.viewNote) : "")
        }

        DarkField {
            id: search
            objectName: "librarySearch"
            placeholderText: "Cerca nel testo o provenienza…"
            Layout.fillWidth: true
            text: page.searchText
            onTextChanged: {
                if (page.searchText === text) return
                page.searchText = text
                searchDebounce.restart()
            }
        }
        Timer {
            id: searchDebounce
            interval: 280
            repeat: false
            onTriggered: {
                page.refreshPhrases()
                page.persist()
            }
        }

        LibraryPageNav {
            id: nav
            Layout.fillWidth: true
            pageRef: pane
        }

        SplitView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            orientation: Qt.Horizontal
            handle: Rectangle { implicitWidth: 4; color: Theme.border }

            Rectangle {
                SplitView.preferredWidth: parent.width * 0.42
                SplitView.minimumWidth: 240
                SplitView.fillHeight: true
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ListView {
                    id: list
                    objectName: "libraryPhraseList"
                    anchors.fill: parent
                    anchors.margins: 6
                    clip: true
                    model: pane.viewRows
                    delegate: Rectangle {
                        required property var modelData
                        required property int index
                        width: list.width
                        height: 54
                        radius: 6
                        color: modelData.id === pane.shownId ? Theme.accentSoft
                              : (rowMa.containsMouse ? Theme.elevated
                                 : (index % 2 ? Theme.elevated : "transparent"))
                        border.color: modelData.id === pane.shownId ? Theme.accent : "transparent"
                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 8
                            opacity: modelData.cascade_hidden ? 0.45 : 1.0
                            Text {
                                text: String(modelData.n)
                                color: Theme.accent
                                font.bold: true
                                Layout.preferredWidth: 36
                            }
                            Text {
                                Layout.fillWidth: true
                                text: modelData.text
                                color: modelData.cascade_hidden ? Theme.textDim : Theme.text
                                elide: Text.ElideRight
                                font.pixelSize: 13
                            }
                            StatusChip {
                                visible: (modelData.preview_state || "") === "candidato"
                                label: "candidato"
                                tone: "warn"
                            }
                            StatusChip {
                                visible: !!modelData.diagnostic_preview
                                label: "diagnosi"
                                tone: "warn"
                            }
                            StatusChip {
                                visible: (modelData.fragment_conflict || "").length > 0
                                label: "ripetuto"
                                tone: "warn"
                            }
                            StatusChip {
                                visible: (modelData.qa_flags || []).length > 0
                                label: "residuo"
                                tone: "warn"
                            }
                            StatusChip {
                                visible: !!modelData.has_passport
                                label: "lock"
                                tone: "accent"
                            }
                            StatusChip {
                                visible: !!modelData.phrase_blacklisted
                                label: "BL frase"
                                tone: "warn"
                            }
                            StatusChip {
                                label: (modelData.provenance || modelData.source || "").slice(0, 16)
                                tone: "neutral"
                            }
                        }
                        MouseArea {
                            id: rowMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: page.selectRow(pane.phraseOffset + index)
                        }
                    }
                }
                Text {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.leftMargin: 16
                    anchors.rightMargin: 16
                    visible: pane.viewRows.length === 0
                    wrapMode: Text.WordWrap
                    text: page.viewNote || "Nessuna frase con questo filtro."
                    color: Theme.textDim
                    font.pixelSize: 13
                    horizontalAlignment: Text.AlignHCenter
                }
            }

            LibraryPreviewPane {
                id: preview
                SplitView.fillWidth: true
                SplitView.minimumWidth: 280
                SplitView.fillHeight: true
                page: pane.page
            }
        }
    }

    Component.onCompleted: {
        if (page && page.searchText)
            search.text = page.searchText
    }
}
