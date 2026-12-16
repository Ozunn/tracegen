import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: panel
    property var bridge
    property string sanifySession: ""
    property string reviewSession: ""
    property string statusText: ""
    property var lastPropose: ({})
    property var reviewSummary: ({})
    property string reviewSamples: ""

    Layout.fillWidth: true
    Layout.preferredHeight: 248
    color: Theme.surface
    radius: Theme.radius
    border.color: Theme.border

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
        var prop = o.proposed_text || o.auto_safe_text || ""
        proposedField.text = prop
        var hints = (o.pertinence_hints || []).join(",")
        actionLab.text = (o.action || "?") + " · " + (o.confidence || "")
            + (hints ? (" · pert:" + hints) : "")
        panel.statusText = panel.statusText
            + " | " + (o.action || "")
            + " → " + prop.slice(0, 80)
    }

    function runMisura() {
        // limit 0 = intera Libreria (non campione 40)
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
        panel.statusText = panel.statusText + " | " + panel.summaryText(panel.reviewSummary)
            + (panel.reviewSamples ? (" || " + panel.reviewSamples) : "")
    }

    function runImportP000() {
        var o = panel.op("f7_pilastro_import", { into_project: false })
        if (o.path)
            panel.op("f7_pilastro_report", { path: o.path })
    }

    focus: true
    Keys.onPressed: function (event) {
        if (event.key === Qt.Key_F6) { runAnalizza(); event.accepted = true }
        if (event.key === Qt.Key_F7) { runMisura(); event.accepted = true }
        if (event.key === Qt.Key_F8) { runImportP000(); event.accepted = true }
    }

    function applyUiPoll(o) {
        if (!o || o.idle || !o.ok)
            return
        var c = o.cmd || ""
        if (c === "analizza") {
            var prop = o.proposed_text || o.auto_safe_text || ""
            if (o.raw)
                proposeField.text = o.raw
            proposedField.text = prop
            actionLab.text = (o.action || "?") + " · " + (o.confidence || "")
            panel.statusText = "OK analizza | " + (o.action || "") + " → " + prop.slice(0, 80)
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
                + (panel.reviewSamples ? (" || " + panel.reviewSamples) : "")
        } else if (c === "import_p000") {
            var rep = o.report || {}
            var repBits = []
            if (rep.n_total !== undefined) repBits.push("tot=" + rep.n_total)
            if (rep.n_ok !== undefined) repBits.push("ok=" + rep.n_ok)
            if (rep.n_warn !== undefined) repBits.push("warn=" + rep.n_warn)
            panel.statusText = "OK import_p000 acc=" + (o.n_accepted || 0)
                + (o.path ? (" " + o.path) : "")
                + (repBits.length ? (" | report " + repBits.join(" ")) : "")
            if (o.path)
                proposedField.text = String(o.path)
        } else if (c === "session_apply") {
            panel.sanifySession = o.session_id || panel.sanifySession
            panel.statusText = "OK session_apply " + (o.session_id || "")
        } else if (c === "session_revert") {
            panel.statusText = "OK session_revert"
        } else if (c === "goto_station") {
            if (panel.bridge && o.station !== undefined)
                panel.bridge.goToStation(o.station, o.phrase_id || "")
            panel.statusText = "OK goto_station " + o.station
        } else if (c === "preview_proposal") {
            proposeField.text = o.text || ""
            proposedField.text = o.text || ""
            actionLab.text = (o.proposal || "?") + (o.reason ? (" · " + o.reason) : "")
            panel.statusText = "Proposta " + (o.proposal || "") + ": " + (o.text || "").slice(0, 120)
        } else if (c === "fill_raw") {
            proposeField.text = o.raw || ""
            proposedField.text = ""
            actionLab.text = "GREZZO"
            panel.statusText = "Campo originale riempito (incolla utente)"
        } else if (c === "show_panel") {
            proposeField.text = o.raw || ""
            proposedField.text = o.proposed || ""
            actionLab.text = o.action || "INFO"
            panel.statusText = o.status || ("OK show_panel " + (o.action || ""))
        } else if (c === "grant_lock") {
            panel.statusText = "OK grant_lock " + (o.phrase_id || "")
        }
    }

    Timer {
        interval: 400
        running: true
        repeat: true
        onTriggered: {
            if (!panel.bridge)
                return
            try {
                var raw = panel.bridge.pipelineOp("f7_ui_poll", "{}")
                panel.applyUiPoll(JSON.parse(raw))
            } catch (e) {}
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 8
        spacing: 6
        Text {
            text: "Fase 7 — Sanificazione / Revisione / Pilastri (staging)"
            color: Theme.text
            font.pixelSize: 12
            font.bold: true
        }
        Flow {
            Layout.fillWidth: true
            spacing: 6
            PrimaryButton {
                text: "Analizza testo"
                font.pixelSize: 11
                padding: 8
                onClicked: panel.runAnalizza()
            }
            GhostButton {
                text: "Sessione sanify"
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
                text: "Annulla sanify"
                enabled: panel.sanifySession.length > 0
                font.pixelSize: 11
                padding: 8
                onClicked: panel.op("f7_sanify_session_revert", { session_id: panel.sanifySession })
            }
            PrimaryButton {
                text: "Misura revisione (tutta)"
                font.pixelSize: 11
                padding: 8
                onClicked: panel.runMisura()
            }
            GhostButton {
                text: "Approva revisione"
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
                        if (prop === "MANTIENI" || prop === "ASTIENITI")
                            continue
                        if (r.locked)
                            continue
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
                text: "Applica revisione"
                enabled: panel.reviewSession.length > 0
                font.pixelSize: 11
                padding: 8
                onClicked: panel.op("f7_review_apply", { session_id: panel.reviewSession })
            }
            GhostButton {
                text: "Import P000 staging"
                font.pixelSize: 11
                padding: 8
                onClicked: panel.runImportP000()
            }
        }
        RowLayout {
            DarkField {
                id: proposeField
                Layout.fillWidth: true
                placeholderText: "Originale (es. pe7sona / do nne / 2026)"
                text: "Una pe7sona nel 2026 ascolta le do nne sapienti."
            }
            Text {
                id: actionLab
                color: Theme.accent
                font.pixelSize: 11
                text: "—"
            }
        }
        DarkField {
            id: proposedField
            Layout.fillWidth: true
            placeholderText: "Proposta"
            readOnly: true
        }
        Text {
            Layout.fillWidth: true
            color: Theme.textDim
            font.pixelSize: 10
            wrapMode: Text.Wrap
            maximumLineCount: 2
            text: panel.statusText || "Pronto. Staging: non tocca B000/CURRENT. Misura = intera Libreria. Theme scuro."
        }
        Text {
            Layout.fillWidth: true
            visible: panel.reviewSamples.length > 0
            color: Theme.accent
            font.pixelSize: 11
            wrapMode: Text.Wrap
            maximumLineCount: 3
            text: panel.reviewSamples
        }
    }
}
