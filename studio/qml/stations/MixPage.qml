import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property var bridge
    property var feas: ({})
    property var last: ({})
    property var kdpPresets: []
    property string kdpPresetId: "kdp_6x9"
    property string kdpHint: ""

    function pushMix() {
        last = JSON.parse(bridge.updateMix(
            pagesSlider.value, densSlider.value,
            verbSlider.value, advSlider.value, adjSlider.value, nounSlider.value,
            balSlider.value
        ))
        feas = last.feasibility || JSON.parse(bridge.feasibility())
        refreshKdpHint()
    }

    function refreshKdpHint() {
        if (!bridge) return
        try {
            var b = JSON.parse(bridge.kdpBudget(page.kdpPresetId, Math.round(pagesSlider.value)))
            if (b.ok) {
                var m = b.margins_in || {}
                kdpHint = (b.label || page.kdpPresetId)
                    + " · fuori " + (m.outside || "?") + "\" · gutter "
                    + (m.gutter || "?") + "\" · ~"
                    + (b.words_per_page_est || "?") + " parole/pag"
            } else {
                kdpHint = b.reason || "preset non valido"
            }
        } catch (e) {
            kdpHint = ""
        }
    }

    function loadPresets() {
        if (!bridge) return
        try {
            var raw = JSON.parse(bridge.kdpPresets())
            kdpPresets = raw.presets || []
            var labels = []
            for (var i = 0; i < kdpPresets.length; i++)
                labels.push(kdpPresets[i].label)
            kdpBox.model = labels
            var idx = 0
            for (var j = 0; j < kdpPresets.length; j++) {
                if (kdpPresets[j].id === page.kdpPresetId) { idx = j; break }
            }
            kdpBox.currentIndex = idx
            refreshKdpHint()
        } catch (e) {}
    }

    function applyAlternative(alt) {
        if (!alt) return
        if (alt.n_pages !== undefined) pagesSlider.value = alt.n_pages
        if (alt.density !== undefined) densSlider.value = alt.density
        if (alt.family_balance !== undefined) balSlider.value = alt.family_balance
        pushMix()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 12
        RowLayout {
            Text {
                text: "Composizione"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            IconButton {
                iconName: bridge.busy ? "loader-circle" : "play"
                tip: bridge.busy ? "Generazione in corso" : "Genera snapshot"
                primary: true
                enabled: !bridge.busy && feas.possible !== false
                onClicked: last = JSON.parse(bridge.buildSnapshot(35))
            }
            IconButton {
                iconName: "square"
                tip: "Annulla operazione in corso"
                enabled: bridge.busy
                danger: true
                onClicked: bridge.cancelJob()
            }
        }
        Connections {
            target: bridge
            function onJobFinished(kind) {
                if (kind === "mix" || kind === "error") {
                    try { last = JSON.parse(bridge.lastJson) } catch (e) {}
                    feas = last.feasibility || feas
                }
            }
        }
        Text {
            text: "Richiesto vs ottenibile. Formato tipografico = solo preset Amazon KDP (menu a tendina)."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 72
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            RowLayout {
                anchors.fill: parent
                anchors.margins: 12
                spacing: 12
                Text {
                    text: "Formato KDP"
                    color: Theme.accent
                    font.pixelSize: 13
                    font.bold: true
                }
                ComboBox {
                    id: kdpBox
                    Layout.preferredWidth: 280
                    model: []
                    onActivated: {
                        if (currentIndex < 0 || currentIndex >= page.kdpPresets.length) return
                        page.kdpPresetId = page.kdpPresets[currentIndex].id
                        bridge.setKdpPreset(page.kdpPresetId)
                        refreshKdpHint()
                        pushMix()
                    }
                    background: Rectangle {
                        radius: Theme.radius
                        color: Theme.input
                        border.color: Theme.border
                    }
                    contentItem: Text {
                        text: kdpBox.displayText
                        color: Theme.text
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 10
                        elide: Text.ElideRight
                    }
                }
                Text {
                    Layout.fillWidth: true
                    text: page.kdpHint
                    color: Theme.textDim
                    wrapMode: Text.WordWrap
                    font.pixelSize: 11
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 14
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.minimumHeight: 220
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 8
                    Text { text: "Scala libro"; color: Theme.accent; font.pixelSize: 13; font.bold: true }
                    CompactMixControl {
                        id: pagesSlider
                        label: "Pagine"; from: 4; to: 200; value: 8; stepSize: 1
                        Layout.fillWidth: true
                        onUserMoved: { pushMix(); refreshKdpHint() }
                    }
                    CompactMixControl {
                        id: densSlider
                        label: "Densita'"; from: 1; to: 8; value: 2; stepSize: 1
                        Layout.fillWidth: true
                        onUserMoved: pushMix()
                    }
                    CompactMixControl {
                        id: balSlider
                        label: "Bilancio A/B"; from: 0; to: 100; value: 50
                        Layout.fillWidth: true
                        onUserMoved: pushMix()
                    }
                    Text {
                        text: "0 = solo B · 100 = solo A · 50 = misto · max 200 pagine"
                        color: Theme.textDim
                        font.pixelSize: 11
                    }
                    Item { Layout.fillHeight: true }
                }
            }
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.minimumHeight: 220
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 6
                    Text { text: "Preferenze lessicali"; color: Theme.accent; font.pixelSize: 13; font.bold: true }
                    GridLayout {
                        Layout.fillWidth: true
                        columns: 2
                        columnSpacing: 8
                        rowSpacing: 6
                        CompactMixControl {
                            id: verbSlider
                            label: "Verbi"; from: 0; to: 100; value: 25; trackWidth: 80
                            onUserMoved: pushMix()
                        }
                        CompactMixControl {
                            id: advSlider
                            label: "Avverbi"; from: 0; to: 100; value: 25; trackWidth: 80
                            onUserMoved: pushMix()
                        }
                        CompactMixControl {
                            id: adjSlider
                            label: "Aggettivi"; from: 0; to: 100; value: 25; trackWidth: 80
                            onUserMoved: pushMix()
                        }
                        CompactMixControl {
                            id: nounSlider
                            label: "Sostantivi"; from: 0; to: 100; value: 25; trackWidth: 80
                            onUserMoved: pushMix()
                        }
                    }
                    Text {
                        text: "Pesi sul pool eleggibile (non inventano forme)."
                        color: Theme.textDim
                        font.pixelSize: 11
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }
                    Item { Layout.fillHeight: true }
                }
            }
        }
        FeasibilityPanel {
            Layout.fillWidth: true
            Layout.preferredHeight: 168
            feas: page.feas
            lastSnap: page.last
            bridgeProgress: bridge ? bridge.progress : 0
            onAlternativeChosen: (alt) => page.applyAlternative(alt)
        }
        Item { Layout.fillHeight: true }
    }

    function hydrate() {
        if (!bridge) return
        try {
            var cur = JSON.parse(bridge.currentMix())
            var m = cur.mix || {}
            if (m.n_pages !== undefined && m.n_pages !== null) pagesSlider.value = m.n_pages
            if (m.density !== undefined && m.density !== null) densSlider.value = m.density
            if (m.verb_bias !== undefined) verbSlider.value = m.verb_bias
            if (m.adv_bias !== undefined) advSlider.value = m.adv_bias
            if (m.adj_bias !== undefined) adjSlider.value = m.adj_bias
            if (m.noun_bias !== undefined) nounSlider.value = m.noun_bias
            if (m.family_balance !== undefined) balSlider.value = m.family_balance
            if (m.kdp_preset) page.kdpPresetId = m.kdp_preset
            feas = cur.feasibility || {}
            if (cur.snapshot_id) {
                last = {
                    snapshot_id: cur.snapshot_id,
                    pages_n: (cur.feasibility && cur.feasibility.n_pages) || m.n_pages,
                    status: "cached"
                }
            }
        } catch (e) {
            pushMix()
        }
        loadPresets()
    }
    Component.onCompleted: Qt.callLater(hydrate)
}
