import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property var bridge
    property var meta: ({})

    ListModel { id: rowModel; dynamicRoles: true }

    function persist() {
        if (!bridge) return
        bridge.saveUiPrefs(JSON.stringify({
            split: {
                only_approved: onlyAppr.checked,
                experimental: expDraft.checked,
                role: roleBox.currentText,
                query: search.text
            }
        }))
    }

    function refresh() {
        rowModel.clear()
        if (!bridge) return
        var role = roleBox.currentText === "Tutti" ? "" : roleBox.currentText
        var raw = JSON.parse(bridge.listTokens(role, search.text))
        var rs = raw.rows || []
        for (var i = 0; i < rs.length; i++) {
            var r = rs[i]
            var lemmas = r.lemmas || []
            rowModel.append({
                "form": r.form || "",
                "role": r.role || "UNKNOWN",
                "lemmas": lemmas.join ? lemmas.join(", ") : "",
                "ambiguous": !!r.ambiguous,
                "unknown_morph": !!r.unknown_morph,
                "alias_status": r.alias_status || "",
                "original": r.original || ""
            })
        }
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
                    text: onlyAppr.text
                    color: Theme.text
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
                    text: expDraft.text
                    color: Theme.textDim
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
                    refresh()
                    persist()
                }
            }
            IconButton {
                iconName: "book-open"
                tip: "Apri Vocabolario"
                onClicked: bridge.goToStation(0, "")
            }
        }
        Text {
            text: "Solo approvati esclude le BOZZA. Contesto + Morph-it (non certificazione). Liste in Vocabolario."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }
        RowLayout {
            ComboBox {
                id: roleBox
                model: ["Tutti", "VERB", "ADV", "ADJ", "NOUN", "FUNC", "UNKNOWN"]
                onActivated: { refresh(); persist() }
                background: Rectangle {
                    radius: Theme.radius
                    color: Theme.input
                    border.color: Theme.border
                }
                contentItem: Text {
                    text: roleBox.displayText
                    color: Theme.text
                    verticalAlignment: Text.AlignVCenter
                    leftPadding: 10
                }
            }
            DarkField {
                id: search
                placeholderText: "Filtra forma…"
                Layout.fillWidth: true
                onTextChanged: { refresh(); persist() }
            }
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            ListView {
                anchors.fill: parent
                anchors.margins: 8
                clip: true
                model: rowModel
                delegate: Rectangle {
                    width: ListView.view.width
                    height: 52
                    color: index % 2 ? Theme.elevated : "transparent"
                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 8
                        Text { text: model.form; color: Theme.text; font.bold: true; Layout.preferredWidth: 120 }
                        Text {
                            text: model.role
                            color: model.role === "UNKNOWN" ? Theme.warn : Theme.accent
                            Layout.preferredWidth: 80
                        }
                        Text {
                            text: model.lemmas
                            color: Theme.textDim
                            elide: Text.ElideRight
                            Layout.fillWidth: true
                        }
                        Text {
                            text: model.ambiguous ? "ambigua" : (model.unknown_morph ? "no morph" : model.alias_status)
                            color: Theme.textDim
                            font.pixelSize: 11
                        }
                    }
                }
                Text {
                    anchors.centerIn: parent
                    visible: rowModel.count === 0
                    text: "Nessun token. Esegui Spezza alias."
                    color: Theme.textDim
                }
            }
        }
        Text {
            text: meta.n_tokens
                  ? (meta.n_tokens + " token · ambigue " + meta.ambiguous + " · modo " + (meta.mode || ""))
                  : (rowModel.count + " token in elenco")
            color: Theme.textDim
            font.pixelSize: 11
        }
    }
    Connections {
        target: bridge
        function onDataChanged() { refresh() }
    }
    Component.onCompleted: {
        if (bridge) {
            try {
                var prefs = (JSON.parse(bridge.getUiPrefs()).ui_prefs || {}).split || {}
                onlyAppr.checked = !!prefs.only_approved
                expDraft.checked = !!prefs.experimental
                if (prefs.query) search.text = prefs.query
            } catch (e) {}
        }
        Qt.callLater(refresh)
    }
}
