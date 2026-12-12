import QtQuick
import QtQuick.Controls
import "../components"

// Riga piatta albero (group|leaf). Niente ricorsione QML.
Item {
    id: rowRoot
    property var rowData: ({})
    property var panelRef
    property bool groupCollapsed: false

    width: parent ? parent.width : 400
    height: (rowData.row_kind === "group")
            ? Math.max(28, groupLabel.implicitHeight + 8)
            : Math.max(26, leafBox.implicitHeight + 4)

    Text {
        id: groupLabel
        visible: rowData.row_kind === "group"
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        leftPadding: (rowData.depth || 0) * 14
        text: (rowRoot.groupCollapsed ? "> " : "v ")
              + (rowData.label_it || "")
              + (rowData.n_leaves != null ? (" (" + rowData.n_leaves + ")") : "")
        color: Theme.accent
        font.pixelSize: 13
        font.bold: true
        wrapMode: Text.WordWrap
    }

    MouseArea {
        visible: rowData.row_kind === "group"
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        // Non mangiare la rotellina: la ListView deve scorrere
        propagateComposedEvents: true
        onClicked: {
            if (panelRef) panelRef.toggleGroup(rowData.id)
        }
        onWheel: function (wheel) {
            wheel.accepted = false
        }
    }

    DarkCheckBox {
        id: leafBox
        visible: rowData.row_kind === "leaf"
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        leftPad: (rowData.depth || 0) * 14
        checkable: !!rowData.checkable
        checked: !!rowData.enabled
        text: {
            var t = rowData.label_it || rowData.filter_id || ""
            if (rowData.applied)
                t = t + " [gia' sul dizionario]"
            if (!rowData.checkable && rowData.blocked_reason_it)
                t = t + " — " + rowData.blocked_reason_it
            return t
        }
        textColor: rowData.checkable ? Theme.text : Theme.textDim
        onToggled: function (on) {
            if (panelRef && rowData.checkable)
                panelRef.setFilterEnabled(rowData.filter_id, on)
        }
    }
}
