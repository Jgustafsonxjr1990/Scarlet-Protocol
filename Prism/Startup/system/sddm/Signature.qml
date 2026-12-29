// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

Row {
    id: mark
    property bool compact: false
    spacing: compact ? 9 : 14
    Image {
        width: mark.compact ? 26 : 38; height: width
        source: "slashes.svg"; sourceSize: Qt.size(114,114); mipmap: true
    }
    Text {
        anchors.verticalCenter: parent.verticalCenter
        text: "SCARLET PROTOCOL"; font.family: "Lato"
        font.letterSpacing: mark.compact ? 2 : 3.6
        font.weight: Font.Bold; font.pixelSize: mark.compact ? 13 : 17; color: "#fff4f8"
    }
}
