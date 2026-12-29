// SPDX-License-Identifier: GPL-2.0-or-later
import QtQuick
Item {
    id: light
    required property real low
    required property real high
    required property int travel
    property real extent: 760
    property real spread: 120
    property real strength: 1
    width: 0; height: 0
    Item {
        id: axis
        rotation: light.low
        SequentialAnimation {
            running: true
            loops: Animation.Infinite
            NumberAnimation { target: axis; property: "rotation"; from: light.low; to: light.high; duration: light.travel; easing.type: Easing.InOutSine }
            NumberAnimation { target: axis; property: "rotation"; from: light.high; to: light.low; duration: light.travel; easing.type: Easing.InOutSine }
        }
        opacity: light.strength
        Image { y: -height/2; source: "beam.svg"; width: light.extent; height: light.spread; sourceSize: Qt.size(1120,200); smooth: true }
        Image { y: -height/2; x: -width/2; source: "glow.svg"; width: 118; height: 36; opacity: .86 }
    }
    Image { source: "glow.svg"; anchors.centerIn: parent; width: 58; height: 52 }
    Rectangle { width: 6; height: 3; radius: 1.5; color: "#fff0da"; anchors.centerIn: parent }
}
