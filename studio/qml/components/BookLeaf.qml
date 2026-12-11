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

    readonly property color ink: darkMode ? Theme.text : Theme.paperInk
    readonly property color muted: darkMode ? Theme.textDim : "#666666"
    readonly property color emptyCol: darkMode ? Theme.textDim : "#999999"

    color: darkMode ? Theme.elevated : Theme.paper
    radius: 2
    border.color: darkMode ? Theme.border : "#D8D2C8"
    border.width: 1

    Item {
        anchors.fill: parent
        anchors.margins: 22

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

        Flow {
            id: words
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: mainSym.bottom
            anchors.topMargin: 28
            width: parent.width - 8
            spacing: 16
            Repeater {
                model: leaf.pageData ? (leaf.pageData.forms || []) : []
                delegate: Text {
                    text: modelData
                    color: leaf.ink
                    font.family: Theme.serifFont
                    font.pixelSize: 20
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
