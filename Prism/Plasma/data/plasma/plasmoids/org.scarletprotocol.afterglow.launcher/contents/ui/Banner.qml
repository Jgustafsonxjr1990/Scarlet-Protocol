// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Window

Item {
    id: banner
    property color accent: "#ff0051"
    required property bool motionEnabled
    required property real glowStrength
    readonly property bool running: motionEnabled && visible && enabled && opacity > 0
        && Window.window !== null && Window.visibility !== Window.Hidden
        && Window.visibility !== Window.Minimized
    property date now: new Date()
    readonly property bool compact: height < 74 || width < 520
    clip: true
    onVisibleChanged: if (visible) now = new Date()
    Timer {
        running: banner.visible && banner.Window.window?.visible === true
        repeat: true
        interval: 60020 - banner.now.getSeconds() * 1000 - banner.now.getMilliseconds()
        onTriggered: banner.now = new Date()
    }
    Rectangle {
        anchors.fill: parent
        color: "#08080b"
    }
    Image {
        id: glass
        width: Math.min(banner.width * .70, banner.height * 2.30)
        height: width * 992 / 1586
        x: Math.round(banner.width * .545 - width * 1136 / 1586)
        y: Math.round(banner.height * .50 - height * 474 / 992)
        source: "../images/Glass.png"
        sourceSize.width: 792
        smooth: true
        LampGlint {
            anchors.fill: parent
            running: banner.running
            glowStrength: banner.glowStrength
        }
    }
    Rectangle {
        x: glass.x - 1
        width: glass.width + 2
        height: parent.height
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "#08080b" }
            GradientStop { position: .30; color: "#0008080b" }
            GradientStop { position: .94; color: "#0008080b" }
            GradientStop { position: 1; color: "#08080b" }
        }
    }
    Column {
        x: banner.compact ? 13 : 21
        anchors.verticalCenter: parent.verticalCenter
        spacing: 2
        Text {
            text: "SCARLET PROTOCOL"
            font.pixelSize: banner.compact ? 9 : 10
            font.letterSpacing: banner.compact ? 1.35 : 2.35
            font.weight: Font.Bold
            color: "#ff8cae"
        }
        Text {
            text: "Afterglow"
            font.pixelSize: banner.compact ? 23 : 31
            font.weight: Font.DemiBold
            font.letterSpacing: -.5
            color: "#fff7fb"
        }
    }
    Column {
        anchors.right: parent.right
        anchors.rightMargin: banner.compact ? 13 : 21
        anchors.verticalCenter: parent.verticalCenter
        spacing: 2
        Text {
            anchors.right: parent.right
            text: banner.now.toLocaleTimeString(Qt.locale(), Locale.ShortFormat)
            font.pixelSize: banner.compact ? 19 : 24
            font.weight: Font.Medium
            color: "#fff7fa"
        }
        Text {
            anchors.right: parent.right
            text: Qt.formatDate(banner.now, banner.width < 460 ? "ddd d MMM" : "dddd, d MMM")
            font.pixelSize: banner.compact ? 11 : 13
            color: "#efdee6"
        }
    }
    Rectangle {
        width: parent.width
        height: 2
        anchors.bottom: parent.bottom
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "#494351" }
            GradientStop { position: .22; color: banner.accent }
            GradientStop { position: .39; color: "#ffe5ef" }
            GradientStop { position: .63; color: banner.accent }
            GradientStop { position: 1; color: "#393445" }
        }
        Repeater {
            model: Math.floor(banner.width / 32)
            Rectangle { required property int index; x: index * 32 + 18; width: 3; height: 2; color: "#090910" }
        }
    }
}
