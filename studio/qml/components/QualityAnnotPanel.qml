import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root
    property var bridge
    property var annotations: []
    property string targetId: ""
    property string statusText: ""
    property var targetHints: []

    color: Theme.elevated
    radius: Theme.radius
    border.color: Theme.border
    implicitHeight: col.implicitHeight + 16

    onTargetIdChanged: {
        if (idField && idField.text !== targetId)
            idField.text = targetId
    }

    function reload() {
        if (!bridge) return
        try {
            var r = JSON.parse(bridge.pipelineOp("quality_list_annotations", "{}"))
            annotations = r.annotations || []
            statusText = "annotazioni " + (r.n || 0)
        } catch (e) {
            annotations = []
            statusText = "annotazioni ?"
        }
    }

    function saveGrade(grade) {
        if (!bridge || !targetId) {
            statusText = "serve ID pagina/frase"
            return
        }
        try {
            var r = JSON.parse(bridge.annotate(targetId, grade, noteField.text || ""))
            statusText = r.ok ? ("salvata " + grade) : (r.reason || "errore")
            if (r.ok) reload()
        } catch (e) {
            statusText = "errore annotate"
        }
    }

    ColumnLayout {
        id: col
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 8
        spacing: 6
        Text {
            text: "Annotazione umana S0–S3 (no LLM)"
            color: Theme.text
            font.pixelSize: 12
        }
        RowLayout {
            TextField {
                id: idField
                Layout.preferredWidth: 220
                placeholderText: "page_id / phrase_id"
                color: Theme.text
                onTextChanged: root.targetId = text.trim()
                background: Rectangle { color: Theme.surface; radius: 4; border.color: Theme.border }
            }
            TextField {
                id: noteField
                Layout.fillWidth: true
                placeholderText: "nota (opz.)"
                color: Theme.text
                background: Rectangle { color: Theme.surface; radius: 4; border.color: Theme.border }
            }
        }
        RowLayout {
            spacing: 6
            Repeater {
                model: ["S0", "S1", "S2", "S3", "UNKNOWN"]
                Button {
                    required property string modelData
                    text: modelData
                    onClicked: root.saveGrade(modelData)
                }
            }
            Item { Layout.fillWidth: true }
            Text { text: root.statusText; color: Theme.textDim; font.pixelSize: 11 }
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 11
            text: {
                var xs = root.annotations || []
                if (!xs.length) return "Nessuna annotazione ancora."
                var last = xs.slice(-5)
                var lines = []
                for (var i = 0; i < last.length; i++) {
                    var a = last[i]
                    lines.push((a.grade || "?") + " · " + (a.phrase_id || "") + " · " + (a.note || ""))
                }
                return lines.join("\n")
            }
        }
    }
    Component.onCompleted: Qt.callLater(reload)
}
