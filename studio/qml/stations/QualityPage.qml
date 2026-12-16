import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"
import "qualityFormat.js" as QF

Item {
    id: page
    property var bridge
    property var report: ({})
    property var guardian: ({})
    property string filterFamily: "ALL"
    property string filterStatus: "ALL"
    property int viewIndex: 0
    property bool bootLoaded: false
    property var worst: ({})

    function loadCached() {
        if (!bridge) return
        try { report = JSON.parse(bridge.lastQualityReport()) } catch (e) { report = ({}) }
        try { guardian = JSON.parse(bridge.pipelineOp("guardian_check", "{}")) } catch (e) { guardian = ({}) }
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
                var st = s.overall || s.overall_machine || "?"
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

    function symbolRows() { return QF.symbolRows(report) }
    function diagnosisText() { return QF.diagnosisText(report, guardian) }
    function codaSummary() { return QF.codaSummary(report) }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10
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
                tip: bridge.busy ? "Verifica in corso" : "Esegui verifiche"
                primary: true
                enabled: !bridge.busy
                onClicked: JSON.parse(bridge.runQuality())
            }
            IconButton {
                iconName: "square"
                tip: "Annulla"
                enabled: bridge.busy
                danger: true
                onClicked: bridge.cancelJob()
            }
        }
        QualityB001Panel {
            bridge: page.bridge
            Layout.fillWidth: true
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.warn
            font.pixelSize: 13
            text: worst.relation_swap_pairs
                  ? ("Coppie troppo simili: " + worst.relation_swap_pairs + ".\n"
                     + (worst.samples || []).join("\n")
                     + "\nNon sono pensieri diversi. Non sono nel libro.\n"
                     + (worst.repair_note || ""))
                  : ""
        }
        TabBar {
            id: tabs
            Layout.fillWidth: true
            currentIndex: page.viewIndex
            onCurrentIndexChanged: page.viewIndex = currentIndex
            TabButton { text: "Panoramica" }
            TabButton { text: "Pensieri" }
            TabButton { text: "Simboli" }
            TabButton { text: "Percorsi" }
            TabButton { text: "Diagnostica" }
            background: Rectangle { color: Theme.surface; radius: Theme.radius; border.color: Theme.border }
        }
        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: page.viewIndex

            // 0 Panoramica
            Rectangle {
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 10
                    Text {
                        text: report.ok
                              ? ("Resoconto precedente, non questo pilota. Coda: "
                                 + (report.coda_ok ? "OK" : "FAIL"))
                              : (report.reason || "Esegui verifica dopo Mix")
                        color: Theme.warn
                        font.pixelSize: 15
                    }
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        color: Theme.textDim
                        text: "snap " + (report.snapshot_id || "?")
                              + " · cover " + (report.coverage || "?")
                              + " · pass " + (report.pass_machine || 0)
                              + " · fail " + (report.fail || 0)
                              + " · integral " + (report.book_machine_integral ? "si" : "no")
                              + " · Guardian " + (guardian.status || "?")
                              + " · CERTIFIED_BOOK=false"
                    }
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        color: Theme.textDim
                        font.pixelSize: 12
                        text: page.codaSummary() + " · coda=BL+path+densita'+soft; no PASS artistico auto"
                    }
                    Item { Layout.fillHeight: true }
                }
            }

            // 1 Pensieri
            ColumnLayout {
                spacing: 8
                RowLayout {
                    Text { text: "Famiglia"; color: Theme.textDim }
                    ComboBox {
                        model: page.families()
                        onActivated: page.filterFamily = currentText
                        Layout.preferredWidth: 240
                    }
                    Text { text: "Esito"; color: Theme.textDim }
                    ComboBox {
                        model: ["ALL", "PASS", "FAIL"]
                        onActivated: page.filterStatus = currentText
                        Layout.preferredWidth: 110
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
                        id: thoughts
                        anchors.fill: parent
                        anchors.margins: 8
                        clip: true
                        model: page.sampleRows()
                        delegate: Rectangle {
                            required property var modelData
                            required property int index
                            width: thoughts.width
                            height: 34
                            color: index % 2 ? Theme.elevated : "transparent"
                            Row {
                                anchors.verticalCenter: parent.verticalCenter
                                spacing: 10
                                Text { text: modelData.family_id || ""; color: Theme.accent; width: 200; elide: Text.ElideRight; font.pixelSize: 12 }
                                Text { text: modelData.surface || ""; color: Theme.text; width: 280; elide: Text.ElideRight; font.pixelSize: 12 }
                                Text {
                                    text: modelData.overall || ""
                                    color: (modelData.overall || "").indexOf("FAIL") >= 0 ? Theme.fail : Theme.text
                                    width: 90; font.pixelSize: 12
                                }
                                Text { text: "" + modelData.valence; color: Theme.textDim; font.pixelSize: 12; elide: Text.ElideRight; width: 220 }
                            }
                        }
                    }
                }
                ComboBox {
                    Layout.preferredWidth: 360
                    model: {
                        var xs = report.annotate_targets || []
                        var out = []
                        for (var i = 0; i < xs.length; i++)
                            out.push((xs[i].id || "") + " · " + ((xs[i].forms || []).join(" ")))
                        return out
                    }
                    onActivated: {
                        var xs = report.annotate_targets || []
                        if (index >= 0 && index < xs.length)
                            annot.targetId = xs[index].id || ""
                    }
                }
                QualityAnnotPanel {
                    id: annot
                    bridge: page.bridge
                    Layout.fillWidth: true
                }
            }

            // 2 Simboli
            Rectangle {
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ListView {
                    id: syms
                    anchors.fill: parent
                    anchors.margins: 8
                    clip: true
                    model: page.symbolRows()
                    header: Row {
                        width: syms.width; height: 28
                        spacing: 10
                        Text { text: "Famiglia"; color: Theme.textDim; width: 200; font.pixelSize: 11 }
                        Text { text: "Percorso"; color: Theme.textDim; width: 160; font.pixelSize: 11 }
                        Text { text: "Cover"; color: Theme.textDim; width: 80; font.pixelSize: 11 }
                        Text { text: "Pass/Fail"; color: Theme.textDim; font.pixelSize: 11 }
                    }
                    delegate: Rectangle {
                        required property var modelData
                        required property int index
                        width: syms.width; height: 32
                        color: index % 2 ? Theme.elevated : "transparent"
                        Row {
                            anchors.verticalCenter: parent.verticalCenter
                            spacing: 10
                            Text { text: modelData.family_id; color: Theme.accent; width: 200; elide: Text.ElideRight; font.pixelSize: 12 }
                            Text { text: modelData.path; color: Theme.text; width: 160; font.pixelSize: 12 }
                            Text { text: "" + modelData.coverage; color: Theme.textDim; width: 80; font.pixelSize: 12 }
                            Text { text: modelData.pass_machine + " / " + modelData.fail; color: Theme.text; font.pixelSize: 12 }
                        }
                    }
                }
            }

            // 3 Percorsi
            Rectangle {
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 8
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        color: Theme.text
                        font.pixelSize: 12
                        text: "Percorso deve concludere senza aggiungere/riordinare. Compose LMP fail "
                              + (((report.coda || {}).path_compose || {}).fail_n === undefined
                                 ? "?" : (report.coda.path_compose.fail_n))
                              + "/" + (((report.coda || {}).path_compose || {}).checked === undefined
                                 ? "?" : (report.coda.path_compose.checked))
                              + " (Diagnostica)."
                    }
                    Repeater {
                        model: page.symbolRows()
                        delegate: Text {
                            required property var modelData
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.textDim
                            font.pixelSize: 12
                            text: (modelData.family_id || "?") + " → " + (modelData.path || "—")
                                  + " · cover " + (modelData.coverage || "?")
                        }
                    }
                    Item { Layout.fillHeight: true }
                }
            }

            // 4 Diagnostica
            Rectangle {
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 8
                    RowLayout {
                        Text {
                            text: "Guardian: " + (guardian.status || "?")
                            color: guardian.status === "PASS" ? Theme.accent : Theme.warn
                            font.pixelSize: 14
                            Layout.fillWidth: true
                        }
                        IconButton {
                            iconName: "copy"
                            tip: "Copia diagnosi JSON"
                            onClicked: {
                                diag.selectAll()
                                diag.copy()
                                diag.deselect()
                            }
                        }
                    }
                    ScrollView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        TextArea {
                            id: diag
                            width: parent.width
                            readOnly: true
                            wrapMode: TextEdit.Wrap
                            color: Theme.text
                            font.family: Theme.monoFont || Theme.uiFont
                            font.pixelSize: 11
                            text: page.diagnosisText()
                            selectByMouse: true
                        }
                    }
                    Text {
                        color: Theme.textDim; font.pixelSize: 11
                        text: "Ctrl+C sulla diagnosi. Nessuna credenziale."
                    }
                }
            }
        }
    }
    readonly property int stationIndex: 5

    function isStationCurrent() {
        return !!(bridge && bridge.station === page.stationIndex)
    }

    function ensureBootLoaded() {
        if (page.bootLoaded || !isStationCurrent())
            return
        page.bootLoaded = true
        loadCached()
    }

    Connections {
        target: bridge
        function onStationChanged() {
            if (isStationCurrent())
                Qt.callLater(ensureBootLoaded)
        }
        function onJobFinished(kind) {
            if (kind === "quality" || kind === "error") {
                try { report = JSON.parse(bridge.lastJson) } catch (e) {}
            }
            if (kind === "mix") loadCached()
        }
    }

    Component.onCompleted: {
        if (bridge)
            worst = JSON.parse(bridge.pipelineOp("oracle_24_neighbors", "{}"))
        Qt.callLater(ensureBootLoaded)
    }
}
