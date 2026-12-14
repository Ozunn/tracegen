import QtQuick
import QtQuick.Layouts

Rectangle {
    id: leaf
    property var pageData: null
    property bool outerRight: true
    property bool darkMode: true
    property real cornerGlyph: 22
    property real cornerStroke: 1.6
    signal wordChosen(string form)

    readonly property int wordsTarget: 300
    readonly property color ink: darkMode ? Theme.text : Theme.paperInk
    readonly property color muted: darkMode ? Theme.textDim : "#666666"
    readonly property color emptyCol: darkMode ? Theme.textDim : "#999999"

    function pxForWords(boxW, boxH, nWords, avgChars) {
        var lo = 5
        var hi = 18
        var best = 5
        var chars = Math.max(4, avgChars)
        while (lo <= hi) {
            var mid = Math.floor((lo + hi) / 2)
            var gap = Math.max(2, Math.round(mid * 0.32))
            var wordW = Math.max(mid * 1.6, chars * mid * 0.58)
            var per = Math.max(1, Math.floor((boxW + gap) / (wordW + gap)))
            var lineH = mid * 1.45 + gap
            var lines = Math.max(1, Math.floor(boxH / lineH))
            if (per * lines >= nWords) {
                best = mid
                lo = mid + 1
            } else {
                hi = mid - 1
            }
        }
        return best
    }

    color: darkMode ? Theme.elevated : Theme.paper
    radius: 2
    border.color: darkMode ? Theme.border : "#D8D2C8"
    border.width: 1

    Item {
        anchors.fill: parent
        anchors.leftMargin: 18
        anchors.rightMargin: 18
        anchors.topMargin: 16
        anchors.bottomMargin: 36

        Row {
            id: seqRow
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: parent.top
            spacing: 8
            Repeater {
                model: leaf.pageData ? (leaf.pageData.path || []) : []
                delegate: GeoSymbol {
                    width: 16; height: 16
                    symbol: modelData
                    stroke: leaf.muted
                    strokeWidth: 1.2
                }
            }
        }

        GeoSymbol {
            id: mainSym
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: seqRow.bottom
            anchors.topMargin: 18
            width: 48; height: 48
            symbol: leaf.pageData ? (leaf.pageData.symbol || "circle") : "circle"
            stroke: leaf.ink
            strokeWidth: 2.2
            visible: !!leaf.pageData
        }

        Item {
            id: wordBox
            objectName: "bookWordBox"
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: mainSym.bottom
            anchors.topMargin: 12
            anchors.bottom: parent.bottom
            clip: true

            readonly property var forms: leaf.pageData ? (leaf.pageData.forms || []) : []
            readonly property real avgChars: {
                var n = forms.length
                if (!n)
                    return 8
                var sum = 0
                for (var i = 0; i < n; i++)
                    sum += ("" + forms[i]).length
                return Math.max(8, sum / n)
            }
            readonly property int planN: Math.max(forms.length, leaf.wordsTarget)
            property int wordPx: 8
            readonly property int wordGap: Math.max(2, Math.round(wordPx * 0.32))

            function refit() {
                if (width < 40 || height < 40)
                    return
                var px = leaf.pxForWords(width, height, planN, avgChars)
                wordPx = px
                Qt.callLater(tighten)
            }

            function tighten() {
                if (words.implicitHeight > height + 1 && wordPx > 5) {
                    wordPx = wordPx - 1
                    Qt.callLater(tighten)
                }
            }

            onWidthChanged: refit()
            onHeightChanged: refit()
            onAvgCharsChanged: refit()
            onPlanNChanged: refit()
            Component.onCompleted: refit()

            Flow {
                id: words
                objectName: "bookWords"
                width: parent.width
                spacing: wordBox.wordGap
                Repeater {
                    model: wordBox.forms
                    delegate: Text {
                        text: modelData
                        color: leaf.ink
                        font.family: Theme.serifFont
                        font.pixelSize: wordBox.wordPx
                        MouseArea {
                            anchors.fill: parent
                            cursorShape: Qt.PointingHandCursor
                            hoverEnabled: true
                            onClicked: leaf.wordChosen(modelData)
                            onEntered: parent.color = Theme.accent
                            onExited: parent.color = leaf.ink
                        }
                    }
                }
            }
        }

        Text {
            anchors.centerIn: parent
            visible: !leaf.pageData
            text: "Pagina vuota"
            color: leaf.emptyCol
            font.pixelSize: 14
        }
    }

    GeoSymbol {
        id: corner
        width: leaf.cornerGlyph
        height: leaf.cornerGlyph
        symbol: leaf.pageData ? (leaf.pageData.symbol || "circle") : "circle"
        stroke: leaf.muted
        strokeWidth: leaf.cornerStroke
        visible: !!leaf.pageData
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 14
        anchors.right: leaf.outerRight ? parent.right : undefined
        anchors.left: leaf.outerRight ? undefined : parent.left
        anchors.rightMargin: leaf.outerRight ? 14 : 0
        anchors.leftMargin: leaf.outerRight ? 0 : 14
    }
}
