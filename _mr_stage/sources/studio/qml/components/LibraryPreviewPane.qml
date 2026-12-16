import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: pane
    property var page

    color: Theme.panel
    radius: Theme.radius
    border.color: Theme.border

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 10
        Text {
            text: page.selected >= 0 ? ("Frase #" + page.rows[page.selected].n) : "Anteprima"
            color: Theme.text
            font.pixelSize: 16
        }
        ScrollView {
            id: libPreviewScroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: availableWidth
            Text {
                width: libPreviewScroll.availableWidth
                wrapMode: Text.WordWrap
                text: page.selected >= 0 ? page.rows[page.selected].text : "Seleziona una frase a sinistra"
                color: Theme.text
                font.pixelSize: 18
                font.family: Theme.serifFont
            }
        }
        Text {
            visible: page.selected >= 0
            text: "Provenienza: " + (page.rows[page.selected].provenance || page.rows[page.selected].source || "—")
                  + (page.rows[page.selected].rights ? (" · " + page.rows[page.selected].rights) : "")
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 11
        }
        Text {
            visible: page.selected >= 0 && (page.rows[page.selected].qa_flags || []).length > 0
            text: "Residuo segnalato: " + (page.rows[page.selected].qa_flags || []).join(", ")
            color: Theme.warn
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 11
        }
        Text {
            visible: page.selected >= 0 && (page.rows[page.selected].black_hits || []).length > 0
            text: "Forme in blacklist: "
                  + (page.rows[page.selected].black_hits || []).join(", ")
                  + (page.rows[page.selected].has_passport
                     ? " · Lock Libreria attivo (eccezione sulla frase)"
                     : " · nasconde finche' non metti Lock Libreria o ripristini la forma")
            color: Theme.warn
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 11
        }
        RowLayout {
            visible: page.selected >= 0
            IconButton {
                iconName: page.rows[page.selected].has_passport ? "lock" : "lock-open"
                tip: page.rows[page.selected].has_passport
                     ? "Togli Lock Libreria (tornano le regole di blocco)"
                     : "Lock Libreria: salva questa frase; passa ad Alias nonostante il rastrello"
                primary: !!page.rows[page.selected].has_passport
                onClicked: page.toggleLock(page.rows[page.selected].id)
            }
            IconButton {
                iconName: "folder"
                tip: "Apri cartella sorgente"
                enabled: !!(page.rows[page.selected].source_path)
                onClicked: page.bridge.openSourcePath(page.rows[page.selected].source_path)
            }
            IconButton {
                iconName: "link"
                tip: "Apri questa frase in Alias"
                primary: true
                onClicked: page.bridge.goToStation(2, page.rows[page.selected].id)
            }
            IconButton {
                iconName: "trash-2"
                tip: "Rimuovi frase"
                danger: true
                onClicked: {
                    page.bridge.removePhrase(page.rows[page.selected].id)
                    page.selected = -1
                    page.refresh()
                }
            }
            Item { Layout.fillWidth: true }
        }
    }
}
