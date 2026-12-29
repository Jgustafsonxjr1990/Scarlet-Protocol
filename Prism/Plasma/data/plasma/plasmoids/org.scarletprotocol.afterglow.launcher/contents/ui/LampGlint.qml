// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

// Trace the inner faces of the three lenses in the original 1586 × 992 image.
// One shared phase moves a soft reflection over the glass. The photograph
// supplies the permanent light, wet metal, grooves and reflected droplets.
Item {
    id: lamps
    required property bool running
    required property real glowStrength
    readonly property real unit: width / 1586
    property real phase: 0
    visible: running
    Accessible.ignored: true

    NumberAnimation {
        target: lamps
        property: "phase"
        running: lamps.running
        from: 0
        to: 1
        duration: 3200
        loops: Animation.Infinite
        onStopped: lamps.phase = 0
    }
    Repeater {
        model: [
            {left: 1079, top: 245, extent: 535, lean: .579},
            {left: 1260, top: 235, extent: 517, lean: .571},
            {left: 1440, top: 224, extent: 498, lean: .571}
        ]
        Item {
            id: lens
            required property int index
            required property var modelData
            readonly property real cycle: (lamps.phase + 1 - index * .075) % 1
            readonly property real intensity: Math.pow(Math.sin(Math.PI * cycle), 1.5)
            x: modelData.left * lamps.unit
            y: modelData.top * lamps.unit
            width: 68 * lamps.unit
            height: modelData.extent * lamps.unit
            transform: Matrix4x4 {
                matrix: Qt.matrix4x4(
                    1, -lens.modelData.lean, 0, 0,
                    -.055, 1, 0, 0,
                    0, 0, 1, 0,
                    0, 0, 0, 1)
            }
            Rectangle {
                anchors.fill: parent
                color: "#ff8081"
                opacity: .23 * lamps.glowStrength * lens.intensity
                antialiasing: true
                radius: width * .13
            }
            Rectangle {
                width: parent.width
                height: parent.height * .37
                y: (parent.height - height) * (1 - lens.cycle)
                antialiasing: true
                opacity: (.4 + .54 * lamps.glowStrength) * lens.intensity
                gradient: Gradient {
                    GradientStop { position: 0; color: "#00ff7061" }
                    GradientStop { position: .34; color: "#5effa08a" }
                    GradientStop { position: .47; color: "#c8ffe8cf" }
                    GradientStop { position: .51; color: "#f5fff6e8" }
                    GradientStop { position: .59; color: "#87ff8b75" }
                    GradientStop { position: 1; color: "#00ff5849" }
                }
            }
        }
    }
}
