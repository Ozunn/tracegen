import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: nav
    property var pageRef
    property alias pageField: pageField
    spacing: 6

    RowLayout {
        spacing: 4
        IconButton {
            iconName: "chevron-left"
            tip: "Pagina precedente"
            enabled: pageRef.currentPage > 1
            onClicked: pageRef.goToPage(pageRef.currentPage - 1)
        }
        Text {
            text: "Pag."
            color: Theme.textDim
            font.pixelSize: 11
        }
        DarkField {
            id: pageField
            objectName: "libraryPageField"
            Layout.preferredWidth: 64
            horizontalAlignment: Text.AlignHCenter
            inputMethodHints: Qt.ImhDigitsOnly
            validator: IntValidator { bottom: 1; top: 9999 }
            onEditingFinished: {
                if (!pageRef || pageRef.syncingPageField) return
                pageRef.goToPage(text)
            }
            Keys.onPressed: function (event) {
                if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                    pageRef.goToPage(pageField.text)
                    event.accepted = true
                }
            }
        }
        Text {
            text: "/ " + pageRef.pageCount
            color: Theme.textDim
            font.pixelSize: 11
        }
        IconButton {
            iconName: "chevron-right"
            tip: "Pagina successiva"
            enabled: pageRef.currentPage < pageRef.pageCount
            onClicked: pageRef.goToPage(pageRef.currentPage + 1)
        }
        Repeater {
            model: pageRef.pageChips
            delegate: Rectangle {
                required property var modelData
                property int num: Number(modelData)
                width: chipTxt.implicitWidth + 14
                height: 24
                radius: 12
                color: num === pageRef.currentPage ? Theme.accentSoft : Theme.surface
                border.color: num === pageRef.currentPage ? Theme.accent : Theme.border
                Text {
                    id: chipTxt
                    anchors.centerIn: parent
                    text: String(num)
                    color: Theme.text
                    font.pixelSize: 11
                }
                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: pageRef.goToPage(num)
                }
            }
        }
        Item { Layout.fillWidth: true }
    }

    Item {
        // I tasti non devono entrare nel layout: il Repeater li mette nel genitore.
        Layout.preferredWidth: 0
        Layout.preferredHeight: 0
        Layout.maximumHeight: 0
        Layout.maximumWidth: 0
        visible: false
        Shortcut {
            sequences: ["Right", "PgDown"]
            enabled: pageRef.keysFree()
            onActivated: pageRef.goToPage(pageRef.currentPage + 1)
        }
        Shortcut {
            sequences: ["Left", "PgUp"]
            enabled: pageRef.keysFree()
            onActivated: pageRef.goToPage(pageRef.currentPage - 1)
        }
        Shortcut {
            sequences: ["Down"]
            enabled: pageRef.keysFree()
            onActivated: pageRef.moveSelection(1)
        }
        Shortcut {
            sequences: ["Up"]
            enabled: pageRef.keysFree()
            onActivated: pageRef.moveSelection(-1)
        }
    }
}
