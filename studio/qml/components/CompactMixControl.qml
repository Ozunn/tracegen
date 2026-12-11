import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    property alias label: cap.text
    property alias from: mix.from
    property alias to: mix.to
    property alias value: mix.value
    property alias stepSize: mix.stepSize
    property string unit: ""
    property bool showSpin: true

    signal userMoved()

    // Altezza fissa; larghezza = parent (fill)
    implicitHeight: 36
    Layout.fillWidth: true
    Layout.preferredHeight: 36

    Text {
        id: cap
        anchors.left: parent.left
        anchors.verticalCenter: parent.verticalCenter
        width: 92
        color: Theme.textDim
        font.pixelSize: 12
        font.family: Theme.uiFont
        elide: Text.ElideRight
    }

    Row {
        id: spin
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        spacing: 2
        visible: root.showSpin
        IconButton {
            iconName: "minus"
            tip: "Diminuisci"
            implicitWidth: 28
            implicitHeight: 28
            iconSize: 14
            onClicked: {
                var nv = Math.max(mix.from, mix.value - Math.max(1, mix.stepSize || 1))
                mix.value = nv
                root.userMoved()
            }
        }
        Rectangle {
            width: 48
            height: 28
            radius: 6
            color: Theme.input
            border.color: Theme.border
            TextInput {
                anchors.fill: parent
                anchors.margins: 2
                text: String(Math.round(mix.value))
                color: Theme.text
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                font.pixelSize: 12
                inputMethodHints: Qt.ImhFormattedNumbersOnly
                validator: IntValidator { bottom: Math.round(mix.from); top: Math.round(mix.to) }
                onEditingFinished: {
                    var nv = parseInt(text)
                    if (isNaN(nv)) return
                    mix.value = Math.max(mix.from, Math.min(mix.to, nv))
                    root.userMoved()
                }
            }
        }
        IconButton {
            iconName: "plus"
            tip: "Aumenta"
            implicitWidth: 28
            implicitHeight: 28
            iconSize: 14
            onClicked: {
                var nv = Math.min(mix.to, mix.value + Math.max(1, mix.stepSize || 1))
                mix.value = nv
                root.userMoved()
            }
        }
    }

    MixSlider {
        id: mix
        anchors.left: cap.right
        anchors.leftMargin: 8
        anchors.right: spin.left
        anchors.rightMargin: 8
        anchors.verticalCenter: parent.verticalCenter
        height: 28
        onMoved: root.userMoved()
    }
}
