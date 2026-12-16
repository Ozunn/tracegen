import QtQuick
import QtQuick.Controls
import "../qml/stations"

ApplicationWindow {
    id: win
    objectName: "pagerHarness"
    width: 1280
    height: 800
    visible: true
    title: "Collaudo pagine libreria"
    color: Theme.canvas
    // Il nome bridge sulla pagina coprirebbe la proprieta' di contesto.
    property var api: bridge
    LibraryPage {
        anchors.fill: parent
        bridge: win.api
    }
}
