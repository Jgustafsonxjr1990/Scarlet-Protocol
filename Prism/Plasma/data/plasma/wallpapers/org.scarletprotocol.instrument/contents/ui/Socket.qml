// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

Rectangle {
    id: socket
    color: "#08070a"
    clip: true
    implicitWidth: 1587
    implicitHeight: 991

    property bool play: true
    property int speed: 2
    property int readout: 1
    property bool rails: true
    property bool beam: true
    property bool dial: true
    property real seconds: 0

    readonly property real rate: speed <= 0 ? 0 : speed === 1 ? 0.53 : speed === 2 ? 1 : 1.67
    readonly property bool ready: base.status === Image.Ready && instrument.ready
    readonly property bool animating: play && rate > 0 && (rails || beam || dial)
        && ready && visible && enabled && opacity > 0 && width > 0 && height > 0
        && Window.window !== null && Window.visibility !== Window.Hidden
        && Window.visibility !== Window.Minimized

    // One clock drives the light sources. Pausing preserves the phase, so the
    // next uncovered frame never jumps ahead by the time spent in the background.
    FrameAnimation {
        running: socket.animating
        onTriggered: socket.seconds += Math.min(frameTime, 0.075) * socket.rate
    }

    // Keep the entire dial in view. For unusually tall or wide screens only
    // the outside metal can extend beyond the usual 16:10 crop.
    readonly property real magnification: Math.min(
        Math.max(width / 1587, height / 991), width / 596, height / 592)
    readonly property real aspect: width / Math.max(1, height)
    readonly property real focusX: 0.5 + 0.12635 * Math.min(1, Math.max(0, (aspect - 1) / 0.6014))
    readonly property real focusY: 0.5 - 0.038 * Math.min(1, Math.max(0, (2.55 - aspect) / 0.95))
    function offset(extent: real, span: real, center: real, focus: real): real {
        const gap = extent - span * magnification
        return gap > 0 ? gap / 2 : Math.max(gap, Math.min(0, focus * extent - center * magnification))
    }
    readonly property real apertureX: board.x + 994 * magnification
    readonly property real apertureY: board.y + 458 * magnification

    Item {
        id: board
        transformOrigin: Item.TopLeft
        width: 1587
        height: 991
        x: socket.offset(socket.width, width, 994, socket.focusX)
        y: socket.offset(socket.height, height, 458, socket.focusY)
        scale: socket.magnification

        Image {
            id: base
            anchors.fill: parent
            source: "Socket.png"
            smooth: true
            mipmap: board.scale < 0.72
        }
        // Smoke the carrier plate without dimming the moving light pipes or dial.
        Rectangle { anchors.fill: parent; color: "#44030206" }
        Loader {
            anchors.fill: parent
            active: socket.rails
            sourceComponent: Circuit { seconds: socket.seconds }
        }
        Instrument {
            id: instrument
            x: 994 - width / 2
            y: 458 - height / 2
            seconds: socket.seconds
            readout: socket.readout
            beam: socket.beam
            dial: socket.dial
        }
    }
}
