import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property var bridge
    property var meta: ({})
    property var phrases: []
    property var forms: []
    property int nPhrases: 0
    property int nForms: 0
    property bool bootLoaded: false
    property var guard: ({})

    function persist() {
        if (!bridge) return
        bridge.saveUiPrefs(JSON.stringify({
            split: {
                only_approved: onlyAppr.checked,
                experimental: expDraft.checked,
                query: search.text
            }
        }))
    }

    function refresh() {
        if (!bridge) { phrases = []; forms = []; return }
        var raw = JSON.parse(bridge.listSplitPanels(search.text))
        phrases = raw.phrases || []
        forms = raw.forms || []
        nPhrases = raw.n_phrases || phrases.length
        nForms = raw.n_forms || forms.length
    }

    function toggleBl(form, isBlack) {
        bridge.setVocabList(form, isBlack ? "clear_black" : "blacklist")
        refresh()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10
        RowLayout {
            Text {
                text: "Scomposizione"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            CheckBox {
                id: onlyAppr
                text: "Solo approvati"
                checked: false
                onCheckedChanged: persist()
                contentItem: Text {
                    text: onlyAppr.text; color: Theme.text
                    leftPadding: onlyAppr.indicator.width + 8
                    verticalAlignment: Text.AlignVCenter
                }
            }
            CheckBox {
                id: expDraft
                text: "Bozze sperimentali"
                checked: false
                enabled: onlyAppr.checked
                onCheckedChanged: persist()
                contentItem: Text {
                    text: expDraft.text; color: Theme.textDim
                    leftPadding: expDraft.indicator.width + 8
                    verticalAlignment: Text.AlignVCenter
                }
            }
            IconButton {
                iconName: "scissors"
                tip: "Spezza alias in token"
                primary: true
                onClicked: {
                    meta = JSON.parse(bridge.rebuildTokensMode(onlyAppr.checked, expDraft.checked))
                    refresh(); persist()
                }
            }
            IconButton {
                iconName: "book-open"
                tip: "Apri Vocabolario"
                onClicked: bridge.goToStation(0, "")
            }
        }
        Text {
            text: "Sinistra = frasi alias spezzate. Destra = parole uniche A–Z (pool libro). "
                  + "Chip LMP = Morph pronto per Mix (UNKNOWN Morph non passa). Icona ban = blacklist."
                  + (meta.lmp_ready_n != null
                     ? (" · Ultimo Spezza: LMP ok " + meta.lmp_ready_n
                        + " / non pronti " + (meta.lmp_not_ready_n || 0))
                     : "")
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 13
            text: guard.seeds
                  ? ("Semi: " + guard.seeds
                     + ". Pezzi liberati: " + guard.parts_released
                     + ". Un seme non si spezza per essere mescolato.")
                  : ""
        }
        DarkField {
            id: search
            placeholderText: "Filtra frase o forma…"
            Layout.fillWidth: true
            onTextChanged: { refresh(); persist() }
        }
        SplitView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            orientation: Qt.Horizontal
            handle: Rectangle { implicitWidth: 4; color: Theme.border }

            Rectangle {
                SplitView.preferredWidth: parent.width * 0.55
                SplitView.minimumWidth: 280
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 8
                    spacing: 6
                    Text {
                        text: "Frasi spezzate (" + page.nPhrases + ")"
                        color: Theme.accent
                        font.pixelSize: 12
                        font.bold: true
                    }
                    ListView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        model: page.phrases
                        delegate: Rectangle {
                            required property var modelData
                            required property int index
                            width: ListView.view.width
                            height: col.implicitHeight + 16
                            color: index % 2 ? Theme.elevated : "transparent"
                            radius: 6
                            Column {
                                id: col
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                anchors.margins: 8
                                spacing: 4
                                Text {
                                    width: parent.width
                                    text: "#" + (modelData.n || "?") + "  " + (modelData.alias || "")
                                    color: Theme.text
                                    wrapMode: Text.WordWrap
                                    font.pixelSize: 13
                                }
                                Text {
                                    width: parent.width
                                    text: modelData.tokens_line || ""
                                    color: Theme.textDim
                                    wrapMode: Text.WordWrap
                                    font.pixelSize: 12
                                    font.family: Theme.serifFont
                                }
                                Text {
                                    width: parent.width
                                    visible: (modelData.review_label || "").length > 0
                                    text: modelData.review_label || ""
                                    color: Theme.warn
                                    wrapMode: Text.WordWrap
                                    font.pixelSize: 12
                                }
                                Text {
                                    objectName: "splitStagingNote"
                                    width: parent.width
                                    visible: (modelData.staging_note || "").length > 0
                                    text: modelData.staging_note || ""
                                    color: Theme.warn
                                    wrapMode: Text.WordWrap
                                    font.pixelSize: 11
                                }
                            }
                        }
                        Text {
                            anchors.centerIn: parent
                            visible: page.phrases.length === 0
                            text: "Nessuna frase. Premi Spezza alias."
                            color: Theme.textDim
                        }
                    }
                }
            }

            Rectangle {
                SplitView.fillWidth: true
                SplitView.minimumWidth: 220
                color: Theme.panel
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 8
                    spacing: 6
                    Text {
                        text: "Parole libro A–Z (" + page.nForms + ")"
                        color: Theme.accent
                        font.pixelSize: 12
                        font.bold: true
                    }
                    ListView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        model: page.forms
                        delegate: Rectangle {
                            required property var modelData
                            required property int index
                            width: ListView.view.width
                            height: 44
                            color: index % 2 ? Theme.elevated : "transparent"
                            radius: 6
                            RowLayout {
                                anchors.fill: parent
                                anchors.margins: 8
                                spacing: 6
                                Text {
                                    text: modelData.form
                                    color: Theme.text
                                    font.pixelSize: 14
                                    Layout.fillWidth: true
                                    elide: Text.ElideRight
                                }
                                StatusChip { label: modelData.role || "?"; tone: "neutral" }
                                StatusChip {
                                    label: modelData.lmp_ready ? "LMP" : "LMP?"
                                    tone: modelData.lmp_ready ? "pass" : "warn"
                                    tip: modelData.lmp_ready
                                         ? ("Morph pronto · osservati "
                                            + (modelData.lmp_observed_n != null
                                               ? ("" + modelData.lmp_observed_n) : "?"))
                                         : "Morph senza UPOS: Mix non lo tratta come PASS"
                                }
                                StatusChip {
                                    visible: !!(modelData.lmp_valence
                                                && modelData.lmp_valence.status
                                                && modelData.lmp_valence.status !== "NOT_APPLICABLE")
                                    label: {
                                        var v = modelData.lmp_valence || {}
                                        if (v.status === "UNKNOWN") return "Val?"
                                        if (v.object_mode === "required") return "Val+O"
                                        if (v.object_mode === "forbidden") return "Val−O"
                                        if (v.object_mode === "optional") return "Val±O"
                                        return "Val"
                                    }
                                    tone: {
                                        var v = modelData.lmp_valence || {}
                                        if (v.status === "UNKNOWN") return "warn"
                                        if (v.object_mode === "required") return "pass"
                                        return "neutral"
                                    }
                                    tip: {
                                        var v = modelData.lmp_valence || {}
                                        return "Valenza T-PAS · "
                                            + (v.status || "?")
                                            + " · oggetto "
                                            + (v.object_mode || "n/d")
                                            + " · pattern "
                                            + (v.pattern_n != null ? v.pattern_n : "?")
                                    }
                                }
                                Text {
                                    text: "×" + (modelData.count || 1)
                                    color: Theme.textDim
                                    font.pixelSize: 11
                                }
                                IconButton {
                                    iconName: "ban"
                                    iconSize: 15
                                    tip: modelData.blacklisted ? "Togli dalla blacklist" : "Metti in blacklist"
                                    danger: !!modelData.blacklisted
                                    primary: !!modelData.blacklisted
                                    implicitWidth: 28; implicitHeight: 28
                                    onClicked: page.toggleBl(modelData.form, !!modelData.blacklisted)
                                }
                            }
                        }
                        Text {
                            anchors.centerIn: parent
                            visible: page.forms.length === 0
                            text: "Nessuna parola nel pool del libro."
                            color: Theme.textDim
                        }
                    }
                }
            }
        }
        Text {
            text: meta.n_tokens
                  ? (meta.n_tokens + " token · ambigue " + meta.ambiguous + " · modo " + (meta.mode || "")
                     + (meta.skipped_blacklist ? (" · BL skip " + meta.skipped_blacklist) : ""))
                  : (page.nForms + " forme · " + page.nPhrases + " frasi")
            color: Theme.textDim
            font.pixelSize: 11
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }
    }
    readonly property int stationIndex: 3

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
    }

    Component.onCompleted: {
        if (bridge) {
            try {
                var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).split || {}
                onlyAppr.checked = !!prefs.only_approved
                expDraft.checked = !!prefs.experimental
                if (prefs.query) search.text = prefs.query
            } catch (e) {}
            guard = JSON.parse(bridge.pipelineOp("oracle_24_split_guard", "{}"))
        }
        Qt.callLater(ensureBootLoaded)
    }
}
