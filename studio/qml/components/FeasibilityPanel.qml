import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: panel
    property var feas: ({})
    property var lastSnap: ({})
    property real bridgeProgress: 0

    signal alternativeChosen(var alt)

    color: Theme.surface
    radius: Theme.radius
    border.width: 1
    border.color: feas.possible === false ? Theme.fail : Theme.border

    function roleLine(pools) {
        if (!pools) return "—"
        var keys = ["VERB", "ADV", "ADJ", "NOUN"]
        var bits = []
        for (var i = 0; i < keys.length; i++) {
            var k = keys[i]
            bits.push(k.slice(0, 1) + "=" + (pools[k] !== undefined ? pools[k] : "?"))
        }
        return bits.join(" · ")
    }

    function altText(alt) {
        if (!alt) return ""
        if (alt.action) return String(alt.action).replace(/_/g, " ")
        var p = []
        if (alt.density !== undefined) p.push("dens. " + alt.density)
        if (alt.n_pages !== undefined) p.push("pag. " + alt.n_pages)
        if (alt.family_balance !== undefined) p.push("bil. " + alt.family_balance)
        return p.length ? p.join(", ") : JSON.stringify(alt)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 8

        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            StatusChip {
                label: feas.possible === false ? "Bloccato"
                      : (feas.possible ? "Realizzabile" : "Da valutare")
                tone: feas.possible === false ? "fail" : (feas.possible ? "pass" : "neutral")
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                color: Theme.text
                font.pixelSize: 13
                text: feas.message || feas.reason || feas.note || "Muovi un cursore per aggiornare la fattibilita'."
            }
        }

        GridLayout {
            Layout.fillWidth: true
            columns: 3
            columnSpacing: 12
            rowSpacing: 4
            Text { text: ""; Layout.preferredWidth: 100 }
            Text { text: "Richiesto"; color: Theme.textDim; font.pixelSize: 11 }
            Text { text: "Ottenibile / pool"; color: Theme.textDim; font.pixelSize: 11 }

            Text { text: "Pagine"; color: Theme.textDim; font.pixelSize: 12 }
            Text {
                text: feas.n_pages !== undefined ? String(feas.n_pages) : "—"
                color: Theme.text
            }
            Text {
                text: {
                    if (!feas.plan) return "—"
                    var pl = feas.plan
                    return "A:" + (pl.sets_a || 0) + " B:" + (pl.sets_b || 0)
                }
                color: Theme.text
                font.pixelSize: 12
            }

            Text { text: "Densita'"; color: Theme.textDim; font.pixelSize: 12 }
            Text {
                text: feas.density_requested !== undefined ? String(feas.density_requested)
                      : (feas.density !== undefined ? String(feas.density) : "—")
                color: Theme.text
            }
            Text {
                text: feas.density !== undefined ? ("max " + feas.density) : "—"
                color: Theme.text
                font.pixelSize: 12
            }

            Text { text: "Pool forme"; color: Theme.textDim; font.pixelSize: 12 }
            Text {
                Layout.columnSpan: 2
                text: roleLine(feas.pools)
                color: Theme.text
                font.pixelSize: 12
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }

            Text { text: "Valenza T-PAS"; color: Theme.textDim; font.pixelSize: 12 }
            Text {
                Layout.columnSpan: 2
                text: {
                    var g = feas.valence_gate || {}
                    if (!g || g.verbs_n === undefined) return "—"
                    var bit = g.ok === false ? "BLOCCATO" : "ok"
                    return bit
                        + " · validati " + (g.tpas_validated_n != null ? g.tpas_validated_n : "?")
                        + " · obj+ " + (g.object_required_n != null ? g.object_required_n : "?")
                        + " · obj± " + (g.object_optional_n != null ? g.object_optional_n : "?")
                        + " · obj− " + (g.object_forbidden_n != null ? g.object_forbidden_n : "?")
                        + " · UNKNOWN " + (g.tpas_unknown_n != null ? g.tpas_unknown_n : "?")
                }
                color: (feas.valence_gate && feas.valence_gate.ok === false)
                       ? Theme.fail : Theme.text
                font.pixelSize: 12
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }

            Text { text: "Percorso LMP"; color: Theme.textDim; font.pixelSize: 12 }
            Text {
                Layout.columnSpan: 2
                text: {
                    var g = feas.path_gate || {}
                    if (!g || g.checked === undefined) return "—"
                    var bit = g.ok === false ? "BLOCCATO" : "ok"
                    return bit
                        + " · campioni " + g.checked
                        + " · pass " + (g.pass_n != null ? g.pass_n : "?")
                        + " · fail " + (g.fail_n != null ? g.fail_n : "?")
                        + " · verbi obj+ " + (g.hard_verbs_n != null ? g.hard_verbs_n : "?")
                }
                color: (feas.path_gate && feas.path_gate.ok === false)
                       ? Theme.fail : Theme.text
                font.pixelSize: 12
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }
        }

        Column {
            Layout.fillWidth: true
            spacing: 4
            visible: (feas.bottlenecks || []).length > 0
            Text {
                text: "Colli di bottiglia"
                color: Theme.warn
                font.pixelSize: 11
            }
            Repeater {
                model: feas.bottlenecks || []
                delegate: Text {
                    width: panel.width - 28
                    wrapMode: Text.WordWrap
                    color: Theme.textDim
                    font.pixelSize: 11
                    text: {
                        var b = modelData
                        return (b.family || "?") + " · " + (b.symbol || "")
                               + " · forme " + (b.N !== undefined ? b.N : "?")
                               + " / servono ~" + (b.need_forms_min_est || b.d || "?")
                               + (b.message ? (" — " + b.message) : "")
                    }
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            visible: (feas.alternatives || []).length > 0
            Text {
                text: "Alternative:"
                color: Theme.warn
                font.pixelSize: 11
            }
            Flow {
                Layout.fillWidth: true
                spacing: 6
                Repeater {
                    model: feas.alternatives || []
                    delegate: MouseArea {
                        width: altLbl.implicitWidth + 16
                        height: 26
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: panel.alternativeChosen(modelData)
                        Rectangle {
                            anchors.fill: parent
                            radius: 6
                            color: parent.containsMouse ? Theme.accentSoft : Theme.panel
                            border.color: Theme.warn
                            Text {
                                id: altLbl
                                anchors.centerIn: parent
                                text: panel.altText(modelData)
                                color: Theme.text
                                font.pixelSize: 11
                            }
                        }
                    }
                }
            }
        }

        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 12
            text: lastSnap.snapshot_id
                  ? ("Snapshot " + lastSnap.snapshot_id + " · pagine " + lastSnap.pages_n
                     + " · " + (lastSnap.status || ""))
                  : (lastSnap.async ? ("Generazione… " + Math.round(panel.bridgeProgress) + "%")
                                    : "Nessuno snapshot attivo")
        }
    }
}