import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import "../components"

Item {
    id: page
    property var bridge
    property var book: ({ pages: [] })
    property int spread: 0
    property var seq: []
    property string feedback: ""
    property real zoom: 1.0
    property bool darkLeaves: true
    property bool bootLoaded: false

    readonly property real spreadPad: 14
    readonly property real leafAspect: 419.528 / 595.276

    function pageImage(i) {
        var item = pageAt(i)
        return item && item.image ? item.image : ""
    }

    function refresh() {
        try {
            var raw = bridge.loadBook()
            book = JSON.parse(raw)
            spread = 0
            seq = []
            var n = (book.pages || []).length
            feedback = book.ok
                ? (book.reason || ("Pagine " + n))
                : (book.reason || "errore load")
        } catch (e) {
            book = ({ pages: [] })
            feedback = "refresh err: " + e
        }
    }

    function pageAt(i) {
        var pages = book.pages || []
        return i >= 0 && i < pages.length ? pages[i] : null
    }

    function choose(p, form) {
        if (!p) return
        var res = JSON.parse(bridge.validateChoice(JSON.stringify(seq), JSON.stringify(p), form))
        if (!res.ok) {
            feedback = res.message || res.reason
            return
        }
        var next = seq.slice()
        next.push({ family_id: p.family_id, symbol: p.symbol, form: form, page_id: p.page_id })
        seq = next
        feedback = res.next ? "Ok. Prossimo simbolo del percorso." : "Traccia completa"
    }

    function undoLast() {
        if (seq.length === 0) return
        seq = seq.slice(0, seq.length - 1)
        feedback = "Ultima scelta annullata"
    }

    function maxSpread() {
        return Math.max(0, Math.floor(((book.pages || []).length - 1) / 2))
    }

    readonly property real zoomMin: 0.5
    readonly property real zoomMax: 4.0

    function nudgeZoom(delta) {
        var next = Math.max(page.zoomMin, Math.min(page.zoomMax, page.zoom + delta))
        if (next === page.zoom)
            return
        var vx = scroller.width > 0 ? (scroller.contentX + scroller.width / 2) / Math.max(1, scroller.contentWidth) : 0.5
        var vy = scroller.height > 0 ? (scroller.contentY + scroller.height / 2) / Math.max(1, scroller.contentHeight) : 0.5
        page.zoom = next
        Qt.callLater(function () {
            scroller.contentX = Math.max(0, vx * scroller.contentWidth - scroller.width / 2)
            scroller.contentY = Math.max(0, vy * scroller.contentHeight - scroller.height / 2)
        })
    }

    FileDialog {
        id: exportDlg
        fileMode: FileDialog.SaveFile
        nameFilters: ["PDF (*.pdf)"]
        onAccepted: {
            var pth = selectedFile.toString().replace("file:///", "").replace("file://", "")
            var r = JSON.parse(bridge.exportBook(pth))
            feedback = r.ok ? ("PDF: " + r.path) : (r.reason || "export fallito")
        }
    }

    Keys.onPressed: (event) => {
        if (event.key === Qt.Key_Left) {
            spread = Math.max(0, spread - 1); event.accepted = true
        } else if (event.key === Qt.Key_Right) {
            spread = Math.min(maxSpread(), spread + 1); event.accepted = true
        } else if (event.key === Qt.Key_Backspace) {
            undoLast(); event.accepted = true
        } else if (event.key === Qt.Key_Home) {
            spread = 0; event.accepted = true
        } else if (event.key === Qt.Key_Plus || event.key === Qt.Key_Equal) {
            nudgeZoom(0.2); event.accepted = true
        } else if (event.key === Qt.Key_Minus) {
            nudgeZoom(-0.2); event.accepted = true
        }
    }
    focus: true

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 12
        spacing: 6

        RowLayout {
            spacing: 6
            Text {
                text: "Libro"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            IconButton {
                iconName: "sun"
                tip: "Il foglio resta chiaro, come nel PDF"
                onClicked: feedback = "Il foglio resta chiaro, come nel PDF. Lo sfondo del programma resta scuro."
            }
            IconButton { iconName: "refresh-cw"; tip: "Ricarica libro"; onClicked: refresh() }
            IconButton { iconName: "book-open"; tip: "Esporta PDF"; onClicked: exportDlg.open() }
            IconButton { iconName: "undo-2"; tip: "Annulla ultima scelta"; onClicked: undoLast() }
            IconButton {
                iconName: "arrow-up"
                tip: "Promuovi a CURRENT (bloccato in 035)"
                onClicked: {
                    var r = JSON.parse(bridge.promoteCurrent())
                    feedback = r.message || r.reason
                }
            }
            IconButton {
                iconName: "rotate-ccw"
                tip: "Ricomincia traccia"
                primary: true
                onClicked: { seq = []; feedback = "Traccia vuota" }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            implicitHeight: Math.min(48, fbText.implicitHeight + 16)
            color: Theme.panel
            radius: Theme.radius
            border.color: Theme.border
            Text {
                id: fbText
                anchors.fill: parent
                anchors.margins: 8
                text: feedback
                color: Theme.warn
                wrapMode: Text.WordWrap
                font.pixelSize: 12
            }
        }

        Flickable {
            id: scroller
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            flickableDirection: Flickable.HorizontalAndVerticalFlick
            contentWidth: Math.max(width, sheet.width)
            contentHeight: Math.max(height, sheet.height)

            readonly property real pairGap: 20
            readonly property real leafH: Math.min(
                height * 0.94,
                (width - pairGap - spreadPad * 2) / (2 * leafAspect)
            )
            readonly property real leafW: leafH * leafAspect

            Item {
                id: sheet
                width: Math.max(scroller.width, pair.width * page.zoom)
                height: Math.max(scroller.height, pair.height * page.zoom)

                Row {
                    id: pair
                    objectName: "bookPair"
                    anchors.centerIn: parent
                    spacing: scroller.pairGap
                    scale: page.zoom
                    transformOrigin: Item.Center
                    Rectangle {
                        width: scroller.leafW
                        height: scroller.leafH
                        color: Theme.paper
                        border.color: Theme.border
                        Image {
                            anchors.fill: parent
                            source: page.pageImage(spread * 2)
                            fillMode: Image.PreserveAspectFit
                            cache: true
                        }
                    }
                    Rectangle {
                        width: scroller.leafW
                        height: scroller.leafH
                        color: Theme.paper
                        border.color: Theme.border
                        Image {
                            anchors.fill: parent
                            source: page.pageImage(spread * 2 + 1)
                            fillMode: Image.PreserveAspectFit
                            cache: true
                        }
                    }
                }
            }

            WheelHandler {
                onWheel: function (w) {
                    var step = (w.modifiers & Qt.ControlModifier) ? 0.25 : 0.15
                    page.nudgeZoom(w.angleDelta.y > 0 ? step : -step)
                }
            }
        }

        RowLayout {
            spacing: 8
            IconButton {
                iconName: "chevron-left"
                tip: "Bifoglio precedente"
                onClicked: spread = Math.max(0, spread - 1)
            }
            Slider {
                from: page.zoomMin; to: page.zoomMax; value: page.zoom
                Layout.preferredWidth: 160
                onMoved: page.nudgeZoom(value - page.zoom)
            }
            Text {
                text: Math.round(page.zoom * 100) + "%"
                color: Theme.textDim
                font.pixelSize: 11
                Layout.preferredWidth: 40
            }
            Slider {
                from: 0; to: Math.max(1, maxSpread()); value: spread
                stepSize: 1
                snapMode: Slider.SnapAlways
                Layout.fillWidth: true
                onMoved: spread = Math.round(value)
            }
            Text {
                text: "Bifoglio " + (spread + 1) + "/" + (maxSpread() + 1)
                color: Theme.textDim
                font.pixelSize: 11
                Layout.preferredWidth: 90
            }
            IconButton {
                iconName: "chevron-right"
                tip: "Bifoglio successivo"
                onClicked: spread = Math.min(maxSpread(), spread + 1)
            }
        }

        Text {
            text: book.footer
                  ? book.footer
                  : (book.diagnostic
                     ? "Diagnostico: stesso PDF delle pagine a schermo. Non è una pubblicazione."
                     : ("Traccia: " + (seq.length ? seq.map(function (s) { return s.form }).join(" ") : "—")))
            color: Theme.text
            font.pixelSize: 12
            Layout.fillWidth: true
            elide: Text.ElideRight
        }

        Text {
            visible: !!book.diagnostic
            text: book.measures ? book.measures : "Misure: non misurato"
            color: Theme.textDim
            font.pixelSize: 11
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
        }

        Text {
            text: book.diagnostic
                  ? ("Impronta del diagnostico: " + String(book.pdf_sha256 || "").slice(0, 16)
                     + "… · istantanea " + (book.snapshot_id || "—")
                     + " · solo prova, non versione ufficiale · rotella = zoom fino a 400% · trascina = sposta il foglio · frecce = sfoglia")
                  : ("CURRENT hash: " + (book.current_hash || bridge.currentHash()).slice(0, 16)
                     + "… · rotella = zoom fino a 400% · trascina = sposta il foglio · frecce = sfoglia")
            color: Theme.textDim
            font.pixelSize: 10
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
        }
    }

    onSpreadChanged: if (spread > maxSpread()) spread = maxSpread()

    readonly property int stationIndex: 6

    function isStationCurrent() {
        return !!(bridge && bridge.station === page.stationIndex)
    }

    function ensureBootLoaded() {
        if (page.bootLoaded || !isStationCurrent())
            return
        page.bootLoaded = true
        refresh()
    }

    Connections {
        target: bridge
        function onDataChanged() {
            if (isStationCurrent())
                refresh()
        }
        function onStationChanged() {
            if (isStationCurrent())
                Qt.callLater(ensureBootLoaded)
        }
        function onJobFinished(kind) {
            if (kind === "mix")
                refresh()
        }
    }

    Component.onCompleted: Qt.callLater(ensureBootLoaded)
}
