// SPDX-License-Identifier: GPL-2.0-or-later
// Scarlet Protocol, with Claude Code.
pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: root

    property bool motionEnabled: true
    property color accent: "#ff0051"
    property color base: "#101116"
    property int sweepDuration: 1800
    property int restDuration: 2600
    property real phase: 0

    readonly property bool animating: motionEnabled && visible && enabled
        && opacity > 0 && Window.window !== null
        && Window.visibility !== Window.Hidden
        && Window.visibility !== Window.Minimized
    readonly property real envelope: Math.sin(Math.PI * phase)
    readonly property real lightCenter: light.x + light.width / 2

    implicitWidth: 180
    implicitHeight: 28
    Accessible.ignored: true

    Rectangle {
        anchors.fill: parent
        radius: Math.min(6, height / 4)
        color: root.base
        border.width: 1
        border.color: Qt.lighter(root.base, 1.8)
    }

    Item {
        id: slits
        readonly property real slitWidth: Math.max(4, root.height * 0.2)
        readonly property real gap: slitWidth * 1.1
        readonly property real shear: 0.4

        width: slitWidth * 3 + gap * 2
        height: root.height * 0.5
        anchors.centerIn: parent
        opacity: root.enabled ? 1 : 0.45

        transform: Matrix4x4 {
            matrix: Qt.matrix4x4(
                1, -slits.shear, 0, slits.shear * slits.height / 2,
                0, 1, 0, 0,
                0, 0, 1, 0,
                0, 0, 0, 1)
        }

        Repeater {
            model: 3

            Rectangle {
                id: slit
                required property int index
                readonly property real center: slits.x + x + width / 2

                x: index * (slits.slitWidth + slits.gap)
                width: slits.slitWidth
                height: slits.height
                radius: 1
                antialiasing: true
                border.width: 1
                border.color: Qt.lighter(root.base, 1.5)
                gradient: Gradient {
                    GradientStop { position: 0; color: "#050508" }
                    GradientStop { position: 1; color: "#20222b" }
                }

                Rectangle {
                    anchors.fill: parent
                    anchors.margins: 1
                    antialiasing: true
                    color: root.accent
                    opacity: 0.22 + 0.68 * root.envelope * Math.max(0,
                        1 - Math.abs(root.lightCenter - slit.center)
                            / Math.max(1, light.width * 0.6))
                }
            }
        }
    }

    Rectangle {
        id: light
        width: root.width * 0.35
        height: 2
        x: root.phase * (root.width - width)
        y: root.height - height - 1
        opacity: root.envelope * 0.8
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "transparent" }
            GradientStop { position: 0.5; color: root.accent }
            GradientStop { position: 1; color: "transparent" }
        }
    }

    SequentialAnimation {
        running: root.animating
        loops: Animation.Infinite
        onStopped: root.phase = 0

        NumberAnimation {
            target: root
            property: "phase"
            from: 0
            to: 1
            duration: root.sweepDuration
            easing.type: Easing.InOutSine
        }
        PauseAnimation { duration: root.restDuration }
    }
}
