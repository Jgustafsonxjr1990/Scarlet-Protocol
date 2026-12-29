// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

Rectangle {
    id: satin
    color: "#101116"
    clip: true
    property bool playing: true
    property bool reduceMotion: false
    property int speed: 2
    property int glow: 100
    property int orientation: 0
    property int position: 0
    property bool texture: true
    property int dim: 0
    property bool clock: false
    property real seconds: 0

    readonly property bool ready: ground.status === Image.Ready && cut1.ready && cut2.ready
    readonly property bool animating: ready && playing && !reduceMotion && speed > 0
        && glow > 0 && visible && enabled && opacity > 0 && width > 0 && height > 0
        && Window.window !== null && Window.visibility !== Window.Hidden
        && Window.visibility !== Window.Minimized
    readonly property real unit: Math.max(0.74, Math.min(2.6, Math.min(width / 1400, height / 840)))
    readonly property real energy: Math.max(0, Math.min(1.5, glow * 0.01))
    readonly property real angle: (orientation === 2 ? 0 : orientation === 1 ? -1 : 1)
        * Math.min(0.46630766, 0.395 * width / Math.max(1, height))
    readonly property real start: position === 2 ? 0.20 : position === 1 ? 0.415 : 0.63

    FrameAnimation {
        running: satin.animating
        onTriggered: satin.seconds += Math.min(0.075, frameTime) *
            (satin.speed === 1 ? 0.5 : satin.speed === 2 ? 1 : 1.85)
    }
    Image {
        id: ground
        anchors.fill: parent
        source: "field.svg"
    }
    Image {
        width: parent.width * 0.67
        height: parent.height * 0.67
        source: "ambient.svg"
        opacity: Math.min(1, satin.energy)
    }
    Bevel {
        id: cut1
        x: satin.start * satin.width
        y: -satin.height * 0.10
        width: satin.width * 1.06
        height: satin.height * 1.20
        cap: false
        energy: satin.energy
        shear: satin.angle
        seconds: satin.seconds
        unit: satin.unit
    }
    Bevel {
        id: cut2
        x: (satin.start + 0.17) * satin.width
        y: cut1.y
        width: cut1.width
        height: cut1.height
        cap: true
        energy: satin.energy
        shear: satin.angle
        seconds: satin.seconds
        unit: satin.unit
    }
    Image {
        anchors.fill: parent
        visible: satin.texture
        source: "satin.png"
        fillMode: Image.Tile
        opacity: 0.045
    }
    Rectangle {
        anchors.fill: parent
        color: "#040508"
        opacity: Math.min(0.75, Math.max(0, satin.dim / 100))
    }
    Loader {
        active: satin.clock && satin.visible
        x: satin.position === 2 ? satin.width * .74 : satin.width * .072
        y: satin.height * .16
        sourceComponent: Column {
            id: stamp
            property date now: new Date()
            Timer {
                interval: Math.max(80, 60040 - stamp.now.getTime() % 60000)
                repeat: true
                running: true
                onTriggered: stamp.now = new Date()
            }
            Text {
                text: Qt.formatTime(stamp.now,"HH:mm")
                font.family: "Lato"
                font.weight: Font.Light
                font.pixelSize: Math.max(24, Math.min(68, satin.width * .044))
                color: "#ff4567"
            }
            Text {
                text: Qt.formatDate(stamp.now,"ddd, d MMM").toUpperCase()
                font.family: "Lato"
                font.pixelSize: Math.max(10, Math.min(15, satin.width * .010))
                font.letterSpacing: 1.6
                color: "#ff7186"
            }
        }
    }
}
