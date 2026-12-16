import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: pane
    property var page
    // Testo copiato al clic: i binding su page.rows[i] (var) non si aggiornano.
    property bool hasPhrase: false
    property string phraseTitle: "Anteprima"
    property string phraseBody: "Seleziona una frase a sinistra per leggerla qui."
    property string phraseMeta: ""
    property string phraseQa: ""
    property string phraseHits: ""
    property string phraseBlock: ""
    property bool phraseLock: false
    property string phraseId: ""
    property string phraseText: ""
    property string phraseSourcePath: ""

    function showPhrase(row) {
        if (!row) {
            hasPhrase = false
            phraseTitle = "Anteprima"
            phraseBody = "Seleziona una frase a sinistra per leggerla qui."
            phraseMeta = ""
            phraseQa = ""
            phraseHits = ""
            phraseBlock = ""
            phraseLock = false
            phraseId = ""
            phraseText = ""
            phraseSourcePath = ""
            return
        }
        var qa = row.qa_flags || []
        var hits = row.black_hits || []
        var prov = row.provenance || row.source || "—"
        hasPhrase = true
        phraseTitle = "Frase #" + (row.n || "")
        phraseBody = row.text || ""
        phraseText = row.text || ""
        phraseId = row.id || ""
        phraseLock = !!row.has_passport
        phraseSourcePath = row.source_path || ""
        var state = row.preview_state
                ? (" · stato " + row.preview_state + ", non approvato")
                : ""
        var frag = row.fragment_conflict
                ? (" · frammento ripetuto: " + row.fragment_conflict)
                : ""
        phraseBlock = row.exclusion_plain || ""
        var block = phraseBlock ? (" · " + phraseBlock) : ""
        phraseMeta = "Provenienza: " + prov + (row.rights ? (" · " + row.rights) : "") + state + block + frag
        phraseQa = qa.length ? ("Residuo: " + qa.join(", ")) : ""
        phraseHits = hits.length
                ? ("Forme rastrello: " + hits.join(", ")
                   + (row.has_passport
                      ? " · Lock attivo"
                      : " · senza Lock resta nascosta se blacklist"))
                : ""
    }

    objectName: "libraryPreview"
    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border
    clip: true

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 10

        Text {
            objectName: "libraryPreviewTitle"
            Layout.fillWidth: true
            text: pane.phraseTitle
            color: Theme.text
            font.pixelSize: 16
            font.bold: true
        }

        RowLayout {
            visible: pane.hasPhrase
            spacing: 6
            IconButton {
                iconName: pane.phraseLock ? "lock" : "lock-open"
                tip: pane.phraseLock
                     ? "Togli Lock Libreria"
                     : "Lock Libreria: salva verso Alias nonostante rastrello"
                primary: pane.phraseLock
                onClicked: if (pane.phraseId) page.toggleLock(pane.phraseId)
            }
            IconButton {
                iconName: "sparkles"
                tip: "Apri questa frase in Pulizia"
                primary: true
                onClicked: if (pane.phraseId) page.openInPulizia(pane.phraseId, pane.phraseText)
            }
            IconButton {
                iconName: "folder"
                tip: "Apri cartella sorgente"
                enabled: pane.phraseSourcePath.length > 0
                onClicked: if (pane.phraseSourcePath) page.bridge.openSourcePath(pane.phraseSourcePath)
            }
            IconButton {
                iconName: "link"
                tip: "Apri in Alias"
                onClicked: if (pane.phraseId) page.bridge.goToStation(2, pane.phraseId)
            }
            IconButton {
                iconName: "trash-2"
                tip: "Elimina (blacklist frasi + rimozione)"
                danger: true
                onClicked: {
                    if (!pane.phraseId) return
                    page.banPhrase(pane.phraseId, pane.phraseText)
                }
            }
            Item { Layout.fillWidth: true }
        }

        Flickable {
            id: flick
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: width
            contentHeight: previewBody.implicitHeight
            boundsBehavior: Flickable.StopAtBounds

            Column {
                id: previewBody
                width: flick.width
                spacing: 10

                Text {
                    objectName: "libraryPreviewBody"
                    width: parent.width
                    wrapMode: Text.WordWrap
                    text: pane.phraseBody
                    color: Theme.text
                    font.pixelSize: 18
                    font.family: Theme.serifFont
                }
                Text {
                    width: parent.width
                    visible: pane.hasPhrase
                    wrapMode: Text.WordWrap
                    color: Theme.textDim
                    font.pixelSize: 11
                    text: pane.phraseMeta
                }
                Text {
                    objectName: "libraryExclusion"
                    width: parent.width
                    visible: pane.phraseBlock.length > 0
                    wrapMode: Text.WordWrap
                    color: Theme.warn
                    font.pixelSize: 13
                    text: pane.phraseBlock
                }
                Text {
                    width: parent.width
                    visible: pane.phraseQa.length > 0
                    wrapMode: Text.WordWrap
                    color: Theme.warn
                    font.pixelSize: 11
                    text: pane.phraseQa
                }
                Text {
                    width: parent.width
                    visible: pane.phraseHits.length > 0
                    wrapMode: Text.WordWrap
                    color: Theme.warn
                    font.pixelSize: 11
                    text: pane.phraseHits
                }
            }
        }
    }
}
