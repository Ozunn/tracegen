import QtQuick

Item {
    id: root
    property string symbol: "circle"
    property color stroke: "#2a2a2a"
    property real strokeWidth: 2
    property real glyphSize: Math.min(width, height) * 0.72

    Canvas {
        id: canvas
        anchors.fill: parent
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            ctx.clearRect(0, 0, width, height)
            var cx = width / 2
            var cy = height / 2
            var s = root.glyphSize
            var h = s / 2
            ctx.strokeStyle = root.stroke
            ctx.lineWidth = root.strokeWidth
            ctx.lineJoin = "round"
            ctx.beginPath()
            if (root.symbol === "square") {
                ctx.rect(cx - h, cy - h, s, s)
            } else if (root.symbol === "circle") {
                ctx.arc(cx, cy, h, 0, Math.PI * 2)
            } else if (root.symbol === "triangle") {
                ctx.moveTo(cx, cy - h)
                ctx.lineTo(cx + h, cy + h)
                ctx.lineTo(cx - h, cy + h)
                ctx.closePath()
            } else if (root.symbol === "rectangle") {
                var rw = s
                var rh = s * 0.5
                ctx.rect(cx - rw / 2, cy - rh / 2, rw, rh)
            } else if (root.symbol === "rhombus" || root.symbol === "diamond") {
                ctx.moveTo(cx, cy - h)
                ctx.lineTo(cx + h, cy)
                ctx.lineTo(cx, cy + h)
                ctx.lineTo(cx - h, cy)
                ctx.closePath()
            } else {
                ctx.moveTo(cx, cy - h)
                ctx.lineTo(cx + h, cy)
                ctx.lineTo(cx, cy + h)
                ctx.lineTo(cx - h, cy)
                ctx.closePath()
            }
            ctx.stroke()
        }
    }
    onSymbolChanged: canvas.requestPaint()
    onStrokeChanged: canvas.requestPaint()
    onWidthChanged: canvas.requestPaint()
    onHeightChanged: canvas.requestPaint()
    Component.onCompleted: canvas.requestPaint()
}
