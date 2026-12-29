// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: root
    property int stage: 0
    anchors.fill: parent
    readonly property bool motion: Kirigami.Units.longDuration > 0
    readonly property real factor: Math.min(1.6, Math.max(.64, Math.min(width/1450, height/890)))
    BlackGlass {
        id: city
        anchors.fill: parent
        intensity: 2
        playing: root.motion
    }
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "#eb090910" }
            GradientStop { position: .27; color: "#bb0a0b12" }
            GradientStop { position: .58; color: "#23090911" }
            GradientStop { position: 1; color: "#10090911" }
        }
    }
    Item {
        width: 412; height: 360
        x: root.width < root.height ? (root.width-width*scale)/2 : root.width*.084
        y: root.height*.49 - height*scale/2
        scale: root.factor; transformOrigin: Item.TopLeft
        opacity: city.ready || !root.motion ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 360 } }
        Image {
            id: signalMark
            width: 233; height: 190
            sourceSize: Qt.size(700,570)
            source: "signal.svg"
            anchors.horizontalCenter: parent.horizontalCenter
            y: 0
            SequentialAnimation on y {
                running: root.motion
                NumberAnimation { from: 30; to: 0; duration: 700; easing.type: Easing.OutCubic }
            }
        }
        Text {
            id: wordmark
            y: 207
            anchors.horizontalCenter: parent.horizontalCenter
            text: "SCARLET PROTOCOL"
            font.family: "Lato"; font.pixelSize: 26; font.weight: Font.Bold
            font.letterSpacing: 5.6
            color: "#fff5f7"
        }
        Item {
            y: 274; width: 340; height: 22; anchors.horizontalCenter: parent.horizontalCenter
            Repeater {
                model: 7
                Rectangle {
                    id: cell
                    required property int index
                    x: index * 49; y: 6; width: 44; height: 5
                    radius: 1
                    color: root.stage >= index ? "#ff2058" : "#4c3845"
                    Behavior on color { ColorAnimation { duration: root.motion ? 220 : 0 } }
                    Rectangle {
                        height: 1; width: parent.width; color: cell.index <= root.stage ? "#ffe6ef" : "#745868"
                    }
                    Image {
                        anchors.centerIn: parent
                        width: 68; height: 35
                        source: "glow.svg"
                        opacity: cell.index === Math.min(root.stage,6) ? .66 : 0
                        Behavior on opacity { NumberAnimation { duration: root.motion ? 260 : 0 } }
                    }
                }
            }
        }
        Text {
            id: caption
            anchors.horizontalCenter: parent.horizontalCenter
            y: 314
            text: root.stage >= 6 ? qsTr("Welcome") : qsTr("Starting Plasma")
            color: "#f4dce6"
            font.pixelSize: 16; font.letterSpacing: 1.6
        }
    }
    Row {
        x: root.width*.067; y: root.height-height-36*root.factor; spacing: 14
        Image { width: 27*root.factor; height: width; source: "slashes.svg" }
        Text {
            anchors.verticalCenter: parent.verticalCenter
            font.pixelSize: Math.max(11,12*root.factor); font.letterSpacing: 3; font.weight: Font.DemiBold
            color: "#cebbc7"; text: "AFTERGLOW"
        }
    }
}
