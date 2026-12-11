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
    property bool showSpin: true

    signal userMoved()
    signal userCommitted()

    implicitHeight: 40
    Layout.fillWidth: true
    Layout.preferredHeight: 40
    Layout.minimumWidth: 280

    function bump(delta) {
        mix.value = Math.max(mix.from, Math.min(mix.to, mix.value + delta))
        root.userMoved()
        root.userCommitted()
    }

    Text {
        id: cap
        anchors.left: parent.left
        anchors.verticalCenter: parent.verticalCenter
        width: 96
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
        width: visible ? implicitWidth : 0
        IconButton {
            iconName: "minus"
            tip: "Diminuisci"
            implicitWidth: 28
            implicitHeight: 28
            iconSize: 14
            onClicked: root.bump(-(Math.max(1, mix.stepSize || 1)))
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
                    root.userCommitted()
                }
            }
        }
        IconButton {
            iconName: "plus"
            tip: "Aumenta"
            implicitWidth: 28
            implicitHeight: 28
            iconSize: 14
            onClicked: root.bump(Math.max(1, mix.stepSize || 1))
        }
    }

    MixSlider {
        id: mix
        anchors.left: cap.right
        anchors.leftMargin: 10
        anchors.right: spin.left
        anchors.rightMargin: 10
        anchors.verticalCenter: parent.verticalCenter
        height: 28
        onMoved: root.userMoved()
        // Slider Qt non ha signal released: commit quando si lascia il thumb
        onPressedChanged: {
            if (!pressed)
                root.userCommitted()
        }
    }
}
