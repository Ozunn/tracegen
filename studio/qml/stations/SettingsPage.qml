import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property var bridge
    signal closeRequested()

    Rectangle {
        anchors.fill: parent
        color: Theme.canvas
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 12

        RowLayout {
            IconButton {
                iconName: "chevron-left"
                tip: "Torna allo Studio"
                onClicked: page.closeRequested()
            }
            Text {
                text: "Impostazioni"
                color: Theme.text
                font.pixelSize: 22
                font.family: Theme.serifFont
                Layout.fillWidth: true
            }
            IconButton {
                iconName: "x"
                tip: "Chiudi"
                danger: true
                onClicked: page.closeRequested()
            }
        }

        Text {
            text: "Guide rapide e preferenze. Qui non si tocca CURRENT ne' i libri certificati."
            color: Theme.textDim
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            font.pixelSize: 12
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: availableWidth
            ColumnLayout {
                width: parent ? parent.availableWidth : 100
                spacing: 14

                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: rolesCol.implicitHeight + 28
                    radius: Theme.radius
                    color: Theme.panel
                    border.color: Theme.border
                    ColumnLayout {
                        id: rolesCol
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 8
                        Text {
                            text: "Cosa significano VERB, ADJ, NOUN…"
                            color: Theme.text
                            font.pixelSize: 16
                            font.bold: true
                        }
                        Text {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.textDim
                            font.pixelSize: 13
                            text: "Sono etichette grammaticali (ruolo della parola), non errori.\n"
                                  + "• VERB = verbo (es. camminare, è, erano)\n"
                                  + "• ADV = avverbio (es. davvero, lentamente)\n"
                                  + "• ADJ = aggettivo (es. bella, a-storica, nuovo)\n"
                                  + "• NOUN = nome/sostantivo (es. casa, occasione)\n"
                                  + "• FUNC = parole di funzione: articoli, preposizioni, congiunzioni (es. a, di, e)\n"
                                  + "• UNKNOWN = Morph-it non ha classificato bene quella forma\n\n"
                                  + "Morph-it e' un dizionario morfologico italiano: contiene anche nomi propri (NPR), "
                                  + "emoticon e prestiti. Per il libro usa filtro «Solo italiane» e la blacklist."
                        }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: pipeCol.implicitHeight + 28
                    radius: Theme.radius
                    color: Theme.panel
                    border.color: Theme.border
                    ColumnLayout {
                        id: pipeCol
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 8
                        Text {
                            text: "Come usare la pipeline (1→7)"
                            color: Theme.text
                            font.pixelSize: 16
                            font.bold: true
                        }
                        Text {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.textDim
                            font.pixelSize: 13
                            text: "1 Vocabolario — scegli cosa escludere (blacklist). Maniglia a destra apre il pannello gruppi.\n"
                                  + "2 Libreria — carica e sfoglia le frasi sorgente validate.\n"
                                  + "3 Alias — bozze semplificate. Anteprima = testo da usare. Matita = modifica. "
                                  + "Lucchetto = non rigenerare e tieni quel testo nelle fasi dopo. "
                                  + "«Da rivedere» = serve la tua scelta (hover sul badge per il perche').\n"
                                  + "4 Spezza — spezza in token (rispetta blacklist).\n"
                                  + "5 Mix — compone le pagine (preset KDP tipografici).\n"
                                  + "6 Qualita' — verifica copertura e segnalazioni.\n"
                                  + "7 Libro — prova editoriale; CURRENT resta protetto.\n\n"
                                  + "Ordine consigliato: Libreria → Alias (approva/lucchetto) → Vocabolario blacklist → Spezza → Mix → Qualita' → Libro."
                        }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: blCol.implicitHeight + 28
                    radius: Theme.radius
                    color: Theme.panel
                    border.color: Theme.border
                    ColumnLayout {
                        id: blCol
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 8
                        Text {
                            text: "Blacklist (una sola icona)"
                            color: Theme.text
                            font.pixelSize: 16
                            font.bold: true
                        }
                        Text {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.textDim
                            font.pixelSize: 13
                            text: "L'icona divieto (ban) e' un interruttore: rossa/attiva = parola esclusa; "
                                  + "neutra = ammessa. Vale in Vocabolario e in Spezza (colonna A–Z). "
                                  + "La maniglia a destra in Vocabolario apre i gruppi."
                        }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: mixCol.implicitHeight + 28
                    radius: Theme.radius
                    color: Theme.panel
                    border.color: Theme.border
                    ColumnLayout {
                        id: mixCol
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 8
                        Text {
                            text: "Mix: densita' e bilancio A/B"
                            color: Theme.text
                            font.pixelSize: 16
                            font.bold: true
                        }
                        Text {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.textDim
                            font.pixelSize: 13
                            text: "• Parole/pag = obiettivo tipografico (100–400). Internamente diventa "
                                  + "«forme per pagina» del motore simbolico (1–8).\n"
                                  + "• Bilancio A/B = quota pagine della famiglia simbolica A rispetto a B "
                                  + "(0 solo B, 100 solo A). Le pagine devono stare a multipli di 4.\n"
                                  + "• Verbi/Avverbi/Aggettivi/Sostantivi = pesi indipendenti: muoverne uno "
                                  + "non azzera gli altri; aggiorna pero' la fattibilita'."
                        }
                    }
                }

                RowLayout {
                    IconButton {
                        iconName: "rotate-ccw"
                        tip: "Ripristina preferenze UI"
                        onClicked: if (bridge) bridge.resetUiPrefs()
                    }
                    Text {
                        text: "Ripristina layout/preferenze UI (non cancella frasi o blacklist)"
                        color: Theme.textDim
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                        font.pixelSize: 12
                    }
                }
            }
        }
    }
}
