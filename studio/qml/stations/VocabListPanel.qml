import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: panel
    property var pageRef
    property alias roleBox: roleBox
    property alias blBox: blBox
    property alias kindBox: kindBox
    property alias search: search
    property alias showExcluded: showExcluded
    property alias pageField: pageField

    ColumnLayout {
        anchors.fill: parent
        spacing: 10

        Text {
            text: "Default: solo forme restanti (non in blacklist). Flag = ispeziona escluse in grigio."
                  + (pageRef.italianNote ? (" " + pageRef.italianNote) : "")
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }

        RowLayout {
            ComboBox {
                id: roleBox
                model: ["Tutti", "VERB", "ADV", "ADJ", "NOUN", "FUNC", "UNKNOWN"]
                Layout.preferredWidth: 120
                onActivated: {
                    pageRef.offset = 0
                    pageRef.refreshListOnly()
                    pageRef.persist()
                }
                background: Rectangle { radius: Theme.radius; color: Theme.input; border.color: Theme.border }
                contentItem: Text {
                    text: roleBox.displayText; color: Theme.text
                    verticalAlignment: Text.AlignVCenter; leftPadding: 10
                }
            }
            ComboBox {
                id: blBox
                model: ["Solo restanti", "Solo escluse", "Tutte (ispezione)"]
                Layout.preferredWidth: 150
                onActivated: {
                    pageRef.offset = 0
                    if (blBox.currentIndex === 1) kindBox.currentIndex = 0
                    pageRef.refreshListOnly()
                    pageRef.persist()
                }
                background: Rectangle { radius: Theme.radius; color: Theme.input; border.color: Theme.border }
                contentItem: Text {
                    text: blBox.displayText; color: Theme.text
                    verticalAlignment: Text.AlignVCenter; leftPadding: 10
                }
            }
            DarkCheckBox {
                id: showExcluded
                text: "Escluse in grigio"
                textColor: Theme.textDim
                Layout.preferredWidth: 150
                onToggled: function (on) {
                    showExcluded.checked = on
                    pageRef.offset = 0
                    pageRef.refreshListOnly()
                    pageRef.persist()
                }
            }
            ComboBox {
                id: kindBox
                model: ["Tutte le tipologie", "Solo italiane", "Simboli", "Numeri", "Emoticon", "Speciali", "Non IT", "Nomi propri", "Prestiti EN"]
                Layout.preferredWidth: 150
                onActivated: {
                    pageRef.offset = 0
                    pageRef.refreshListOnly()
                    pageRef.persist()
                }
                background: Rectangle { radius: Theme.radius; color: Theme.input; border.color: Theme.border }
                contentItem: Text {
                    text: kindBox.displayText; color: Theme.text
                    verticalAlignment: Text.AlignVCenter; leftPadding: 10; elide: Text.ElideRight
                }
            }
            DarkField {
                id: search
                placeholderText: "Filtra forma o lemma…"
                Layout.fillWidth: true
                onTextChanged: {
                    pageRef.offset = 0
                    pageRef.refreshListOnly()
                    pageRef.persist()
                }
            }
            IconButton {
                iconName: "chevron-left"
                tip: "Pagina precedente"
                enabled: pageRef.currentPage > 1
                onClicked: pageRef.goToPage(pageRef.currentPage - 1)
            }
            Text {
                text: "Pag."
                color: Theme.textDim
                font.pixelSize: 11
            }
            DarkField {
                id: pageField
                Layout.preferredWidth: 64
                horizontalAlignment: Text.AlignHCenter
                inputMethodHints: Qt.ImhDigitsOnly
                validator: IntValidator { bottom: 1; top: 999999 }
                onEditingFinished: {
                    if (pageRef.syncingPageField) return
                    pageRef.goToPage(text)
                }
                Keys.onPressed: (event) => {
                    if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                        pageRef.goToPage(pageField.text)
                        event.accepted = true
                    }
                }
            }
            Text {
                text: "/ " + pageRef.pageCount
                color: Theme.textDim
                font.pixelSize: 11
            }
            IconButton {
                iconName: "chevron-right"
                tip: "Pagina successiva"
                enabled: pageRef.currentPage < pageRef.pageCount
                onClicked: pageRef.goToPage(pageRef.currentPage + 1)
            }
        }

        SplitView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            orientation: Qt.Horizontal
            handle: Rectangle { implicitWidth: 4; color: Theme.border }

            Rectangle {
                SplitView.preferredWidth: parent.width * 0.42
                color: Theme.surface
                radius: Theme.radius
                border.color: Theme.border
                ListView {
                    id: list
                    anchors.fill: parent
                    anchors.margins: 6
                    clip: true
                    model: pageRef.rows
                    focus: true
                    keyNavigationEnabled: false
                    Keys.onPressed: (event) => {
                        if (event.key === Qt.Key_Up) { pageRef.moveSelection(-1); event.accepted = true }
                        else if (event.key === Qt.Key_Down) { pageRef.moveSelection(1); event.accepted = true }
                    }
                    delegate: Rectangle {
                        required property var modelData
                        required property int index
                        width: list.width
                        height: 48
                        radius: 6
                        color: {
                            if (pageRef.selected === index) return Theme.accentSoft
                            if (rowMa.pressed) return Theme.accentSoft
                            if (rowMa.containsMouse) return Theme.elevated
                            return index % 2 ? Theme.elevated : "transparent"
                        }
                        border.color: {
                            if (pageRef.selected === index || rowMa.pressed) return Theme.accent
                            if (rowMa.containsMouse) return Theme.border
                            return "transparent"
                        }
                        border.width: (pageRef.selected === index || rowMa.containsMouse || rowMa.pressed) ? 1 : 0
                        scale: rowMa.pressed ? 0.985 : 1.0
                        Behavior on color { ColorAnimation { duration: 80 } }
                        Behavior on scale { NumberAnimation { duration: 60 } }
                        MouseArea {
                            id: rowMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: pageRef.selectRow(index)
                        }
                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 8
                            spacing: 6
                            opacity: modelData.blacklisted ? 0.45 : 1.0
                            Text {
                                text: modelData.form
                                         + (modelData.editorial_status
                                            ? (" · " + modelData.editorial_status)
                                            : "")
                                         + (modelData.blacklisted ? " · esclusa" : "")
                                color: modelData.blacklisted ? Theme.textDim : Theme.text
                                font.pixelSize: 14
                                Layout.fillWidth: true
                                elide: Text.ElideRight
                            }
                            StatusChip { label: modelData.role || "?"; tone: "neutral" }
                            IconButton {
                                iconName: "ban"; iconSize: 15
                                tip: modelData.blacklisted ? "Togli dalla blacklist" : "Metti in blacklist"
                                danger: !!modelData.blacklisted
                                primary: !!modelData.blacklisted
                                implicitWidth: 28; implicitHeight: 28
                                onClicked: pageRef.toggleBlackRow(modelData.form, !!modelData.blacklisted)
                            }
                        }
                    }
                }
            }

            Rectangle {
                SplitView.fillWidth: true
                color: Theme.panel
                radius: Theme.radius
                border.color: Theme.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 8
                    Text {
                        text: pageRef.selected >= 0 ? pageRef.rows[pageRef.selected].form : "Scheda parola"
                        color: Theme.text
                        font.pixelSize: 22
                        font.family: Theme.serifFont
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }
                    ScrollView {
                        id: detailScroll
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        contentWidth: availableWidth
                        Column {
                            width: detailScroll.availableWidth
                            spacing: 8
                            Text {
                                visible: pageRef.selected >= 0
                                width: parent.width
                                wrapMode: Text.WordWrap
                                color: Theme.textDim
                                text: pageRef.selected >= 0
                                      ? ("Stato: " + (pageRef.rows[pageRef.selected].editorial_status || "—")
                                         + "\nRuolo " + pageRef.rows[pageRef.selected].role
                                         + " · lemmi: " + ((pageRef.rows[pageRef.selected].lemmas || []).join(", ") || "—")
                                         + " · tipi: " + ((pageRef.rows[pageRef.selected].kinds || []).join(", ") || "—")
                                         + "\nQuanto e' comune (preferenza, non esclusione): "
                                         + (pageRef.rows[pageRef.selected].freq_zipf != null
                                            ? ("" + pageRef.rows[pageRef.selected].freq_zipf)
                                            : "non misurata ora")
                                         + "\nTag: " + ((pageRef.rows[pageRef.selected].tags || []).join(" · ") || "—")
                                         + "\nPorte Morph: osservate "
                                         + (pageRef.rows[pageRef.selected].lmp_observed_n != null
                                            ? ("" + pageRef.rows[pageRef.selected].lmp_observed_n)
                                            : "?")
                                         + " · sconosciute "
                                         + (pageRef.rows[pageRef.selected].lmp_unknown_n != null
                                            ? ("" + pageRef.rows[pageRef.selected].lmp_unknown_n)
                                            : "?"))
                                      : "Seleziona una forma a sinistra"
                            }
                            Text {
                                visible: pageRef.selected >= 0
                                width: parent.width
                                wrapMode: Text.WordWrap
                                color: Theme.textDim
                                font.pixelSize: 11
                                text: {
                                    var doors = pageRef.rows[pageRef.selected].lmp_doors || []
                                    if (!doors.length) return ""
                                    var lines = [pageRef.rows[pageRef.selected].lmp_note || ""]
                                    for (var i = 0; i < doors.length; i++) {
                                        var d = doors[i]
                                        var head = d.field_id || ""
                                        if (d.meaning_it) head = head + " — " + d.meaning_it
                                        lines.push(head + ": " + d.status + " = " + d.value)
                                    }
                                    return lines.join("\n")
                                }
                            }
                            Text {
                                visible: pageRef.selected >= 0 && !pageRef.rows[pageRef.selected].likely_italian
                                width: parent.width
                                wrapMode: Text.WordWrap
                                color: Theme.warn
                                text: "Attenzione: forma non tipicamente italiana (rumore/nome proprio/prestito)."
                            }
                        }
                    }
                    Text {
                        text: "Frecce = lista/pagine · B = toggle blacklist · maniglia destra = pannello · Esc = chiudi"
                        color: Theme.textDim
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }
                    RowLayout {
                        visible: pageRef.selected >= 0
                        IconButton {
                            iconName: "ban"
                            tip: pageRef.rows[pageRef.selected].blacklisted ? "Togli dalla blacklist" : "Metti in blacklist"
                            danger: !!pageRef.rows[pageRef.selected].blacklisted
                            primary: !!pageRef.rows[pageRef.selected].blacklisted
                            onClicked: pageRef.toggleBlackRow(
                                pageRef.rows[pageRef.selected].form,
                                !!pageRef.rows[pageRef.selected].blacklisted
                            )
                        }
                        PrimaryButton {
                            text: "Scheda LMP"
                            onClicked: pageRef.openLmpSheet(pageRef.rows[pageRef.selected].form)
                        }
                        Item { Layout.fillWidth: true }
                        IconButton {
                            iconName: "scissors"; tip: "Vai a Spezza"
                            onClicked: pageRef.bridge.goToStation(3, "")
                        }
                    }
                }
            }
        }
    }
}
