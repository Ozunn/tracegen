import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

RowLayout {
    id: root
    property alias label: cap.text
    property alias from: mix.from
    property alias to: mix.to
    property alias value: mix.value
    property alias stepSize: mix.stepSize
    property string unit: ""
    property int trackWidth: 100
    property bool showSpin: true

    signal userMoved()

    spacing: 6

    Text {
        id: cap
        color: Theme.textDim
        font.pixelSize: 12
        font.family: Theme.uiFont
        Layout.preferredWidth: 84
        elide: Text.ElideRight
        verticalAlignment: Text.AlignVCenter
    }

    MixSlider {
        id: mix
        Layout.preferredWidth: root.trackWidth
        onMoved: root.userMoved()
    }

    RowLayout {
        visible: root.showSpin
        spacing: 2
        IconButton {
            iconName: "minus"
            tip: "Diminuisci"
            onClicked: {
                var nv = Math.max(mix.from, mix.value - Math.max(1, mix.stepSize || 1))
                mix.value = nv
                root.userMoved()
            }
        }
        Rectangle {
            Layout.preferredWidth: 44
            Layout.preferredHeight: 28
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
            onClicked: {
                var nv = Math.min(mix.to, mix.value + Math.max(1, mix.stepSize || 1))
                mix.value = nv
                root.userMoved()
            }
        }
    }

    Rectangle {
        visible: !root.showSpin
        Layout.preferredWidth: 40
        Layout.preferredHeight: 26
        radius: 6
        color: Theme.panel
        border.color: Theme.border
        Text {
            anchors.centerIn: parent
            text: unit !== "" ? (Math.round(mix.value) + unit) : String(Math.round(mix.value))
            color: Theme.text
            font.pixelSize: 12
            font.family: Theme.uiFont
        }
    }

}
