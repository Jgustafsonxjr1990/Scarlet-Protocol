// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as Controls
Controls.Button {
    id: button
    property bool primary: false
    implicitWidth: Math.max(82, contentItem.implicitWidth+32)
    implicitHeight: primary ? 52 : 39
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    padding: 8
    Accessible.name: text
    contentItem: Text {
        text: button.text
        color: button.enabled ? "#fff8fd" : "#aea6ae"
        font.family: "Lato"
        font.pixelSize: button.primary ? 17 : 14
        font.weight: button.primary ? Font.Bold : Font.DemiBold
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
    background: Rectangle {
        radius: 5
        border.color: button.visualFocus ? "#fff4f8" : (button.hovered || button.primary ? "#ff5780" : "#6d5b6b")
        border.width: button.visualFocus ? 2 : 1
        gradient: Gradient {
            GradientStop { position: 0; color: button.primary ? "#d81247" : "#e3292531" }
            GradientStop { position: 1; color: button.primary ? "#850c2c" : "#e3100f17" }
        }
        Rectangle {
            anchors.fill: parent; anchors.margins: 2; radius: 4
            color: button.down ? "#460009" : "#ff4373"
            opacity: button.down ? .52 : button.hovered ? .16 : 0
        }
        Rectangle {
            anchors.top: parent.top; anchors.topMargin: 1
            anchors.horizontalCenter: parent.horizontalCenter
            width: parent.width-22; height: 1
            color: button.primary ? "#ffadc4" : "#66b9acba"
        }
    }
}
