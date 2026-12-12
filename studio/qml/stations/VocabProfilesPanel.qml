import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: panel
    property var bridge
    property string query: ""
    property var sheet: ({})
    property string status: ""
    property bool busy: false

    function loadForm(form) {
        if (!bridge || !form) return
        panel.busy = true
        panel.status = "Carico scheda…"
        try {
            var raw = JSON.parse(bridge.profileLmpForm(form))
            panel.sheet = raw
            panel.status = raw.ok
                  ? ("OBSERVED " + (raw.observed_n || 0)
                     + " · UNKNOWN " + (raw.unknown_n || 0)
                     + " · porte " + (raw.doors_n || 0))
                  : (raw.reason || "Scheda non disponibile")
        } catch (e) {
            panel.sheet = {}
            panel.status = "Errore lettura scheda"
        }
        panel.busy = false
    }

    function applySearch() {
        var t = (searchField.text || "").trim()
        panel.query = t
        if (t) loadForm(t)
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 8

        Text {
            text: "Schede LMP"
            color: Theme.text
            font.pixelSize: 18
            font.bold: true
            Layout.fillWidth: true
        }
        Text {
            text: "Profilo per forma (e alias: stessa grafia). Morph OBSERVED; resto UNKNOWN onesto. Come LexO/VocBench: una scheda, porte leggibili."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            DarkField {
                id: searchField
                Layout.fillWidth: true
                placeholderText: "Scrivi una forma (es. cane, andrete, silenzio)…"
                onAccepted: panel.applySearch()
            }
            PrimaryButton {
                text: panel.busy ? "…" : "Apri scheda"
                enabled: !panel.busy
                onClicked: panel.applySearch()
            }
        }

        Text {
            visible: panel.status.length > 0
            text: panel.status
            color: Theme.accent
            font.pixelSize: 12
            Layout.fillWidth: true
        }
        Text {
            visible: panel.sheet.enrichment != null && panel.sheet.enrichment.ok === true
            text: {
                var h = (panel.sheet.enrichment && panel.sheet.enrichment.hits) || {}
                return "Fonti: OMW " + (h.omw_n || 0)
                       + " · Wiki " + (h.wiki_n || 0)
                       + " · UniMorph " + (h.unimorph_n || 0)
                       + " · T-PAS " + (h.tpas_n || 0)
                       + " · CompL " + (h.complit_n || 0)
                       + " · UD/LexIt " + (h.ud_lexit_n || 0)
                       + " (uso interno autore)"
            }
            color: Theme.textDim
            font.pixelSize: 11
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
        }

        Text {
            visible: panel.sheet.form != null
            text: panel.sheet.form || ""
            color: Theme.text
            font.pixelSize: 22
            font.family: Theme.serifFont
            Layout.fillWidth: true
        }
        Text {
            visible: (panel.sheet.note || "").length > 0
            text: panel.sheet.note || ""
            color: Theme.textDim
            wrapMode: Text.WordWrap
            font.pixelSize: 11
            Layout.fillWidth: true
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: availableWidth
            Column {
                width: parent.width
                spacing: 6
                Repeater {
                    model: panel.sheet.doors || []
                    delegate: Rectangle {
                        required property var modelData
                        width: parent.width
                        height: col.implicitHeight + 12
                        radius: 6
                        color: Theme.surface
                        border.color: (modelData.status === "OBSERVED"
                                       || modelData.status === "VALIDATED_SOURCE")
                                      ? Theme.accent : Theme.border
                        Column {
                            id: col
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.margins: 8
                            spacing: 2
                            Text {
                                width: parent.width
                                wrapMode: Text.WordWrap
                                color: Theme.text
                                font.pixelSize: 12
                                font.bold: true
                                text: (modelData.field_id || "")
                                      + (modelData.meaning_it
                                         ? (" — " + modelData.meaning_it)
                                         : "")
                            }
                            Text {
                                width: parent.width
                                wrapMode: Text.WordWrap
                                color: (modelData.status === "OBSERVED"
                                        || modelData.status === "VALIDATED_SOURCE")
                                       ? Theme.accent : Theme.textDim
                                font.pixelSize: 12
                                text: (modelData.status || "?")
                                      + " = "
                                      + (modelData.value != null ? ("" + modelData.value) : "—")
                                      + (modelData.source ? (" · src=" + modelData.source) : "")
                                      + (modelData.note ? (" · " + modelData.note) : "")
                            }
                        }
                    }
                }
            }
        }
    }
}
