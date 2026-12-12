import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

// Glossario Schede LMP: stati porte + contatori + fonti (testo grande, a schede)
Item {
    id: root
    implicitHeight: col.implicitHeight

    function badgeColor(kind) {
        if (kind === "ok") return Theme.accentSoft
        if (kind === "warn") return "#353028"
        if (kind === "fail") return "#352825"
        if (kind === "mute") return Theme.elevated
        if (kind === "defer") return "#2A2E38"
        return Theme.surface
    }
    function badgeBorder(kind) {
        if (kind === "ok") return Theme.accent
        if (kind === "warn") return Theme.warn
        if (kind === "fail") return Theme.fail
        if (kind === "defer") return "#6B7A99"
        return Theme.border
    }
    function badgeText(kind) {
        if (kind === "ok") return Theme.accent
        if (kind === "warn") return Theme.warn
        if (kind === "fail") return Theme.fail
        if (kind === "defer") return "#A8B4D0"
        return Theme.text
    }

    ColumnLayout {
        id: col
        anchors.left: parent.left
        anchors.right: parent.right
        spacing: 14

        Text {
            Layout.fillWidth: true
            text: "Schede LMP — cosa significano le diciture"
            color: Theme.text
            font.pixelSize: 20
            font.bold: true
            font.family: Theme.serifFont
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.textDim
            font.pixelSize: 14
            text: "Nella tab Schede LMP ogni rettangolo e' una «porta»: un pezzo di informazione sulla parola. "
                  + "Il colore e la scritta in maiuscolo dicono se la sappiamo, se non serve, o se la rimandiamo."
        }

        Text {
            text: "Stati della porta"
            color: Theme.accent
            font.pixelSize: 15
            font.bold: true
            Layout.topMargin: 4
        }

        GridLayout {
            Layout.fillWidth: true
            columns: width > 900 ? 2 : 1
            rowSpacing: 10
            columnSpacing: 12

            Repeater {
                model: [
                    {
                        code: "OBSERVED",
                        kind: "ok",
                        title: "Osservato (Morph)",
                        body: "Lo abbiamo letto dal dizionario Morph-it sulla forma. Esempio: genere, numero, tempo verbale."
                    },
                    {
                        code: "VALIDATED_SOURCE",
                        kind: "ok",
                        title: "Confermato da fonte",
                        body: "Valore preso da una fonte esterna affidabile (Flex It, UniMorph, T-PAS, UD, WordNet…). "
                              + "In scheda vedi anche «src=…»."
                    },
                    {
                        code: "NOT_APPLICABLE",
                        kind: "mute",
                        title: "Non si applica (N/A)",
                        body: "Questa casella non riguarda questa parola. Esempio: «ausiliare» su un nome, "
                              + "o «genere» su un infinito. Non e' un buco: e' fuori posto."
                    },
                    {
                        code: "DEFERRED",
                        kind: "defer",
                        title: "Differita (day-2)",
                        body: "La rimandiamo di proposito. Serve analisi sintattica/semantica profonda "
                              + "(controllo, raising, ambito…) che oggi non ha un dizionario scaricabile lemma-per-lemma. "
                              + "Non e' un errore e non e' «manca Morph»: e' lavoro previsto dopo, quando la rete Spezza/Mix "
                              + "avra' bisogno di quel pezzo. Nei contatori compare come «differite»."
                    },
                    {
                        code: "UNKNOWN",
                        kind: "fail",
                        title: "Sconosciuto",
                        body: "Qui servirebbe un dato, ma non ce l'abbiamo ancora (o la fonte non esiste come file). "
                              + "A volte la nota dice sources_exhausted = abbiamo cercato e non c'e' un dump scaricabile. "
                              + "Non inventiamo: lasciamo vuoto in modo onesto."
                    }
                ]
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true
                    Layout.preferredHeight: cardCol.implicitHeight + 24
                    radius: Theme.radius
                    color: Theme.panel
                    border.color: root.badgeBorder(modelData.kind)
                    border.width: 1
                    ColumnLayout {
                        id: cardCol
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 14
                        spacing: 8
                        RowLayout {
                            spacing: 10
                            Rectangle {
                                radius: 8
                                color: root.badgeColor(modelData.kind)
                                border.color: root.badgeBorder(modelData.kind)
                                implicitWidth: codeLab.implicitWidth + 16
                                implicitHeight: 28
                                Text {
                                    id: codeLab
                                    anchors.centerIn: parent
                                    text: modelData.code
                                    color: root.badgeText(modelData.kind)
                                    font.pixelSize: 12
                                    font.bold: true
                                }
                            }
                            Text {
                                text: modelData.title
                                color: Theme.text
                                font.pixelSize: 16
                                font.bold: true
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.text
                            font.pixelSize: 14
                            lineHeight: 1.25
                            text: modelData.body
                        }
                    }
                }
            }
        }

        Text {
            text: "Contatori in cima alla scheda"
            color: Theme.accent
            font.pixelSize: 15
            font.bold: true
            Layout.topMargin: 8
        }

        GridLayout {
            Layout.fillWidth: true
            columns: width > 800 ? 3 : 2
            rowSpacing: 8
            columnSpacing: 10
            Repeater {
                model: [
                    { k: "noti", v: "Porte riempite (OBSERVED o VALIDATED_SOURCE)." },
                    { k: "N/A", v: "Porte NOT_APPLICABLE: non riguardano questa parola." },
                    { k: "differite", v: "Porte DEFERRED: rimandate di proposito (day-2)." },
                    { k: "UNKNOWN", v: "Porte ancora senza dato onesto." },
                    { k: "porte", v: "Totale rettangoli della scheda." }
                ]
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true
                    implicitHeight: c.implicitHeight + 20
                    radius: 8
                    color: Theme.surface
                    border.color: Theme.border
                    ColumnLayout {
                        id: c
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 10
                        spacing: 4
                        Text {
                            text: modelData.k
                            color: Theme.accent
                            font.pixelSize: 15
                            font.bold: true
                        }
                        Text {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            color: Theme.text
                            font.pixelSize: 13
                            text: modelData.v
                        }
                    }
                }
            }
        }

        Text {
            text: "Riga «Fonti: OMW · Wiki · …»"
            color: Theme.accent
            font.pixelSize: 15
            font.bold: true
            Layout.topMargin: 8
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.text
            font.pixelSize: 14
            lineHeight: 1.25
            text: "Conta quante volte le fonti G2 hanno contribuito a quella scheda. "
                  + "OMW/Wiki = sensi e glosse; UniMorph/Flex = morfologia fine; T-PAS = pattern dei verbi; "
                  + "CompL = tratti lessicali; UD = frame da corpus. Zero non e' un guasto: quella fonte "
                  + "semplicemente non ha un hit per quella forma."
        }

        Rectangle {
            Layout.fillWidth: true
            implicitHeight: tipCol.implicitHeight + 22
            radius: Theme.radius
            color: Theme.accentSoft
            border.color: Theme.accent
            ColumnLayout {
                id: tipCol
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 12
                spacing: 4
                Text {
                    text: "In pratica"
                    color: Theme.accent
                    font.pixelSize: 15
                    font.bold: true
                }
                Text {
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    color: Theme.text
                    font.pixelSize: 14
                    text: "Verde/accento = sappiamo qualcosa di utile. Grigio N/A = ignorala. "
                          + "Bluastro DEFERRED = «dopo». Rosso UNKNOWN = buco onesto, non inventato. "
                          + "Passa il mouse sui rettangoli: si illuminano per leggerli meglio."
                }
            }
        }
    }
}
