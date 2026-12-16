import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: panel
    property var bridge
    property bool compact: false
    property string sanifySession: ""
    property string reviewSession: ""
    property string statusText: ""
    property var lastPropose: ({})
    property var reviewSummary: ({})
    property string reviewSamples: ""

    function prefill(text) {
        proposeField.text = text || ""
        proposedField.text = ""
        actionLab.text = "GREZZO"
    }

    function op(kind, payload) {
        var raw = bridge.pipelineOp(kind, JSON.stringify(payload || {}))
        var o = JSON.parse(raw)
        panel.statusText = (o.ok ? "OK " : "ERR ") + kind
            + (o.session_id ? (" " + o.session_id) : "")
            + (o.n !== undefined ? (" n=" + o.n) : "")
            + (o.project_phrase_n !== undefined ? (" /lib=" + o.project_phrase_n) : "")
            + (o.n_accepted !== undefined ? (" acc=" + o.n_accepted) : "")
            + (o.n_applied !== undefined ? (" appl=" + o.n_applied) : "")
            + (o.blocked !== undefined ? (" blk=" + o.blocked) : "")
            + (o.reason ? (" " + o.reason) : "")
        return o
    }

    function summaryText(by) {
        if (!by) return ""
        var parts = []
        var keys = ["RECUPERA", "SOSPENDI", "CORREGGI", "VERIFICA_CONTESTO", "MANTIENI", "ASTIENITI"]
        for (var i = 0; i < keys.length; i++) {
            var k = keys[i]
            if (by[k]) parts.push(k + "=" + by[k])
        }
        return parts.join(" · ")
    }

    function runAnalizza() {
        var o = panel.op("f7_sanify_propose", { text: proposeField.text, id: "gui1" })
        panel.lastPropose = o
        proposedField.text = o.proposed_text || o.auto_safe_text || ""
        actionLab.text = (o.action || "?") + " · " + (o.confidence || "")
    }

    function runMisura() {
        var o = panel.op("f7_review_measure", { limit: 0, label: "gui" })
        panel.reviewSession = o.session_id || ""
        panel.reviewSummary = o.by_proposal || {}
        var sm = o.samples || {}
        var bits = []
        if (sm.SOSPENDI) bits.push("SOSPENDI: " + sm.SOSPENDI)
        if (sm.RECUPERA) bits.push("RECUPERA: " + sm.RECUPERA)
        if (sm.CORREGGI) bits.push("CORREGGI: " + sm.CORREGGI)
        if (sm.VERIFICA_CONTESTO) bits.push("VERIFICA: " + sm.VERIFICA_CONTESTO)
        panel.reviewSamples = bits.join(" | ")
    }

    function runImportP000() {
        var o = panel.op("f7_pilastro_import", { into_project: false })
        if (o.path)
            panel.op("f7_pilastro_report", { path: o.path })
    }

    function applyUiPoll(o) {
        if (!o || o.idle || !o.ok) return
        var c = o.cmd || ""
        if (c === "analizza") {
            if (o.raw) proposeField.text = o.raw
            proposedField.text = o.proposed_text || o.auto_safe_text || ""
            actionLab.text = (o.action || "?") + " · " + (o.confidence || "")
            panel.statusText = "OK analizza | " + (o.action || "")
            panel.lastPropose = o
        } else if (c === "misura") {
            panel.reviewSession = o.session_id || ""
            panel.reviewSummary = o.by_proposal || {}
            var sm = o.samples || {}
            var bits = []
            if (sm.SOSPENDI) bits.push("SOSPENDI: " + sm.SOSPENDI)
            if (sm.RECUPERA) bits.push("RECUPERA: " + sm.RECUPERA)
            if (sm.CORREGGI) bits.push("CORREGGI: " + sm.CORREGGI)
            if (sm.VERIFICA_CONTESTO) bits.push("VERIFICA: " + sm.VERIFICA_CONTESTO)
            panel.reviewSamples = bits.join(" | ")
            panel.statusText = "OK misura n=" + (o.n || 0)
                + (o.project_phrase_n ? (" /lib=" + o.project_phrase_n) : "")
                + " | " + panel.summaryText(panel.reviewSummary)
        } else if (c === "import_p000") {
            panel.statusText = "OK import_p000 acc=" + (o.n_accepted || 0)
            if (o.path) proposedField.text = String(o.path)
        } else if (c === "session_apply") {
            panel.sanifySession = o.session_id || panel.sanifySession
            panel.statusText = "OK session_apply"
        } else if (c === "session_revert") {
            panel.statusText = "OK session_revert"
        } else if (c === "fill_raw") {
            proposeField.text = o.raw || ""
            proposedField.text = ""
            actionLab.text = "GREZZO"
        } else if (c === "preview_proposal" || c === "show_panel") {
            proposeField.text = o.text || o.raw || ""
            proposedField.text = o.proposed || o.text || ""
            actionLab.text = o.proposal || o.action || "INFO"
            panel.statusText = o.status || panel.statusText
        }
    }

    // Solo a scheda visibile: altrimenti poll 400ms congela/rallenta tutta la Libreria.
    Timer {
        interval: 400
        running: panel.visible && !!panel.bridge
        repeat: true
        onTriggered: {
            if (!panel.bridge || !panel.visible) return
            try {
                panel.applyUiPoll(JSON.parse(panel.bridge.pipelineOp("f7_ui_poll", "{}")))
            } catch (e) {}
        }
    }

    Flickable {
        anchors.fill: parent
        clip: true
        contentWidth: width
        contentHeight: col.implicitHeight
        boundsBehavior: Flickable.StopAtBounds

        ColumnLayout {
            id: col
            width: parent.width
            spacing: 12

            Text {
                Layout.fillWidth: true
                visible: !panel.compact
                text: "Pulizia — ripara OCR, revisiona, pilastri (staging)"
                color: Theme.text
                font.pixelSize: 15
                font.bold: true
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                color: Theme.textDim
                font.pixelSize: 12
                text: panel.compact
                      ? "Strumenti OCR / revisione / pilastri (staging). Non tocca CURRENT."
                      : "Tre blocchi separati. Staging: non tocca B000/CURRENT. Misura = intera Libreria."
            }

            // --- 1 Sanifica ---
            Rectangle {
                Layout.fillWidth: true
                implicitHeight: sanCol.implicitHeight + 24
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    id: sanCol
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 12
                    spacing: 8
                    Text {
                        text: "1 · Prova su una frase"
                        color: Theme.accent
                        font.pixelSize: 13
                        font.bold: true
                    }
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        color: Theme.textDim
                        font.pixelSize: 11
                        text: "Incolla un testo grezzo, analizza, poi approva in staging se vuoi."
                    }
                    DarkField {
                        id: proposeField
                        Layout.fillWidth: true
                        placeholderText: "Originale (es. pe7sona / do nne / 2026)"
                    }
                    RowLayout {
                        Text {
                            id: actionLab
                            color: Theme.accent
                            font.pixelSize: 11
                            text: "—"
                        }
                        Item { Layout.fillWidth: true }
                    }
                    DarkField {
                        id: proposedField
                        Layout.fillWidth: true
                        placeholderText: "Proposta"
                        readOnly: true
                    }
                    RowLayout {
                        spacing: 8
                        PrimaryButton {
                            text: "Analizza"
                            font.pixelSize: 11
                            padding: 8
                            onClicked: panel.runAnalizza()
                        }
                        GhostButton {
                            text: "Crea sessione"
                            font.pixelSize: 11
                            padding: 8
                            onClicked: {
                                var o = panel.op("f7_sanify_session_create", {
                                    label: "gui",
                                    rows: [{ id: "gui1", text: proposeField.text }]
                                })
                                panel.sanifySession = o.session_id || ""
                            }
                        }
                        PrimaryButton {
                            text: "Approva+Applica staging"
                            enabled: panel.sanifySession.length > 0
                            font.pixelSize: 11
                            padding: 8
                            onClicked: {
                                panel.op("f7_sanify_session_approve", {
                                    session_id: panel.sanifySession,
                                    decisions: [{ unit_id: "gui1", decision: "APPROVE", text: proposedField.text }]
                                })
                                panel.op("f7_sanify_session_apply", { session_id: panel.sanifySession })
                            }
                        }
                        GhostButton {
                            text: "Annulla"
                            enabled: panel.sanifySession.length > 0
                            font.pixelSize: 11
                            padding: 8
                            onClicked: panel.op("f7_sanify_session_revert", { session_id: panel.sanifySession })
                        }
                        Item { Layout.fillWidth: true }
                    }
                }
            }

            // --- 2 Revisione ---
            Rectangle {
                Layout.fillWidth: true
                implicitHeight: revCol.implicitHeight + 24
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    id: revCol
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 12
                    spacing: 8
                    Text {
                        text: "2 · Revisione sull'intera Libreria"
                        color: Theme.accent
                        font.pixelSize: 13
                        font.bold: true
                    }
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        color: Theme.textDim
                        font.pixelSize: 11
                        text: "Misura diagnostica (non sceglie il libro). Poi Approva / Applica se vuoi applicare decisioni."
                    }
                    RowLayout {
                        spacing: 8
                        PrimaryButton {
                            text: "Misura tutta"
                            font.pixelSize: 11
                            padding: 8
                            onClicked: panel.runMisura()
                        }
                        GhostButton {
                            text: "Approva proposte"
                            enabled: panel.reviewSession.length > 0
                            font.pixelSize: 11
                            padding: 8
                            onClicked: {
                                var load = panel.op("f7_review_load", { session_id: panel.reviewSession })
                                var rows = load.rows || []
                                var decisions = []
                                for (var i = 0; i < rows.length; i++) {
                                    var r = rows[i]
                                    var prop = r.proposal || ""
                                    if (prop === "MANTIENI" || prop === "ASTIENITI") continue
                                    if (r.locked) continue
                                    if ((r.rights === "RIGHTS_UNKNOWN" || r.rights === "RIGHTS_BLOCK")
                                        && (prop === "RECUPERA" || prop === "CORREGGI"))
                                        continue
                                    decisions.push({
                                        phrase_id: r.phrase_id,
                                        decision: "APPROVE",
                                        proposal: prop
                                    })
                                }
                                panel.op("f7_review_approve", {
                                    session_id: panel.reviewSession,
                                    decisions: decisions
                                })
                            }
                        }
                        PrimaryButton {
                            text: "Applica"
                            enabled: panel.reviewSession.length > 0
                            font.pixelSize: 11
                            padding: 8
                            onClicked: panel.op("f7_review_apply", { session_id: panel.reviewSession })
                        }
                        Item { Layout.fillWidth: true }
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: panel.reviewSamples.length > 0
                        wrapMode: Text.Wrap
                        color: Theme.warn
                        font.pixelSize: 11
                        text: "Esempi diagnosi (non scelte libro): " + panel.reviewSamples
                    }
                }
            }

            // --- 3 Pilastri ---
            Rectangle {
                Layout.fillWidth: true
                implicitHeight: pilCol.implicitHeight + 24
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    id: pilCol
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 12
                    spacing: 8
                    Text {
                        text: "3 · Pilastri (staging)"
                        color: Theme.accent
                        font.pixelSize: 13
                        font.bold: true
                    }
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        color: Theme.textDim
                        font.pixelSize: 11
                        text: "Import P000 solo in area staging. Non promuove CURRENT."
                    }
                    RowLayout {
                        GhostButton {
                            text: "Import P000 staging"
                            font.pixelSize: 11
                            padding: 8
                            onClicked: panel.runImportP000()
                        }
                        Item { Layout.fillWidth: true }
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                wrapMode: Text.Wrap
                color: Theme.textDim
                font.pixelSize: 11
                text: panel.statusText || "Pronto."
            }
        }
    }
}
