// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: cut
    required property bool cap
    required property real shear
    required property real energy
    required property real seconds
    required property real unit
    readonly property bool ready: face.status === Image.Ready && sheen.status === Image.Ready
    readonly property real progress: 0.5 - 0.5 * Math.cos(
        Math.PI * (seconds + (cap ? 7.7 : 3.45)) / (cap ? 11.79 : 9))
    readonly property real lightY: height * (0.096 + progress * 0.728)

    // Match skewX(-25deg) around the centre of the Chrome satin layer.
    transform: Matrix4x4 {
        matrix: Qt.matrix4x4(1, -cut.shear, 0, cut.shear * cut.height / 2,
                             0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)
    }
    Image {
        width: 192 * cut.unit
        height: parent.height
        x: -width + 1
        source: "shadow.svg"
    }
    Image {
        id: face
        anchors.fill: parent
        source: cut.cap ? "cap.svg" : "plate.svg"
    }
    Rectangle {
        width: 4 * cut.unit
        height: parent.height
        color: "#040305"
        antialiasing: true
    }
    Rectangle {
        x: 3.6 * cut.unit
        width: 1.1 * cut.unit
        height: parent.height
        color: "#e41951"
        opacity: 0.13 * cut.energy
        antialiasing: true
    }
    Rectangle {
        width: 1.55 * cut.unit
        height: parent.height
        color: "#ff0051"
        opacity: 0.43 * cut.energy
        antialiasing: true
    }
    Image {
        source: "spill.svg"
        width: 540 * cut.unit
        height: cut.height * 0.68
        x: -220 * cut.unit
        y: cut.lightY - height / 2
        opacity: Math.min(1, cut.energy * 0.87)
    }
    Image {
        id: sheen
        source: "specular.svg"
        width: 19 * cut.unit
        height: cut.height * 0.6
        x: 0.95 * cut.unit - width / 2
        y: cut.lightY - height * 0.517
        opacity: Math.min(1, cut.energy)
        sourceSize: Qt.size(48,1440)
    }
}
