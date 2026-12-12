import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

// Canvas destro: anteprima live + invarianti (albero resta a sinistra).
Rectangle {
    id: side
    property var panelRef
    color: Theme.surface
    radius: Theme.radius
    border.color: Theme.border

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 12
        spacing: 8

        Text {
            text: side.panelRef && side.panelRef.previewBusy
                  ? "Anteprima…"
                  : "Anteprima live"
            color: Theme.accent
            font.pixelSize: 14
            font.bold: true
            Layout.fillWidth: true
        }
        Text {
            visible: side.panelRef != null
            text: "Filtri ON " + (side.panelRef ? side.panelRef.filtersOn : 0)
                  + " · nuove +" + (side.panelRef ? side.panelRef.previewNew : 0)
            color: Theme.textDim
            font.pixelSize: 11
            Layout.fillWidth: true
        }

        ScrollView {
            id: previewScroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: availableWidth
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            Text {
                width: previewScroll.availableWidth
                text: {
                    if (!side.panelRef) return ""
                    if (side.panelRef.previewText.length)
                        return side.panelRef.previewText
                    return "Spunta i filtri a sinistra: qui vedi l'impatto sul dizionario."
                }
                color: Theme.text
                wrapMode: Text.WordWrap
                font.pixelSize: 12
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 1
            color: Theme.border
        }

        Text {
            visible: side.panelRef && side.panelRef.invariants.length > 0
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 10
            text: {
                if (!side.panelRef) return ""
                var lines = ["Sempre attivi:"]
                for (var i = 0; i < side.panelRef.invariants.length; i++)
                    lines.push("· " + (side.panelRef.invariants[i].label_it
                                      || side.panelRef.invariants[i].id))
                return lines.join("\n")
            }
        }
    }
}
