import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

ColumnLayout {
    id: foot
    property var panelRef
    property var bridge
    spacing: 8

    RowLayout {
        spacing: 8
        PrimaryButton {
            text: foot.panelRef && foot.panelRef.busy ? "Rastrello…" : "Esegui rastrello"
            enabled: foot.panelRef && !foot.panelRef.busy && !(foot.bridge && foot.bridge.busy)
            onClicked: if (foot.panelRef) foot.panelRef.runRastrello()
        }
        PrimaryButton {
            text: foot.panelRef && foot.panelRef.busy ? "Annulla lavoro" : "Annulla selezione"
            onClicked: {
                if (foot.panelRef && foot.panelRef.busy && foot.bridge)
                    foot.bridge.cancelJob()
                else if (foot.panelRef)
                    foot.panelRef.cancelSelection()
            }
        }
        ProgressBar {
            visible: foot.panelRef && foot.panelRef.busy
            Layout.fillWidth: true
            Layout.preferredWidth: 180
            from: 0
            to: 100
            value: foot.panelRef ? foot.panelRef.jobPct : 0
        }
        Text {
            visible: foot.panelRef && foot.panelRef.busy
            text: (foot.panelRef ? foot.panelRef.jobPct : 0) + "% "
                  + (foot.panelRef ? foot.panelRef.jobMsg : "")
            color: Theme.textDim
            font.pixelSize: 11
            elide: Text.ElideRight
            Layout.maximumWidth: 220
        }
        Item { Layout.fillWidth: true; visible: !(foot.panelRef && foot.panelRef.busy) }
    }
    Text {
        visible: foot.panelRef && foot.panelRef.report.length > 0
        text: foot.panelRef ? foot.panelRef.report : ""
        color: Theme.textDim
        wrapMode: Text.WordWrap
        Layout.fillWidth: true
        font.pixelSize: 12
    }
    Connections {
        target: foot.bridge
        function onJobProgress(pct, msg) {
            if (!foot.panelRef || !foot.panelRef.busy) return
            foot.panelRef.jobPct = pct
            foot.panelRef.jobMsg = msg || ""
        }
        function onJobFinished(kind) {
            if (foot.panelRef) foot.panelRef.onRastrelloJobDone(kind)
        }
    }
}
