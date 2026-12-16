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
    property string kdpPresetId: "kdp_a5"
    property string kdpHint: ""
    property int engineDensity: 4
    property bool bootLoaded: false

    function mixPayload() {
        page.engineDensity = densSlider.value
        return JSON.stringify({
            n_pages: pagesSlider.value,
            density: densSlider.value,
            words_per_page: wordsSlider.value,
            max_occ: maxOccSlider.value,
            verb_bias: verbSlider.value,
            adv_bias: advSlider.value,
            adj_bias: adjSlider.value,
            noun_bias: nounSlider.value,
            family_balance: balSlider.value,
            kdp_preset: page.kdpPresetId
        })
    }

    function pushMixPreview() {
        // tipografico e motore sono campi separati (contratto 036)
        last = JSON.parse(bridge.pipelineOp("preview_mix", mixPayload()))
        feas = last.feasibility || {}
        refreshKdpHint()
        commitTimer.restart()
    }

    function pushMixCommit() {
        commitTimer.stop()
        last = JSON.parse(bridge.pipelineOp("commit_mix", mixPayload()))
        feas = last.feasibility || {}
        refreshKdpHint()
    }

    function pushMix() { pushMixCommit() }

    Timer {
        id: commitTimer
        interval: 120
        repeat: false
        onTriggered: pushMixCommit()
    }

    function refreshKdpHint() {
        if (!bridge) return
        try {
            var b = JSON.parse(bridge.kdpBudget(page.kdpPresetId, Math.round(pagesSlider.value)))
            if (b.ok) {
                var m = b.margins_in || {}
                kdpHint = (b.label || page.kdpPresetId)
                    + " · fuori " + (m.outside || "?") + "\" · gutter "
                    + (m.gutter || "?") + "\" · capacita' tipografica ~"
                    + (b.words_per_page_est || "?") + " parole/pag"
                    + " · obiettivo " + Math.round(wordsSlider.value)
                    + " · motore forme/simbolo " + page.engineDensity + "/8"
                    + " · max_occ " + Math.round(maxOccSlider.value)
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
        if (alt.words_per_page !== undefined) wordsSlider.value = alt.words_per_page
        if (alt.max_occ !== undefined) maxOccSlider.value = alt.max_occ
        pushMix()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10
        MixThoughtShuffle {
            bridge: page.bridge
            Layout.fillWidth: true
        }
        MixOracleCensus {
            bridge: page.bridge
            Layout.fillWidth: true
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 13
            text: "Il motore precedente non è in questa pagina. Non stampa il libro."
        }
        RowLayout {
            visible: false
            Layout.maximumHeight: 0
            Text {
                text: "Motore precedente"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            IconButton {
                iconName: "play"
                tip: "Non genera il libro. Nessuna porta è pronta."
                enabled: false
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
            visible: false
            Layout.maximumHeight: 0
            text: "Durante lo scorrimento l'anteprima e' istantanea; il salvataggio avviene al rilascio. I pesi lessicali sono indipendenti."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }

        Rectangle {
            visible: false
            Layout.maximumHeight: 0
            Layout.fillWidth: true
            Layout.preferredHeight: 64
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            RowLayout {
                anchors.fill: parent
                anchors.margins: 10
                spacing: 10
                Text { text: "Formato KDP"; color: Theme.accent; font.pixelSize: 13; font.bold: true }
                ComboBox {
                    id: kdpBox
                    Layout.preferredWidth: 260
                    model: []
                    onActivated: {
                        if (currentIndex < 0 || currentIndex >= page.kdpPresets.length) return
                        page.kdpPresetId = page.kdpPresets[currentIndex].id
                        bridge.setKdpPreset(page.kdpPresetId)
                        refreshKdpHint(); pushMix()
                    }
                    background: Rectangle { radius: Theme.radius; color: Theme.input; border.color: Theme.border }
                    contentItem: Text {
                        text: kdpBox.displayText; color: Theme.text
                        verticalAlignment: Text.AlignVCenter; leftPadding: 10; elide: Text.ElideRight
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
            visible: false
            Layout.maximumHeight: 0
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 12
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.preferredWidth: 1
                Layout.minimumWidth: 320
                clip: true
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 10
                    Text { text: "Scala libro"; color: Theme.accent; font.pixelSize: 13; font.bold: true }
                    CompactMixControl {
                        id: pagesSlider
                        label: "Pagine"; from: 4; to: 200; value: 100; stepSize: 4
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    CompactMixControl {
                        id: wordsSlider
                        label: "Parole/pag"; from: 20; to: 120; value: 60; stepSize: 5
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    CompactMixControl {
                        id: densSlider
                        label: "Forme/simbolo"; from: 1; to: 300; value: 4; stepSize: 1
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    CompactMixControl {
                        id: maxOccSlider
                        label: "Max occ."; from: 1; to: 5; value: 1; stepSize: 1
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    CompactMixControl {
                        id: balSlider
                        label: "Bilancio A/B"; from: 0; to: 100; value: 50; stepSize: 5
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        color: Theme.textDim
                        font.pixelSize: 11
                        text: "Parole/pag = tipografico. Forme/simbolo = densita' prodotto (target ~300; warn soft >120). "
                              + "Max occ. = ripetizioni globali. A/B 50 → pagine multiplo di 8 (es. 104 non 100)."
                    }
                    Item { Layout.fillHeight: true }
                }
            }
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.preferredWidth: 1
                Layout.minimumWidth: 320
                clip: true
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 8
                    Text { text: "Preferenze lessicali"; color: Theme.accent; font.pixelSize: 13; font.bold: true }
                    CompactMixControl {
                        id: verbSlider
                        label: "Verbi"; from: 0; to: 100; value: 25
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    CompactMixControl {
                        id: advSlider
                        label: "Avverbi"; from: 0; to: 100; value: 25
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    CompactMixControl {
                        id: adjSlider
                        label: "Aggettivi"; from: 0; to: 100; value: 25
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    CompactMixControl {
                        id: nounSlider
                        label: "Sostantivi"; from: 0; to: 100; value: 25
                        Layout.fillWidth: true
                        onUserMoved: pushMixPreview()
                        onUserCommitted: pushMixCommit()
                    }
                    Text {
                        text: "Pesi indipendenti sul pool eleggibile (non inventano forme; non si azzerano a vicenda)."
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
            visible: false
            Layout.maximumHeight: 0
            Layout.fillWidth: true
            Layout.preferredHeight: 160
            feas: page.feas
            lastSnap: page.last
            bridgeProgress: bridge ? bridge.progress : 0
            onAlternativeChosen: (alt) => page.applyAlternative(alt)
        }
    }

    function hydrate() {
        if (!bridge) return
        try {
            var cur = JSON.parse(bridge.currentMix())
            var m = cur.mix || {}
            if (m.n_pages !== undefined && m.n_pages !== null) pagesSlider.value = m.n_pages
            if (m.density !== undefined && m.density !== null) {
                densSlider.value = m.density
                page.engineDensity = m.density
            }
            if (m.words_per_page !== undefined && m.words_per_page !== null)
                wordsSlider.value = m.words_per_page
            else
                wordsSlider.value = 60
            if (m.max_occ !== undefined && m.max_occ !== null)
                maxOccSlider.value = m.max_occ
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
        page.engineDensity = densSlider.value
        refreshKdpHint()
    }
    readonly property int stationIndex: 4

    function isStationCurrent() {
        return !!(bridge && bridge.station === page.stationIndex)
    }

    function ensureBootLoaded() {
        if (page.bootLoaded || !isStationCurrent())
            return
        page.bootLoaded = true
        hydrate()
    }

    Connections {
        target: bridge
        function onStationChanged() {
            if (isStationCurrent())
                Qt.callLater(ensureBootLoaded)
        }
    }

    Component.onCompleted: Qt.callLater(ensureBootLoaded)
}
