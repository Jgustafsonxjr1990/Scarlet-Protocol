// SPDX-License-Identifier: GPL-2.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import org.kde.kirigami as Kirigami

AbstractButton {
    id: button
    property color accent: "#ff0051"
    property bool chosen: false
    property bool animate: true
    property real glowStrength: .7
    property string iconName
    property string hint: text
    property bool showText: text.length > 0
    property bool leftAligned: false
    property bool showSlit: leftAligned
    property int iconSize: 18
    implicitWidth: showText ? label.implicitWidth + iconSize + 30 : 34
    implicitHeight: 34
    hoverEnabled: true
    activeFocusOnTab: true
    Accessible.name: text || hint
    ToolTip.visible: hovered && hint.length && (!showText || hint !== text || label.truncated)
    ToolTip.delay: 620
    ToolTip.text: hint
    opacity: enabled ? 1 : .45
    background: Rectangle {
        radius: 6
        color: button.down ? "#681932" : button.chosen ? "#4b1a2e" : button.hovered ? "#373544" : "transparent"
        border.color: button.visualFocus ? "#ffeaf2" : button.chosen ? "#ad3656" : button.hovered ? "#666375" : "transparent"
        Behavior on color {
            enabled: button.animate
            ColorAnimation { duration: 120 }
        }
        Rectangle {
            visible: button.showSlit
            x: 2
            y: 5
            width: 4
            height: parent.height - 10
            radius: 2
            color: button.chosen ? button.accent : "#06060a"
            border.color: button.chosen ? "#ff7d9e" : "#403a47"
            Rectangle {
                anchors.fill: parent
                anchors.margins: -3
                radius: 4
                color: button.accent
                opacity: button.chosen ? .34 * button.glowStrength : 0
            }
        }
    }
    contentItem: Item {
        readonly property int inset: button.showText ? (button.leftAligned ? 13 : Math.max(4, (width - button.iconSize - 7 - label.implicitWidth) / 2)) : (width - button.iconSize) / 2
        Kirigami.Icon {
            x: parent.inset
            anchors.verticalCenter: parent.verticalCenter
            width: button.iconSize
            height: width
            source: button.iconName
            isMask: button.iconName === "starred" || button.iconName === "favorites"
            color: isMask || button.chosen ? "#ff7398" : "#e8e6ef"
        }
        Text {
            id: label
            visible: button.showText
            anchors.verticalCenter: parent.verticalCenter
            x: parent.inset + button.iconSize + 8
            width: Math.max(0, parent.width - x - 4)
            text: button.text
            color: button.chosen ? "#fff6fa" : "#dedce8"
            font.pixelSize: 13
            font.weight: button.chosen ? Font.DemiBold : Font.Medium
            textFormat: Text.PlainText
            elide: Text.ElideRight
        }
    }
}
