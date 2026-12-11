import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property var bridge
    property var report: ({})
    property string filterFamily: "ALL"
    property string filterStatus: "ALL"

    function loadCached() {
        if (!bridge) return
        try { report = JSON.parse(bridge.lastQualityReport()) } catch (e) { report = ({}) }
    }

    function families() {
        var out = ["ALL"]
        var lv = report.levels || []
        for (var i = 0; i < lv.length; i++) {
            var f = lv[i].family_id || ""
            if (f && out.indexOf(f) < 0) out.push(f)
        }
        return out
    }

    function sampleRows() {
        var rows = []
        var lv = report.levels || []
        for (var i = 0; i < lv.length; i++) {
            var fam = lv[i]
            if (filterFamily !== "ALL" && fam.family_id !== filterFamily) continue
            var samples = fam.samples || []
            for (var j = 0; j < samples.length; j++) {
                var s = samples[j]
                var st = s.overall || "?"
                if (filterStatus === "PASS" && st.indexOf("PASS") < 0) continue
                if (filterStatus === "FAIL" && st.indexOf("FAIL") < 0) continue
                rows.push({
                    family_id: fam.family_id,
                    surface: s.surface || "",
                    overall: st,
                    valence: (s.valence || "")
                })
            }
            if (samples.length === 0) {
                rows.push({
                    family_id: fam.family_id,
                    surface: "(nessun campione)",
                    overall: fam.coverage || "?",
                    valence: "pass=" + fam.pass_machine + " fail=" + fam.fail
                })
            }
        }
        return rows
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 12
        RowLayout {
            Text {
                text: "Qualita'"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            IconButton {
                iconName: "search"
                tip: bridge.busy ? "Verifica in corso" : "Esegui verifiche di qualita'"
                primary: true
                enabled: !bridge.busy
                onClicked: JSON.parse(bridge.runQuality())
            }
            IconButton {
                iconName: "square"
                tip: "Annulla verifica"
                enabled: bridge.busy
                danger: true
                onClicked: bridge.cancelJob()
            }
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 64
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            RowLayout {
                anchors.fill: parent
                anchors.margins: 12
                spacing: 18
                Text {
                    text: report.ok
                          ? ("Macchina: " + (report.book_machine_valid ? "VALIDA" : "NON VALIDA"))
                          : (report.reason || "Esegui verifica dopo Mix")
                    color: report.book_machine_valid ? Theme.accent : Theme.warn
                    font.pixelSize: 14
                }
                Text {
                    text: "cover " + (report.coverage || "?")
                          + " · pass " + (report.pass_machine || 0)
                          + " · fail " + (report.fail || 0)
                          + " · integral " + (report.book_machine_integral ? "si" : "no")
                    color: Theme.textDim
                    font.pixelSize: 12
                }
                Item { Layout.fillWidth: true }
                Text {
                    text: "CERTIFIED_BOOK=false"
                    color: Theme.warn
                    font.pixelSize: 11
                }
            }
        }
        RowLayout {
            Text { text: "Famiglia"; color: Theme.textDim }
            ComboBox {
                id: famBox
                model: page.families()
                onActivated: page.filterFamily = currentText
                Layout.preferredWidth: 260
            }
            Text { text: "Esito"; color: Theme.textDim }
            ComboBox {
                model: ["ALL", "PASS", "FAIL"]
                onActivated: page.filterStatus = currentText
                Layout.preferredWidth: 120
            }
            Item { Layout.fillWidth: true }
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: Theme.surface
            radius: Theme.radius
            border.color: Theme.border
            ListView {
                id: table
                anchors.fill: parent
                anchors.margins: 8
                clip: true
                model: page.sampleRows()
                header: Rectangle {
                    width: table.width
                    height: 28
                    color: Theme.elevated
                    Row {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 12
                        Text { text: "Famiglia"; color: Theme.textDim; width: 220; font.pixelSize: 11 }
                        Text { text: "Superficie"; color: Theme.textDim; width: 280; font.pixelSize: 11 }
                        Text { text: "Esito"; color: Theme.textDim; width: 100; font.pixelSize: 11 }
                        Text { text: "Dettaglio"; color: Theme.textDim; font.pixelSize: 11 }
                    }
                }
                delegate: Rectangle {
                    required property var modelData
                    width: table.width
                    height: 36
                    color: index % 2 ? Theme.elevated : "transparent"
                    Row {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 12
                        Text {
                            text: modelData.family_id || ""
                            color: Theme.accent
                            width: 220
                            elide: Text.ElideRight
                            font.pixelSize: 12
                        }
                        Text {
                            text: modelData.surface || ""
                            color: Theme.text
                            width: 280
                            elide: Text.ElideRight
                            font.pixelSize: 12
                        }
                        Text {
                            text: modelData.overall || ""
                            color: (modelData.overall || "").indexOf("FAIL") >= 0 ? Theme.fail : Theme.text
                            width: 100
                            font.pixelSize: 12
                        }
                        Text {
                            text: "" + modelData.valence
                            color: Theme.textDim
                            font.pixelSize: 12
                            elide: Text.ElideRight
                            width: Math.max(80, table.width - 640)
                        }
                    }
                }
            }
        }
    }
    Connections {
        target: bridge
        function onJobFinished(kind) {
            if (kind === "quality" || kind === "error") {
                try { report = JSON.parse(bridge.lastJson) } catch (e) {}
            }
            if (kind === "mix") loadCached()
        }
    }
    Component.onCompleted: Qt.callLater(loadCached)
}
