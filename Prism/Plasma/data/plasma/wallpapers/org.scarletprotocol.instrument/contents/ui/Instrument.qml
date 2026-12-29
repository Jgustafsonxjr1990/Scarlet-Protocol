// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: plate
    required property real seconds
    required property int readout
    required property bool dial
    required property bool beam
    readonly property bool ready: mark.status === Image.Ready && caption.status === Image.Ready
        && scaleTicks.status === Image.Ready && slashes.status === Image.Ready
    width: 536
    height: 536

    Image {
        anchors.fill: parent
        source: "face.svg"
        sourceSize: Qt.size(804,804)
        opacity: 0.48
    }
    Image {
        id: scaleTicks
        anchors.fill: parent
        source: "scale.svg"
        sourceSize: Qt.size(1072,1072)
        opacity: 0.76
        smooth: true
    }

    // The collector travels inside the real illuminated gasket, leaving the
    // stationary calibration marks and metal retaining clips undisturbed.
    Item {
        id: rotor
        anchors.fill: parent
        visible: plate.dial
        rotation: plate.dial ? (plate.seconds * 14.4 - 29) % 360 : 0
        Image {
            anchors.fill: parent
            source: "collector.svg"
            sourceSize: Qt.size(1072,1072)
            opacity: 0.88
        }
        Repeater {
            model: 2
            delegate: Item {
                required property int index
                width: 536
                height: 536
                rotation: 67.5 + index * 180
                Image {
                    x: 229
                    y: -26
                    width: 78
                    height: 78
                    source: "aglow.svg"
                    opacity: 0.57
                }
                Image {
                    x: 240
                    y: 7
                    width: 56
                    height: 12
                    source: "aglow.svg"
                    opacity: 0.9
                }
            }
        }
    }

    Item {
        id: lettering
        anchors.horizontalCenter: parent.horizontalCenter
        width: 410
        height: 242
        y: plate.readout === 0 ? 154 : 95

        // Small engraved maker's mark above the two-line device name.
        Image {
            id: slashes
            source: "slashes.svg"
            x: 179
            y: 0
            width: 52
            height: 52
            sourceSize: Qt.size(128, 128)
        }
        Text {
            x: 41
            y: 16
            width: 127
            height: 21
            horizontalAlignment: Text.AlignRight
            verticalAlignment: Text.AlignVCenter
            text: "BLACK"
            color: "#ff5673"
            font.family: "Lato"
            font.weight: Font.Bold
            font.pixelSize: 13
            font.letterSpacing: 2.9
        }
        Text {
            x: 242
            y: 16
            height: 21
            verticalAlignment: Text.AlignVCenter
            text: "GLASS"
            color: "#ff5673"
            font.family: "Lato"
            font.weight: Font.Bold
            font.pixelSize: 13
            font.letterSpacing: 2.9
        }
        Image {
            x: mark.x
            y: mark.y + 3
            width: mark.width
            height: mark.height
            source: "deboss.svg"
            sourceSize: Qt.size(696, 180)
            opacity: 0.93
        }
        Image {
            id: mark
            anchors.horizontalCenter: parent.horizontalCenter
            y: 63
            width: 348
            height: 90
            source: "type.svg"
            sourceSize: Qt.size(696, 180)
        }
        Image {
            id: caption
            anchors.horizontalCenter: parent.horizontalCenter
            y: 165
            width: 287
            height: 28
            source: "caption.svg"
            sourceSize: Qt.size(574,56)
        }
        Image {
            id: rule
            anchors.horizontalCenter: parent.horizontalCenter
            y: 203
            width: 334
            height: 46
            source: "separator.svg"
            sourceSize: Qt.size(668,92)
            opacity: plate.beam ? 0.92 : 0.36
            Item {
                id: glint
                visible: plate.beam
                readonly property real progress: plate.beam ? Math.min(1, (plate.seconds % 5.2) / 2.85) : 0
                x: 12 + progress * 310
                y: 23
                opacity: 0.94 * Math.sin(progress * Math.PI)
                Image {
                    x: -108
                    y: -13
                    width: 144
                    height: 26
                    source: "filament.svg"
                    sourceSize: Qt.size(288,52)
                }
                Image {
                    x: -32
                    y: -32
                    width: 64
                    height: 64
                    source: "aglow.svg"
                    opacity: 0.47
                }
            }
        }
    }

    Loader {
        anchors.horizontalCenter: parent.horizontalCenter
        y: 356
        active: plate.readout === 2 && plate.visible
        source: active ? "Readings.qml" : ""
    }
    Item {
        id: clock
        anchors.horizontalCenter: parent.horizontalCenter
        width: 294
        height: 84
        y: 337
        visible: plate.readout === 1
        property date now: new Date()
        onVisibleChanged: if (visible) now = new Date()
        Timer {
            // Align to a local minute boundary, without a ticking seconds display.
            interval: Math.max(80, 60030 - (clock.now.getTime() % 60000))
            repeat: true
            running: clock.visible
            onTriggered: clock.now = new Date()
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatTime(clock.now, "hh:mm")
            color: "#ff4567"
            font.family: "Lato"
            font.pixelSize: 50
            font.weight: Font.Medium
            font.letterSpacing: 2
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            width: 272
            y: 65
            horizontalAlignment: Text.AlignHCenter
            text: Qt.formatDate(clock.now, "ddd  d  MMM  yyyy").toUpperCase()
            color: "#ff7186"
            font.family: "Lato"
            font.pixelSize: 14
            font.weight: Font.Bold
            font.letterSpacing: 2.3
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: 11
        }
    }
}
