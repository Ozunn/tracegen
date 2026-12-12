import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

// Sezioni Percorso / Ruoli / Blacklist / Mix (testo grande, griglia)
Item {
    id: root
    property int section: 0
    property real canvasWidth: 800
    implicitHeight: body.implicitHeight

    ColumnLayout {
        id: body
        anchors.left: parent.left
        anchors.right: parent.right
        spacing: 12

        // Percorso
        ColumnLayout {
            visible: root.section === 0
            Layout.fillWidth: true
            spacing: 12
            Text {
                text: "Percorso consigliato (stazioni 1→7)"
                color: Theme.text
                font.pixelSize: 20
                font.bold: true
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                color: Theme.textDim
                font.pixelSize: 14
                text: "Segui l'ordine sotto. Ogni riquadro e' una stazione del menu a sinistra."
            }
            Flow {
                Layout.fillWidth: true
                spacing: 10
                Repeater {
                    model: [
                        { n: "1", t: "Vocabolario", d: "Scegli cosa escludere (blacklist). Maniglia destra = gruppi / Rastrello." },
                        { n: "2", t: "Libreria", d: "Carica e sfoglia le frasi sorgente validate." },
                        { n: "3", t: "Alias", d: "Bozze semplificate. Anteprima = testo da usare. Matita = modifica. Lucchetto = non rigenerare. «Da rivedere» = serve la tua scelta." },
                        { n: "4", t: "Spezza", d: "Spezza in token. Rispetta la blacklist." },
                        { n: "5", t: "Mix", d: "Compone le pagine (preset tipografici KDP)." },
                        { n: "6", t: "Qualita'", d: "Verifica copertura e segnalazioni." },
                        { n: "7", t: "Libro", d: "Prova editoriale. CURRENT resta protetto." }
                    ]
                    delegate: Rectangle {
                        required property var modelData
                        width: Math.min(360, Math.max(260, (root.canvasWidth - 48) / 2))
                        height: stCol.implicitHeight + 20
                        radius: 10
                        color: Theme.surface
                        border.color: Theme.border
                        ColumnLayout {
                            id: stCol
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.margins: 12
                            spacing: 6
                            RowLayout {
                                spacing: 8
                                Rectangle {
                                    width: 28; height: 28; radius: 14
                                    color: Theme.accentSoft
                                    border.color: Theme.accent
                                    Text {
                                        anchors.centerIn: parent
                                        text: modelData.n
                                        color: Theme.accent
                                        font.bold: true
                                        font.pixelSize: 13
                                    }
                                }
                                Text {
                                    text: modelData.t
                                    color: Theme.text
                                    font.pixelSize: 16
                                    font.bold: true
                                    Layout.fillWidth: true
                                }
                            }
                            Text {
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                                color: Theme.text
                                font.pixelSize: 13
                                lineHeight: 1.2
                                text: modelData.d
                            }
                        }
                    }
                }
            }
            Rectangle {
                Layout.fillWidth: true
                implicitHeight: ord.implicitHeight + 20
                radius: 10
                color: Theme.accentSoft
                border.color: Theme.accent
                Text {
                    id: ord
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 12
                    wrapMode: Text.WordWrap
                    color: Theme.text
                    font.pixelSize: 14
                    text: "<b>Ordine pratico:</b> Libreria → Alias (approva / lucchetto) → Vocabolario blacklist → Spezza → Mix → Qualita' → Libro"
                    textFormat: Text.RichText
                }
            }
        }

        // Ruoli
        ColumnLayout {
            visible: root.section === 1
            Layout.fillWidth: true
            spacing: 12
            Text {
                text: "Ruoli grammaticali (etichette, non errori)"
                color: Theme.text
                font.pixelSize: 20
                font.bold: true
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                color: Theme.textDim
                font.pixelSize: 14
                text: "Nel Vocabolario vedi chip tipo VERB o NOUN. Dicono che tipo di parola e', secondo Morph-it."
            }
            GridLayout {
                Layout.fillWidth: true
                columns: root.canvasWidth > 700 ? 3 : 2
                rowSpacing: 10
                columnSpacing: 10
                Repeater {
                    model: [
                        { code: "VERB", ex: "camminare, e', erano", why: "Verbo" },
                        { code: "ADV", ex: "davvero, lentamente", why: "Avverbio" },
                        { code: "ADJ", ex: "bella, nuovo", why: "Aggettivo" },
                        { code: "NOUN", ex: "casa, occasione", why: "Nome / sostantivo" },
                        { code: "FUNC", ex: "a, di, e, il", why: "Parole di funzione (articoli, prep., cong.)" },
                        { code: "UNKNOWN", ex: "forma poco chiara", why: "Morph-it non ha classificato bene" }
                    ]
                    delegate: Rectangle {
                        required property var modelData
                        Layout.fillWidth: true
                        implicitHeight: rcol.implicitHeight + 20
                        radius: 10
                        color: Theme.surface
                        border.color: Theme.border
                        ColumnLayout {
                            id: rcol
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.margins: 12
                            spacing: 4
                            Text {
                                text: modelData.code
                                color: Theme.accent
                                font.pixelSize: 18
                                font.bold: true
                            }
                            Text {
                                text: modelData.why
                                color: Theme.text
                                font.pixelSize: 14
                                font.bold: true
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                            }
                            Text {
                                text: "es. " + modelData.ex
                                color: Theme.textDim
                                font.pixelSize: 13
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                            }
                        }
                    }
                }
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                color: Theme.text
                font.pixelSize: 14
                text: "Morph-it contiene anche nomi propri, emoticon e prestiti. Per il libro usa filtro "
                      + "«Solo italiane» e la blacklist (Rastrello)."
            }
        }

        // Blacklist
        ColumnLayout {
            visible: root.section === 3
            Layout.fillWidth: true
            spacing: 12
            Text {
                text: "Blacklist — una sola icona"
                color: Theme.text
                font.pixelSize: 20
                font.bold: true
                font.family: Theme.serifFont
            }
            RowLayout {
                spacing: 14
                Layout.fillWidth: true
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: b1.implicitHeight + 24
                    radius: 10
                    color: "#352825"
                    border.color: Theme.fail
                    ColumnLayout {
                        id: b1
                        anchors.margins: 14
                        anchors.fill: parent
                        spacing: 6
                        Text {
                            text: "Icona ROSSA / attiva"
                            color: Theme.fail
                            font.pixelSize: 16
                            font.bold: true
                        }
                        Text {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.text
                            font.pixelSize: 14
                            text: "Parola esclusa: non si usa nel libro e di solito non la vedi negli elenchi «restanti»."
                        }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: b2.implicitHeight + 24
                    radius: 10
                    color: Theme.surface
                    border.color: Theme.border
                    ColumnLayout {
                        id: b2
                        anchors.margins: 14
                        anchors.fill: parent
                        spacing: 6
                        Text {
                            text: "Icona neutra"
                            color: Theme.text
                            font.pixelSize: 16
                            font.bold: true
                        }
                        Text {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.text
                            font.pixelSize: 14
                            text: "Parola ammessa: puo' entrare in Spezza / Mix (se supera gli altri filtri)."
                        }
                    }
                }
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                color: Theme.text
                font.pixelSize: 14
                text: "Vale in Vocabolario e in Spezza (colonna A–Z). La maniglia a destra in Vocabolario "
                      + "apre i gruppi del Rastrello (troncamenti, oscenita', tempi…)."
            }
        }

        // Mix
        ColumnLayout {
            visible: root.section === 4
            Layout.fillWidth: true
            spacing: 12
            Text {
                text: "Mix — densita' e bilancio"
                color: Theme.text
                font.pixelSize: 20
                font.bold: true
                font.family: Theme.serifFont
            }
            GridLayout {
                Layout.fillWidth: true
                columns: root.canvasWidth > 720 ? 2 : 1
                rowSpacing: 10
                columnSpacing: 10
                Repeater {
                    model: [
                        {
                            t: "Parole / pagina",
                            d: "Obiettivo tipografico (circa 100–400). Dentro Tracegen diventa «forme per pagina» del motore simbolico (scala 1–8)."
                        },
                        {
                            t: "Bilancio A / B",
                            d: "Quota pagine famiglia simbolica A rispetto a B. 0 = solo B, 100 = solo A. Le pagine stanno a multipli di 4."
                        },
                        {
                            t: "Verbi · Avverbi · Aggettivi · Sostantivi",
                            d: "Pesi indipendenti: muoverne uno non azzera gli altri. Aggiorna la fattibilita' mostrata nel pannello."
                        }
                    ]
                    delegate: Rectangle {
                        required property var modelData
                        Layout.fillWidth: true
                        implicitHeight: mcol.implicitHeight + 22
                        radius: 10
                        color: Theme.surface
                        border.color: Theme.border
                        ColumnLayout {
                            id: mcol
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.margins: 12
                            spacing: 6
                            Text {
                                text: modelData.t
                                color: Theme.accent
                                font.pixelSize: 15
                                font.bold: true
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                            }
                            Text {
                                text: modelData.d
                                color: Theme.text
                                font.pixelSize: 14
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                                lineHeight: 1.25
                            }
                        }
                    }
                }
            }
        }
    }
}
